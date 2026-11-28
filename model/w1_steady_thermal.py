"""W1: steady-state heat transfer of a 2D SiC power-module stack (half-symmetry).

Run from this folder:
    abaqus cae noGUI=w1_steady_thermal.py            (uses params.json)
    abaqus cae noGUI=w1_steady_thermal.py -- my.json (other parameter file)

Model: layers from params.json stacked bottom-up, x >= 0 only (x = 0 is the
symmetry plane, which is adiabatic by default in heat transfer). Half the die
power is applied as uniform body heat flux in the die. Bottom of the baseplate
is held at T_cold (ideal cold plate). All other edges are adiabatic.
Layers are merged with shared nodes (perfect thermal contact, no TIM yet).
Writes w1_results.json with the peak temperature and thermal resistance.
Compatible with Abaqus Python 2.7 and 3.x.
"""
from abaqus import *
from abaqusConstants import *
# Full CAE module imports (same as a .rpy replay file). Each module adds its
# methods to the Model object; without them, calls such as
# FieldOutputRequest do not exist in noGUI mode.
from part import *
from material import *
from section import *
from assembly import *
from step import *
from interaction import *
from load import *
from mesh import *
from job import *
from sketch import *
import mesh, regionToolset, job
from odbAccess import openOdb
import json, sys

# ---- parameters ---------------------------------------------------------
pfile = 'params.json'
if '--' in sys.argv and sys.argv.index('--') + 1 < len(sys.argv):
    pfile = sys.argv[sys.argv.index('--') + 1]
def _to_str(o):
    """Abaqus 2023 and older run Python 2.7, where json gives 'unicode'
    strings that Abaqus rejects as names. Convert them all to plain str."""
    if isinstance(o, dict):
        return dict((_to_str(k), _to_str(v)) for k, v in o.items())
    if isinstance(o, list):
        return [_to_str(v) for v in o]
    if not isinstance(o, (str, bytes, int, float, bool)) and o is not None:
        return str(o)          # unicode on Python 2
    return o

P = _to_str(json.load(open(pfile)))
D = P['depth']
heated = P['heated_layer']
w_die = [L for L in P['layers'] if L['name'] == heated][0]['width']
hx = P['mesh_size_x']

Mdb()
m = mdb.Model(name='SiC_W1', modelType=STANDARD_EXPLICIT)
if 'Model-1' in mdb.models.keys():
    del mdb.models['Model-1']

# ---- materials and sections --------------------------------------------
used = sorted(set(L['material'] for L in P['layers']))
for name in used:
    mat = m.Material(name=name)
    mat.Conductivity(table=((P['materials'][name]['k'],),))
    # out-of-plane thickness = module depth, so power is in real watts
    m.HomogeneousSolidSection(name='Sec_' + name, material=name, thickness=D)

# ---- geometry: one part per layer, then merge with shared nodes ---------
a = m.rootAssembly
a.DatumCsysByDefault(CARTESIAN)
y = 0.0
inst_names, ybounds = [], []
for L in P['layers']:
    half_w = 0.5 * (w_die if P.get('uniform_width') else L['width'])
    s = m.ConstrainedSketch(name='sk_' + L['name'], sheetSize=0.1)
    s.rectangle(point1=(0.0, 0.0), point2=(half_w, L['thick']))
    p = m.Part(name=L['name'], dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
    p.BaseShell(sketch=s)
    a.Instance(name=L['name'], part=p, dependent=ON)
    a.translate(instanceList=(L['name'],), vector=(0.0, y, 0.0))
    inst_names.append(L['name'])
    ybounds.append((L, y, y + L['thick'], half_w))
    y += L['thick']
y_top = y

a.InstanceFromBooleanMerge(name='Stack', instances=tuple(a.instances[n] for n in inst_names),
                           keepIntersections=ON, originalInstances=DELETE, domain=GEOMETRY)
p = m.parts['Stack']
inst = a.instances['Stack-1']

# sections and sets by face centroid
for (L, y0, y1, hw) in ybounds:
    f = p.faces.findAt(((0.5 * hw, 0.5 * (y0 + y1), 0.0),))
    region = p.Set(faces=f, name=L['name'])
    p.SectionAssignment(region=region, sectionName='Sec_' + L['material'])

# ---- mesh: size hx along x, n_thru elements through each layer ----------
p.seedPart(size=hx, deviationFactor=0.1, minSizeFactor=0.1)
for (L, y0, y1, hw) in ybounds:
    for e in p.edges:
        v = e.getVertices()
        if len(v) != 2:
            continue
        (x0_, ya, _), (x1_, yb, _) = p.vertices[v[0]].pointOn[0], p.vertices[v[1]].pointOn[0]
        vertical = abs(x0_ - x1_) < 1e-12
        if vertical and abs(min(ya, yb) - y0) < 1e-12 and abs(max(ya, yb) - y1) < 1e-12:
            p.seedEdgeByNumber(edges=p.edges[e.index:e.index + 1], number=L['n_thru'], constraint=FINER)
p.setMeshControls(regions=p.faces, elemShape=QUAD, technique=STRUCTURED)
p.setElementType(regions=(p.faces,), elemTypes=(mesh.ElemType(elemCode=DC2D4, elemLibrary=STANDARD),))
p.generateMesh()
unmeshed = p.getUnmeshedRegions()          # returns None when everything is meshed
if len(p.elements) == 0 or (unmeshed is not None and len(unmeshed) > 0):
    raise RuntimeError('Meshing failed: some faces are unmeshed. Check seeds / mesh controls.')
print('Nodes: %d, elements: %d' % (len(p.nodes), len(p.elements)))

# ---- step, load, BC -----------------------------------------------------
m.HeatTransferStep(name='Steady', previous='Initial', response=STEADY_STATE)
Ldie = [b for b in ybounds if b[0]['name'] == heated][0]
vol_half = Ldie[3] * Ldie[0]['thick'] * D              # half-die volume
q = 0.5 * P['power_W'] / vol_half                       # W/m^3
m.BodyHeatFlux(name='DiePower', createStepName='Steady', region=inst.sets[heated], magnitude=q)

hw_base = ybounds[0][3]
bottom = inst.edges.findAt(((0.5 * hw_base, 0.0, 0.0),))
a.Set(edges=bottom, name='COLD')
m.TemperatureBC(name='ColdPlate', createStepName='Steady', region=a.sets['COLD'],
                magnitude=P['T_cold_C'])
# own output request: works whether or not the default F-Output-1 exists
# The default heat-transfer output already includes NT and HFL, so a failure here is harmless.
try:
    m.FieldOutputRequest(name='F-Thermal', createStepName='Steady', variables=('NT', 'HFL'))
except Exception as err:
    print('Using default field output (%s)' % err)

# ---- run ----------------------------------------------------------------
jname = 'W1_steady'
mdb.Job(name=jname, model='SiC_W1', numCpus=1)
mdb.saveAs(pathName='W1_steady.cae')
mdb.jobs[jname].submit(consistencyChecking=OFF)
mdb.jobs[jname].waitForCompletion()

# ---- post-process -------------------------------------------------------
odb = openOdb(jname + '.odb', readOnly=True)
fr = odb.steps['Steady'].frames[-1]
Tmax = max(v.data for v in fr.fieldOutputs['NT11'].values)
odb.close()
R = (Tmax - P['T_cold_C']) / P['power_W']
res = {'T_peak_C': Tmax, 'R_th_K_per_W': R, 'uniform_width': bool(P.get('uniform_width')),
       'power_W': P['power_W'], 'nodes': len(p.nodes)}
json.dump(res, open('w1_results.json', 'w'), indent=2)
print('Peak temperature %.2f C, R_th %.4f K/W' % (Tmax, R))

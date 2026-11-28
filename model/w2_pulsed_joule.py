"""W2: transient coupled thermal-electrical (Joule heating) under pulsed current.

Run from this folder:
    abaqus cae noGUI=w2_pulsed_joule.py
    abaqus cae noGUI=w2_pulsed_joule.py -- my.json

Same 2D half-symmetry stack as W1 (reads params.json, incl. "uniform_width").
Current enters through the die top surface, flows down through the die and
die attach, and leaves at the outer edge of the top copper trace (V = 0).
The die's electrical conductivity is set so that its resistance equals
R_die_ohm (the device's on-state resistance), so Joule power ~ I^2 * R_die.
Bottom of the baseplate is held at T_cold. Square current pulses:
t_on on, t_off off, n_cycles times.

Writes w2_Tj_history.csv (time, Tj, current fraction) and w2_results.json.
Checks:
  1) R from the die-top voltage, V/I, should be close to R_die_ohm
     (slightly higher: die attach and copper add a little resistance).
  2) With t_on long enough, Tj at the end of a pulse approaches the W1
     steady value for the same power (50 W -> W1 result).
Compatible with Abaqus Python 2.7 and 3.x.
"""
from abaqus import *
from abaqusConstants import *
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
import json, sys, os
try:
    import __builtin__ as _bi   # Python 2 (Abaqus <= 2023)
except ImportError:
    import builtins as _bi      # Python 3
sum, max, min = _bi.sum, _bi.max, _bi.min   # abaqus star-imports shadow these


def _to_str(o):
    """Python 2.7 json gives 'unicode'; Abaqus wants plain str."""
    if isinstance(o, dict):
        return dict((_to_str(k), _to_str(v)) for k, v in o.items())
    if isinstance(o, list):
        return [_to_str(v) for v in o]
    if not isinstance(o, (str, bytes, int, float, bool)) and o is not None:
        return str(o)
    return o


# ---- parameters ---------------------------------------------------------
pfile = 'params.json'
if '--' in sys.argv and sys.argv.index('--') + 1 < len(sys.argv):
    pfile = sys.argv[sys.argv.index('--') + 1]
P = _to_str(json.load(open(pfile)))
E = P['electrical']
D = P['depth']
heated = P['heated_layer']
L_die = [L for L in P['layers'] if L['name'] == heated][0]
w_die = L_die['width']
hx = P['mesh_size_x'] / P.get('mesh_refine', 1.0)   # mesh_refine > 1 = finer mesh
I = E['current_A']
period = E['t_on_s'] + E['t_off_s']
t_total = period * E['n_cycles']

Mdb()
m = mdb.Model(name='SiC_W2', modelType=STANDARD_EXPLICIT)
if 'Model-1' in mdb.models.keys():
    del mdb.models['Model-1']

# ---- materials ----------------------------------------------------------
# die: sigma so that R = t / (sigma * A) equals R_die_ohm, A = full die area
sigma_die = L_die['thick'] / (E['R_die_ohm'] * w_die * D)
mat_of_layer = {}
for L in P['layers']:
    base = L['material']
    name = base + '_DIE' if L['name'] == heated else base
    mat_of_layer[L['name']] = name
    if name in m.materials.keys():
        continue
    d = P['materials'][base]
    mat = m.Material(name=name)
    mat.Conductivity(table=((d['k'],),))
    mat.Density(table=((d['rho'],),))
    mat.SpecificHeat(table=((d['cp'],),))
    sig = sigma_die if L['name'] == heated else d['sigma']
    mat.ElectricalConductivity(table=((sig,),))
    m.HomogeneousSolidSection(name='Sec_' + name, material=name, thickness=D)

# ---- geometry (same as W1) ----------------------------------------------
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

for (L, y0, y1, hw) in ybounds:
    f = p.faces.findAt(((0.5 * hw, 0.5 * (y0 + y1), 0.0),))
    region = p.Set(faces=f, name=L['name'])
    p.SectionAssignment(region=region, sectionName='Sec_' + mat_of_layer[L['name']])
p.Set(faces=p.faces, name='ALL')
p.Set(vertices=p.vertices.findAt(((0.0, y_top, 0.0),)), name='TJ')   # die top, symmetry plane

# ---- mesh ---------------------------------------------------------------
p.seedPart(size=hx, deviationFactor=0.1, minSizeFactor=0.1)
for (L, y0, y1, hw) in ybounds:
    for e in p.edges:
        v = e.getVertices()
        if len(v) != 2:
            continue
        (x0_, ya, _), (x1_, yb, _) = p.vertices[v[0]].pointOn[0], p.vertices[v[1]].pointOn[0]
        if abs(x0_ - x1_) < 1e-12 and abs(min(ya, yb) - y0) < 1e-12 and abs(max(ya, yb) - y1) < 1e-12:
            p.seedEdgeByNumber(edges=p.edges[e.index:e.index + 1], number=max(1, int(round(L['n_thru'] * P.get('mesh_refine', 1.0)))),
                               constraint=FINER)
p.setMeshControls(regions=p.faces, elemShape=QUAD, technique=STRUCTURED)
p.setElementType(regions=(p.faces,), elemTypes=(mesh.ElemType(elemCode=DC2D4E, elemLibrary=STANDARD),))
p.generateMesh()
unmeshed = p.getUnmeshedRegions()          # None when everything is meshed
if len(p.elements) == 0 or (unmeshed is not None and len(unmeshed) > 0):
    raise RuntimeError('Meshing failed: some faces are unmeshed.')
print('Nodes: %d, elements: %d' % (len(p.nodes), len(p.elements)))

# ---- step and pulse amplitude ------------------------------------------
eps = 1e-3   # 1 ms current rise/fall
pts = []
for c in range(E['n_cycles']):
    t0 = c * period
    pts += [(t0, 0.0), (t0 + eps, 1.0), (t0 + E['t_on_s'], 1.0), (t0 + E['t_on_s'] + eps, 0.0)]
pts.append((t_total, 0.0))
m.TabularAmplitude(name='Pulse', timeSpan=STEP, smooth=SOLVER_DEFAULT, data=tuple(pts))

# Optional reflow cool-down + room dwell BEFORE the pulses, so that W3 (stress)
# can use exactly the same step sequence: Cool -> Dwell -> Pulses.
W3p = P.get('w3', {})
T_init = W3p.get('T_reflow_C', P['T_cold_C'])
pre_steps = []
prev = 'Initial'
if abs(T_init - P['T_cold_C']) > 1e-6:
    m.CoupledThermalElectricStep(name='Cool', previous=prev, response=TRANSIENT,
                                 timePeriod=W3p['reflow_cool_s'], maxNumInc=100000, initialInc=0.1,
                                 minInc=1e-8, maxInc=0.05 * W3p['reflow_cool_s'], deltmx=10.0,
                                 amplitude=RAMP)        # cold plate ramps 217 -> 25 C
    pre_steps.append('Cool'); prev = 'Cool'
    if W3p.get('room_dwell_s', 0) > 0:
        m.CoupledThermalElectricStep(name='Dwell', previous=prev, response=TRANSIENT,
                                     timePeriod=W3p['room_dwell_s'], maxNumInc=100000, initialInc=0.1,
                                     minInc=1e-8, maxInc=0.1 * W3p['room_dwell_s'], deltmx=10.0)
        pre_steps.append('Dwell'); prev = 'Dwell'
else:
    T_init = P['T_cold_C']
first_step = pre_steps[0] if pre_steps else 'Pulses'
m.CoupledThermalElectricStep(name='Pulses', previous=prev, response=TRANSIENT,
                             timePeriod=t_total, maxNumInc=100000, initialInc=1e-4,
                             minInc=1e-8, maxInc=E['max_inc_s'], deltmx=5.0)

# ---- initial condition, loads, BCs --------------------------------------
m.Temperature(name='T0', createStepName='Initial', region=inst.sets['ALL'],
              distributionType=UNIFORM, magnitudes=(T_init,))

hw_base = ybounds[0][3]
a.Set(edges=inst.edges.findAt(((0.5 * hw_base, 0.0, 0.0),)), name='COLD')
m.TemperatureBC(name='ColdPlate', createStepName=first_step, region=a.sets['COLD'],
                magnitude=P['T_cold_C'])

# current in: die top edge. Half model carries I/2 over half the die width,
# so the density is I / (w_die * D).
J = I / (w_die * D)
die_top = inst.edges.findAt(((0.25 * w_die, y_top, 0.0),))
a.Surface(side1Edges=die_top, name='DIE_TOP')
m.SurfaceCurrent(name='I_in', createStepName='Pulses', region=a.surfaces['DIE_TOP'],
                 magnitude=J, amplitude='Pulse')

# ground: outer vertical edge of the copper trace
Lg = [b for b in ybounds if b[0]['name'] == E['ground_layer']][0]
a.Set(edges=inst.edges.findAt(((Lg[3], 0.5 * (Lg[1] + Lg[2]), 0.0),)), name='GROUND')
m.ElectricPotentialBC(name='Ground', createStepName=first_step, region=a.sets['GROUND'], magnitude=0.0)
# Everything below the ceramic insulator would otherwise have no potential
# reference (a singular electrical system). Ground the baseplate bottom, like a
# grounded heatsink; leakage through the ceramic is negligible.
m.ElectricPotentialBC(name='GroundBase', createStepName=first_step, region=a.sets['COLD'], magnitude=0.0)

try:
    if pre_steps:
        m.FieldOutputRequest(name='F-TE', createStepName=first_step,
                             variables=('NT', 'EPOT', 'HFL', 'ECD'), numIntervals=20)
        m.fieldOutputRequests['F-TE'].setValuesInStep(stepName='Pulses',
                                                      timeInterval=E['output_interval_s'])
    else:
        m.FieldOutputRequest(name='F-TE', createStepName='Pulses',
                             variables=('NT', 'EPOT', 'HFL', 'ECD'),
                             timeInterval=E['output_interval_s'])
except Exception as err:
    print('Using default field output (%s)' % err)

# ---- run ----------------------------------------------------------------
jname = 'W2_pulsed'
mdb.Job(name=jname, model='SiC_W2', numCpus=1)
mdb.saveAs(pathName='W2_pulsed.cae')
for ext in ('.lck', '.odb', '.sta', '.msg', '.dat', '.log', '.com', '.prt', '.sim', '.res', '.023'):
    if os.path.exists(jname + ext):
        try:
            os.remove(jname + ext)
        except OSError:
            raise RuntimeError('Cannot delete %s%s: is an old Abaqus job still running, or the odb open in CAE?' % (jname, ext))
mdb.jobs[jname].writeInput(consistencyChecking=OFF)
rc = os.system('%s job=%s interactive ask_delete=OFF' % (P.get('abaqus_cmd', 'abaqus'), jname))
print('Solver exit code: %s' % rc)
sta = jname + '.sta'
completed = os.path.exists(sta) and 'COMPLETED SUCCESSFULLY' in open(sta).read()
if not completed:
    print('*** Job did not complete. Last lines of %s:' % sta)
    if os.path.exists(sta):
        print(''.join(open(sta).readlines()[-15:]))
    print('*** Check %s.msg / %s.dat for the reason. Post-processing the frames that exist.' % (jname, jname))

# ---- post-process -------------------------------------------------------
odb = openOdb(jname + '.odb', readOnly=True)
tj_set = odb.rootAssembly.instances['STACK-1'].nodeSets['TJ']


def amp(t):
    tc = t % period
    return 1.0 if (eps <= tc <= E['t_on_s']) else 0.0


rows, V_on = [], []
for fr in odb.steps['Pulses'].frames:
    t = fr.frameValue
    T = fr.fieldOutputs['NT11'].getSubset(region=tj_set).values[0].data
    rows.append((t, T, amp(t)))
    if 'EPOT' in fr.fieldOutputs.keys() and amp(t) == 1.0:
        V_on.append((t, abs(fr.fieldOutputs['EPOT'].getSubset(region=tj_set).values[0].data)))
odb.close()

f = open('w2_Tj_history.csv', 'w')
f.write('time_s,Tj_C,current_on\n')
for r in rows:
    f.write('%.5f,%.4f,%d\n' % r)
f.close()

if not rows:
    raise RuntimeError('No frames in the odb: the job failed at the start. See %s.msg' % jname)
t_end = rows[-1][0]
n_done = int((t_end + 1e-6) // period)          # complete cycles available
c_last = max(n_done - 1, 0)
last = [r[1] for r in rows if c_last * period - 1e-9 <= r[0] <= (c_last + 1) * period + 1e-9]
print('Simulated time %.3f s of %.1f s; using cycle %d' % (t_end, t_total, c_last + 1))
res = {'Tj_max_last_cycle_C': max(last), 'Tj_min_last_cycle_C': min(last),
       'dTj_last_cycle_K': max(last) - min(last),
       'R_die_set_ohm': E['R_die_ohm'], 'current_A': I,
       'P_expected_W': I * I * E['R_die_ohm'], 'job_completed': completed,
       'simulated_time_s': t_end, 'cycle_used': c_last + 1}
V_on = [v for (t, v) in V_on if t >= c_last * period - 1e-9] or [v for (t, v) in V_on]
if V_on:
    V = sum(V_on) / len(V_on)
    res['V_die_top_V'] = V
    res['R_from_V_over_I_ohm'] = V / I
    res['P_from_V_times_I_W'] = V * I
json.dump(res, open('w2_results.json', 'w'), indent=2)
print(json.dumps(res, indent=2))

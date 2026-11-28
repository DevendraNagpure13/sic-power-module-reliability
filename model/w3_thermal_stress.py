"""W3: thermal stress, warpage and (optionally) plasticity of the SiC stack.

Run from this folder:
    abaqus cae noGUI=w3_thermal_stress.py
    abaqus cae noGUI=w3_thermal_stress.py -- my.json

Two modes (params.json -> "w3" -> "mode"):

  uniform_dT  VALIDATION. Every layer is made validation_width wide (a long
              thin strip) and heated uniformly by dT_uniform_K. Run with
              "plasticity": false and compare the fitted curvature with
              python w3_beam_check.py   (should agree within ~5%).

  from_w2     REAL RUN. Same mesh as W2; nodal temperatures are read from
              W2_pulsed.odb (sequentially coupled analysis). "uniform_width"
              MUST be the same as in the W2 run that made W2_pulsed.odb,
              or the meshes will not match.

Mechanics: plane strain CPE4I (good in bending), x = 0 symmetry (U1 = 0),
the bottom centre node is held in U2 so the stack is free to warp.
Stress free at T_stress_free_C (25 C; reflow residual stress comes later).
Writes w3_results.json.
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
W3 = P['w3']
E = P['electrical']
mode = W3['mode']
if mode not in ('uniform_dT', 'from_w2'):
    raise ValueError('w3.mode must be uniform_dT or from_w2')
D = P['depth']
heated = P['heated_layer']
w_die = [L for L in P['layers'] if L['name'] == heated][0]['width']
T0 = W3['T_stress_free_C']
period = E['t_on_s'] + E['t_off_s']
t_total = period * E['n_cycles']
w2_odb = 'W2_pulsed.odb'
if mode == 'from_w2' and not os.path.exists(w2_odb):
    raise IOError('from_w2 mode needs %s in this folder: run w2_pulsed_joule.py first' % w2_odb)

if mode == 'uniform_dT':
    hx = W3['validation_mesh_x_m']
    def layer_half_width(L):
        return 0.5 * W3['validation_width_m']
else:
    hx = P['mesh_size_x'] / P.get('mesh_refine', 1.0)   # identical to W2 so node labels match
    def layer_half_width(L):
        return 0.5 * (w_die if P.get('uniform_width') else L['width'])

use_creep = bool(W3.get('creep')) and mode == 'from_w2'
CREEP_LAW = None
if use_creep:
    for _nm in ('HYPERBOLIC_SINE', 'HYPERBSINE', 'HYPERB_SINE'):
        if _nm in globals():
            CREEP_LAW = globals()[_nm]
            break
    if CREEP_LAW is None:
        raise RuntimeError('Could not find the hyperbolic-sine creep constant in this Abaqus version')
T_init = W3.get('T_reflow_C', T0) if mode == 'from_w2' else T0   # stress-free temperature

Mdb()
m = mdb.Model(name='SiC_W3', modelType=STANDARD_EXPLICIT)
m.setValues(absoluteZero=-273.15, universalGas=8.314)   # needed by the creep law
if 'Model-1' in mdb.models.keys():
    del mdb.models['Model-1']

# ---- materials ----------------------------------------------------------
for name in sorted(set(L['material'] for L in P['layers'])):
    d = P['materials'][name]
    mat = m.Material(name=name)
    mat.Elastic(table=((d['E'], d['nu']),))
    mat.Expansion(table=((d['alpha'],),), zero=T0)
    if W3['plasticity'] and 'plastic' in d:
        rows = sorted([tuple(r) for r in d['plastic']], key=lambda r: (r[2], r[1]))
        temps = sorted(set(r[2] for r in rows))
        if len(temps) > 1:
            mat.Plastic(temperatureDependency=ON, table=tuple(rows))
        else:
            mat.Plastic(table=tuple((r[0], r[1]) for r in rows))
        print('Plasticity on for %s at T = %s C' % (name, temps))
    if use_creep and 'creep_hyperbolic_sine' in d:
        mat.Creep(law=CREEP_LAW, table=(tuple(d['creep_hyperbolic_sine']),))
        print('Hyperbolic-sine creep on for %s' % name)
    m.HomogeneousSolidSection(name='Sec_' + name, material=name, thickness=D)

# ---- geometry (identical construction to W1/W2) -------------------------
a = m.rootAssembly
a.DatumCsysByDefault(CARTESIAN)
y = 0.0
inst_names, ybounds = [], []
for L in P['layers']:
    half_w = layer_half_width(L)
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
    p.SectionAssignment(region=region, sectionName='Sec_' + L['material'])
p.Set(faces=p.faces, name='ALL')
p.Set(vertices=p.vertices.findAt(((0.0, y_top, 0.0),)), name='TJ')
p.Set(vertices=p.vertices.findAt(((0.0, 0.0, 0.0),)), name='BOT_CENTRE')
hw_base = ybounds[0][3]
p.Set(vertices=p.vertices.findAt(((hw_base, 0.0, 0.0),)), name='BOT_EDGE')
p.Set(edges=p.edges.getByBoundingBox(xMin=-1e-9, xMax=hw_base + 1e-9, yMin=-1e-9, yMax=1e-9,
                                     zMin=-1e-9, zMax=1e-9), name='BOTTOM')

# symmetry edges: every edge lying on x = 0
p.Set(edges=p.edges.getByBoundingBox(xMin=-1e-9, xMax=1e-9, yMin=-1e-9, yMax=y_top + 1e-9,
                                     zMin=-1e-9, zMax=1e-9), name='SYM')

# ---- mesh (same seeds as W2) --------------------------------------------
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
p.setElementType(regions=(p.faces,), elemTypes=(mesh.ElemType(elemCode=CPE4I, elemLibrary=STANDARD),))
p.generateMesh()
unmeshed = p.getUnmeshedRegions()
if len(p.elements) == 0 or (unmeshed is not None and len(unmeshed) > 0):
    raise RuntimeError('Meshing failed: some faces are unmeshed.')
print('Nodes: %d, elements: %d' % (len(p.nodes), len(p.elements)))

# ---- BCs ----------------------------------------------------------------
m.XsymmBC(name='Sym', createStepName='Initial', region=inst.sets['SYM'])
m.DisplacementBC(name='HoldY', createStepName='Initial', region=inst.sets['BOT_CENTRE'], u2=SET)

# ---- temperature and step -----------------------------------------------
m.Temperature(name='T0', createStepName='Initial', region=inst.sets['ALL'],
              distributionType=UNIFORM, magnitudes=(T_init,))
if mode == 'uniform_dT':
    step = 'Heat'
    m.StaticStep(name=step, previous='Initial', timePeriod=1.0, initialInc=0.1,
                 maxInc=0.25, minInc=1e-6, maxNumInc=1000)
    m.predefinedFields['T0'].setValuesInStep(stepName=step, magnitudes=(T0 + W3['dT_uniform_K'],))
else:
    step = 'Cycles'
    o2 = openOdb(w2_odb, readOnly=True)
    w2_steps = list(o2.steps.keys())                       # e.g. ['Cool', 'Dwell', 'Pulses']
    w2_last_inc = dict((k_, o2.steps[k_].frames[-1].incrementNumber) for k_ in w2_steps)
    n2 = len(o2.rootAssembly.instances['STACK-1'].nodes)
    o2.close()
    if n2 != len(p.nodes):
        raise RuntimeError('Mesh mismatch: W2 has %d nodes, W3 has %d. Use the same uniform_width '
                           'and mesh settings as the W2 run.' % (n2, len(p.nodes)))
    # W3 steps must mirror W2 steps one to one (standard sequentially coupled setup)
    want = (['Cool'] if abs(T_init - P['T_cold_C']) > 1e-6 else []) + \
           (['Dwell'] if abs(T_init - P['T_cold_C']) > 1e-6 and W3.get('room_dwell_s', 0) > 0 else []) + ['Pulses']
    if w2_steps != want:
        raise RuntimeError('W2_pulsed.odb has steps %s but W3 needs %s. Rerun w2_pulsed_joule.py with '
                           'the same params.json first.' % (w2_steps, want))

    robust = W3.get('robust_controls', True)
    # max_inc_pre_s (optional): cap on the increment in the Cool and Dwell steps. Default caps are
    # 30 s and 60 s; a smaller cap keeps the reflow path smooth when a loose cetol lets Abaqus jump
    # into a state it cannot converge from.

    def add_step(name, prev, tp, max_inc):
        # robust_controls (W5 fix): the Garofalo creep law is extremely stiff at the die-attach
        # corner, and some designs failed with "too many attempts" a few increments into the
        # Dwell step. These settings change how Abaqus reaches the solution, not the model:
        #   - no extrapolation of the previous increment (the default parabolic guess
        #     overshoots when creep relaxes stress quickly)
        #   - smaller first increment and minimum increment
        #   - more equilibrium iterations before a cutback and up to 20 cutbacks per increment
        #   - line search, and the unsymmetric solver (creep + plasticity tangent)
        ini = min(1e-3 if robust else 0.01, tp)
        mn = 1e-12 if robust else 1e-9
        if use_creep:     # creep is only active in a Visco (quasi-static, time-dependent) step
            kw = dict(name=name, previous=prev, timePeriod=tp, initialInc=ini,
                      minInc=mn, maxInc=max_inc, maxNumInc=100000, cetol=W3['cetol'])
            if robust:
                try:
                    m.ViscoStep(extrapolation=NONE, matrixStorage=UNSYMMETRIC, **kw)
                except Exception as err:
                    print('Note: ViscoStep without extrapolation/matrixStorage options (%s)' % err)
                    m.ViscoStep(**kw)
            else:
                m.ViscoStep(**kw)
        else:
            m.StaticStep(name=name, previous=prev, timePeriod=tp, initialInc=ini,
                         maxInc=max_inc, minInc=mn, maxNumInc=100000)
        if robust:
            try:
                # (I0, IR, IP, IC, IL, IG, IS, IA, IJ, IT, ISC); defaults 4,8,9,16,10,4,12,5,6,3,50
                m.steps[name].control.setValues(allowPropagation=OFF, resetDefaultValues=OFF,
                                                timeIncrementation=(8.0, 10.0, 9.0, 16.0, 10.0, 4.0,
                                                                    12.0, 20.0, 6.0, 3.0, 50.0),
                                                lineSearch=(5.0, 1.0, 0.0001, 0.25, 0.1))
            except Exception as err:
                print('Note: could not set solution controls on %s (%s)' % (name, err))

    prev = 'Initial'
    w3_names = []
    for k_ in want:
        name = step if k_ == 'Pulses' else k_
        if k_ == 'Cool':
            add_step(name, prev, W3['reflow_cool_s'], min(0.05 * W3['reflow_cool_s'], W3.get('max_inc_pre_s') or 1e30))
        elif k_ == 'Dwell':
            add_step(name, prev, W3['room_dwell_s'], min(0.1 * W3['room_dwell_s'], W3.get('max_inc_pre_s') or 1e30))
        else:
            add_step(name, prev, t_total, W3['max_inc_s'])
        w3_names.append(name)
        prev = name
    # step n of W3 reads step n of W2 (same step times, so Abaqus interpolates in time)
    for i_, (name, k_) in enumerate(zip(w3_names, want)):
        kw = dict(beginStep=i_ + 1, beginIncrement=1, endStep=i_ + 1, endIncrement=w2_last_inc[k_])
        if i_ == 0:
            m.Temperature(name='T_W2', createStepName=name, region=inst.sets['ALL'],
                          distributionType=FROM_FILE, fileName=w2_odb, interpolate=OFF,
                          absoluteExteriorTolerance=0.0, exteriorTolerance=0.05, **kw)
        else:
            m.predefinedFields['T_W2'].setValuesInStep(stepName=name, **kw)
    # the uniform initial field only sets the stress-free start; file temperatures take over
    try:
        m.predefinedFields['T0'].deactivate(w3_names[0])
    except Exception as err:
        print('Note: could not deactivate T0 (%s)' % err)

out_vars = ('S', 'E', 'PEEQ', 'U', 'NT', 'THE')
if use_creep:
    out_vars = out_vars + ('CEEQ', 'CENER', 'PENER')
first_step = w3_names[0] if mode == 'from_w2' else step
try:
    if mode == 'from_w2' and first_step != step:
        m.FieldOutputRequest(name='F-Mech', createStepName=first_step, variables=out_vars, numIntervals=10)
        m.fieldOutputRequests['F-Mech'].setValuesInStep(stepName=step, timeInterval=E['output_interval_s'])
    elif mode == 'from_w2':
        m.FieldOutputRequest(name='F-Mech', createStepName=step, variables=out_vars,
                             timeInterval=E['output_interval_s'])
    else:
        m.FieldOutputRequest(name='F-Mech', createStepName=step, variables=out_vars)
except Exception as err:
    print('Using default field output (%s)' % err)

# ---- run ----------------------------------------------------------------
jname = 'W3_' + mode
mdb.Job(name=jname, model='SiC_W3', numCpus=1)
mdb.saveAs(pathName=jname + '.cae')
# Run the solver as a separate, visible process instead of submit/waitForCompletion,
# which can wait forever if the job never starts (stale .lck file, licence queue).
for ext in ('.lck', '.odb', '.sta', '.msg', '.dat', '.log', '.com', '.prt', '.sim', '.res', '.023'):
    if os.path.exists(jname + ext):
        try:
            os.remove(jname + ext)
        except OSError:
            raise RuntimeError('Cannot delete %s%s: is an old Abaqus job still running? '
                               'End it in Task Manager (standard.exe / pre.exe) and retry.' % (jname, ext))
mdb.jobs[jname].writeInput(consistencyChecking=OFF)
cmd = '%s job=%s interactive ask_delete=OFF' % (P.get('abaqus_cmd', 'abaqus'), jname)
print('Running solver: ' + cmd)
rc = os.system(cmd)
print('Solver exit code: %s' % rc)
if rc != 0:
    print('*** Solver failed. Check %s.log and %s.msg / %s.dat' % (jname, jname, jname))
sta = jname + '.sta'
completed = os.path.exists(sta) and 'COMPLETED SUCCESSFULLY' in open(sta).read()
if not completed:
    print('*** Job did not complete. Last lines of %s:' % sta)
    if os.path.exists(sta):
        print(''.join(open(sta).readlines()[-15:]))

# ---- post-process -------------------------------------------------------
odb = openOdb(jname + '.odb', readOnly=True)
oi = odb.rootAssembly.instances['STACK-1']
frames = odb.steps[step].frames
if len(frames) < 2:
    # print what the solver managed, and its error messages, before stopping
    for k_ in odb.steps.keys():
        st_ = odb.steps[k_]
        print('Step %s: %d frames, reached t = %.4g s' % (k_, len(st_.frames),
              st_.frames[-1].frameValue if len(st_.frames) else -1))
    for ext in ('.dat', '.msg'):
        if os.path.exists(jname + ext):
            lines = open(jname + ext).readlines()
            for i_, ln in enumerate(lines):
                if '***ERROR' in ln:
                    print('%s: %s' % (ext, ''.join(lines[i_:i_ + 4]).rstrip()))
    raise RuntimeError('No result frames in step %s: see the ***ERROR lines above' % step)
coords = dict((n.label, n.coordinates) for n in oi.nodes)


def u2_at(fr, setname):
    return fr.fieldOutputs['U'].getSubset(region=oi.nodeSets[setname]).values[0].data[1]


def max_mises(fr, setname):
    vals = fr.fieldOutputs['S'].getSubset(region=oi.elementSets[setname]).values
    return max(v.mises for v in vals)


def frame_at(t):
    return min(frames, key=lambda f_: abs(f_.frameValue - t))


res = {'mode': mode, 'plasticity': bool(W3['plasticity']), 'job_completed': completed,
       'robust_controls': bool(W3.get('robust_controls', True)) if mode == 'from_w2' else None,
       'nodes': len(oi.nodes)}

if mode == 'uniform_dT':
    fr = frames[-1]
    # fit U2 = a + b x^2 over the central 40% of the bottom edge
    vals = fr.fieldOutputs['U'].getSubset(region=oi.nodeSets['BOTTOM']).values
    pts = [(coords[v.nodeLabel][0], v.data[1]) for v in vals if coords[v.nodeLabel][0] <= 0.4 * hw_base]
    n = float(len(pts))
    sx = sum(x * x for x, _ in pts); sxx = sum(x ** 4 for x, _ in pts)
    sy = sum(u for _, u in pts); sxy = sum(x * x * u for x, u in pts)
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    res['curvature_FE_1_per_m'] = -2.0 * b
    res['edge_deflection_um'] = (u2_at(fr, 'BOT_EDGE') - u2_at(fr, 'BOT_CENTRE')) * 1e6
    res['dT_K'] = W3['dT_uniform_K']
    res['max_mises_MPa'] = dict((L['name'], max_mises(fr, L['name']) / 1e6) for L in P['layers'])
    print('Compare curvature_FE_1_per_m with: python w3_beam_check.py')
else:
    c_last = E['n_cycles'] - 1
    fr_hot = frame_at(c_last * period + E['t_on_s'])     # end of last pulse (hottest)
    fr_end = frames[-1]                                   # end of last cool-down
    res['t_hot_s'] = fr_hot.frameValue
    res['Tj_hot_C'] = fr_hot.fieldOutputs['NT11'].getSubset(region=oi.nodeSets['TJ']).values[0].data \
        if 'NT11' in fr_hot.fieldOutputs.keys() else None
    res['warpage_hot_um'] = (u2_at(fr_hot, 'BOT_EDGE') - u2_at(fr_hot, 'BOT_CENTRE')) * 1e6
    res['warpage_end_um'] = (u2_at(fr_end, 'BOT_EDGE') - u2_at(fr_end, 'BOT_CENTRE')) * 1e6
    res['max_mises_hot_MPa'] = dict((L['name'], max_mises(fr_hot, L['name']) / 1e6) for L in P['layers'])
    res['max_mises_end_MPa'] = dict((L['name'], max_mises(fr_end, L['name']) / 1e6) for L in P['layers'])
    res['T_stress_free_C'] = T_init
    res['creep'] = use_creep
    pre = [k_ for k_ in odb.steps.keys() if k_ != step]
    if pre:
        fr_res = odb.steps[pre[-1]].frames[-1]       # after reflow cool-down (+ dwell)
        res['residual_mises_MPa'] = dict((L['name'], max_mises(fr_res, L['name']) / 1e6) for L in P['layers'])
        res['residual_warpage_um'] = (u2_at(fr_res, 'BOT_EDGE') - u2_at(fr_res, 'BOT_CENTRE')) * 1e6
    # inelastic quantities averaged over die-attach elements next to the die edge
    # (a band average avoids the free-edge stress singularity)
    hw_da = [b_[3] for b_ in ybounds if b_[0]['name'] == 'DIE_ATTACH'][0]
    band = W3['die_attach_band_m']
    elx = {}
    for el in oi.elementSets['DIE_ATTACH'].elements:
        elx[el.label] = sum(coords[nl][0] for nl in el.connectivity) / len(el.connectivity)

    def band_avg(fr, var):
        if var not in fr.fieldOutputs.keys():
            return None
        v = [x.data for x in fr.fieldOutputs[var].getSubset(region=oi.elementSets['DIE_ATTACH']).values
             if elx.get(x.elementLabel, 0.0) >= hw_da - band]
        return sum(v) / len(v) if v else 0.0

    def per_cycle(var):
        h = [band_avg(frame_at(c * period), var) for c in range(E['n_cycles'] + 1)]
        if h[0] is None:
            return None
        return [h[i + 1] - h[i] for i in range(E['n_cycles'])]

    for var, key in (('PEEQ', 'dPEEQ'), ('CEEQ', 'dCEEQ'), ('PENER', 'dPENER_J_per_m3'),
                     ('CENER', 'dCENER_J_per_m3')):
        pc = per_cycle(var)
        if pc is not None:
            res['die_attach_band_' + key + '_per_cycle'] = pc
    dp = res.get('die_attach_band_dPEEQ_per_cycle') or [0.0] * E['n_cycles']
    dc = res.get('die_attach_band_dCEEQ_per_cycle') or [0.0] * E['n_cycles']
    res['die_attach_band_d_inelastic_per_cycle'] = [dp[i] + dc[i] for i in range(E['n_cycles'])]
    ep = res.get('die_attach_band_dPENER_J_per_m3_per_cycle') or [0.0] * E['n_cycles']
    ec = res.get('die_attach_band_dCENER_J_per_m3_per_cycle') or [0.0] * E['n_cycles']
    res['die_attach_band_dW_inelastic_J_per_m3_per_cycle'] = [ep[i] + ec[i] for i in range(E['n_cycles'])]
odb.close()
res['mesh_refine'] = P.get('mesh_refine', 1.0)
json.dump(res, open('w3_results.json', 'w'), indent=2)
if mode == 'from_w2':   # keep one copy per mesh for the W4 convergence check
    json.dump(res, open('w3_results_mesh%g.json' % res['mesh_refine'], 'w'), indent=2)
print(json.dumps(res, indent=2))

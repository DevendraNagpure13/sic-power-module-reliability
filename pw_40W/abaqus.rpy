# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 15:06:19 2026
#

# from driverUtils import executeOnCaeGraphicsStartup
# executeOnCaeGraphicsStartup()
#: Executing "onCaeGraphicsStartup()" in the site directory ...
#: Executing "onCaeGraphicsStartup()" in the home directory ...
from abaqus import *
from abaqusConstants import *
session.Viewport(name='Viewport: 1', origin=(1.55729, 1.55556), width=229.233, 
    height=154.311)
session.viewports['Viewport: 1'].makeCurrent()
from driverUtils import executeOnCaeStartup
executeOnCaeStartup()
execfile('w3_thermal_stress.py', __main__.__dict__)
#: A new model database has been created.
#: The model "Model-1" has been created.
session.viewports['Viewport: 1'].setValues(displayedObject=None)
#: The model "SiC_W3" has been created.
#: Plasticity on for Cu at T = [25, 150] C
#: Plasticity on for SAC305 at T = [25, 125] C
#: Hyperbolic-sine creep on for SAC305
#: Warning: Final translated position of instance 'BASEPLATE' has been modified due to preexisting constraints.
#: Nodes: 1931, elements: 1820
#: Model: d:/semiconductor/w5/sweep/pw_40W/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\pw_40W\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/pw_40W/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 57.062156677246094, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     3.38639664316046e-05, 
#:     2.030346270961124e-05, 
#:     1.6402618105834307e-05, 
#:     1.4357763575389981e-05, 
#:     1.311212933311802e-05
#:   ], 
#:   "residual_warpage_um": -92.79738878831267, 
#:   "warpage_end_um": -92.82023529522121, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 24.538972, 
#:     "CU_TOP": 96.79144, 
#:     "DIE": 346.964928, 
#:     "CERAMIC": 627.482176, 
#:     "CU_BOTTOM": 96.482896, 
#:     "BASEPLATE": 82.315816, 
#:     "SOLDER": 22.511732
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 22.791082, 
#:     "CU_TOP": 94.190656, 
#:     "DIE": 277.675712, 
#:     "CERAMIC": 609.652864, 
#:     "CU_BOTTOM": 95.072752, 
#:     "BASEPLATE": 81.145592, 
#:     "SOLDER": 22.498202
#:   }, 
#:   "residual_mises_MPa": {
#:     "DIE_ATTACH": 15.435347, 
#:     "CU_TOP": 96.789176, 
#:     "DIE": 346.519264, 
#:     "CERAMIC": 627.573312, 
#:     "CU_BOTTOM": 96.543856, 
#:     "BASEPLATE": 82.726392, 
#:     "SOLDER": 22.651158
#:   }, 
#:   "die_attach_band_dPENER_J_per_m3_per_cycle": [
#:     41.2887913386027, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     1.3536878403404746e-06, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     3.2510278591264125e-05, 
#:     2.030346270961124e-05, 
#:     1.6402618105834307e-05, 
#:     1.4357763575389981e-05, 
#:     1.311212933311802e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     809.370930989593, 
#:     451.34537760415697, 
#:     347.5673828125, 
#:     296.0001627604215, 
#:     265.830078125
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     850.6597223281957, 
#:     451.34537760415697, 
#:     347.5673828125, 
#:     296.0001627604215, 
#:     265.830078125
#:   ], 
#:   "warpage_hot_um": -96.14550072001293, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

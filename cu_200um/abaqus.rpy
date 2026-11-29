# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 14:54:44 2026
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
#: Model: d:/semiconductor/w5/sweep/cu_200um/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\cu_200um\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/cu_200um/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 66.79999542236328, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     0.0002200929075399938, 
#:     8.216501252415222e-05, 
#:     6.901267139861923e-05, 
#:     6.427991320379078e-05, 
#:     6.214093688565112e-05
#:   ], 
#:   "residual_warpage_um": -97.84180292626843, 
#:   "warpage_end_um": -97.85351721802726, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 30.620362, 
#:     "CU_TOP": 95.146928, 
#:     "DIE": 350.934048, 
#:     "CERAMIC": 613.159616, 
#:     "CU_BOTTOM": 94.443056, 
#:     "BASEPLATE": 82.541208, 
#:     "SOLDER": 22.620292
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 24.892216, 
#:     "CU_TOP": 92.810608, 
#:     "DIE": 265.876, 
#:     "CERAMIC": 595.141248, 
#:     "CU_BOTTOM": 93.083248, 
#:     "BASEPLATE": 80.963728, 
#:     "SOLDER": 22.400674
#:   }, 
#:   "residual_mises_MPa": {
#:     "DIE_ATTACH": 15.580784, 
#:     "CU_TOP": 95.145504, 
#:     "DIE": 350.09424, 
#:     "CERAMIC": 613.190016, 
#:     "CU_BOTTOM": 94.507096, 
#:     "BASEPLATE": 83.073848, 
#:     "SOLDER": 22.75314
#:   }, 
#:   "die_attach_band_dPENER_J_per_m3_per_cycle": [
#:     1875.064559141795, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     6.331891596763246e-05, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     0.00015677399157236135, 
#:     8.216501252415222e-05, 
#:     6.901267139861923e-05, 
#:     6.427991320379078e-05, 
#:     6.214093688565112e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     4243.920084635407, 
#:     2029.72216796875, 
#:     1690.2599283854215, 
#:     1576.9708658854215, 
#:     1528.8787434895785
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     6118.984643777202, 
#:     2029.72216796875, 
#:     1690.2599283854215, 
#:     1576.9708658854215, 
#:     1528.8787434895785
#:   ], 
#:   "warpage_hot_um": -101.68479639105499, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

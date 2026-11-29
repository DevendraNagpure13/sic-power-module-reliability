# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 15:03:58 2026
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
#: Model: d:/semiconductor/w5/sweep/pw_30W/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\pw_30W\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/pw_30W/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 49.046653747558594, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     1.8520028485600332e-06, 
#:     1.7332010126356462e-06, 
#:     1.669027066480283e-06, 
#:     1.6162327180300334e-06, 
#:     1.5724314531926492e-06
#:   ], 
#:   "residual_warpage_um": -92.79738878831267, 
#:   "warpage_end_um": -92.81368693336844, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 16.174546, 
#:     "CU_TOP": 96.79136, 
#:     "DIE": 346.411136, 
#:     "CERAMIC": 627.461056, 
#:     "CU_BOTTOM": 96.482864, 
#:     "BASEPLATE": 82.463936, 
#:     "SOLDER": 22.515342
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 20.50307, 
#:     "CU_TOP": 94.839472, 
#:     "DIE": 292.529472, 
#:     "CERAMIC": 612.897792, 
#:     "CU_BOTTOM": 95.426832, 
#:     "BASEPLATE": 81.21228, 
#:     "SOLDER": 22.508724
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
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     1.8520028485600332e-06, 
#:     1.7332010126356462e-06, 
#:     1.669027066480283e-06, 
#:     1.6162327180300334e-06, 
#:     1.5724314531926492e-06
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     31.979654947921517, 
#:     29.298177083328483, 
#:     27.807454427093035, 
#:     26.603841145828483, 
#:     25.61181640625
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     31.979654947921517, 
#:     29.298177083328483, 
#:     27.807454427093035, 
#:     26.603841145828483, 
#:     25.61181640625
#:   ], 
#:   "warpage_hot_um": -95.30819079373032, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

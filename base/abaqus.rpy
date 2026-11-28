# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 13:19:14 2026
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
#: Model: d:/semiconductor/w5/sweep/base/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\base\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/base/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 65.07766723632812, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     0.00020157583566060566, 
#:     7.95658367375527e-05, 
#:     6.614820449613035e-05, 
#:     6.09113194514066e-05, 
#:     5.835954410334486e-05
#:   ], 
#:   "residual_warpage_um": -92.79738878831267, 
#:   "warpage_end_um": -92.83396502723917, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 30.429876, 
#:     "CU_TOP": 96.791448, 
#:     "DIE": 347.919904, 
#:     "CERAMIC": 627.4608, 
#:     "CU_BOTTOM": 96.482656, 
#:     "BASEPLATE": 82.209568, 
#:     "SOLDER": 22.507854
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 25.282866, 
#:     "CU_TOP": 93.542824, 
#:     "DIE": 264.556144, 
#:     "CERAMIC": 606.781696, 
#:     "CU_BOTTOM": 94.718504, 
#:     "BASEPLATE": 81.067208, 
#:     "SOLDER": 22.487924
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
#:     1686.9412242571514, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     5.6381889578460687e-05, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     0.00014519394608214498, 
#:     7.95658367375527e-05, 
#:     6.614820449613035e-05, 
#:     6.09113194514066e-05, 
#:     5.835954410334486e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     3947.2921549479215, 
#:     1978.5973307291715, 
#:     1622.2646484375, 
#:     1491.78173828125, 
#:     1431.2986653645785
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     5634.233379205073, 
#:     1978.5973307291715, 
#:     1622.2646484375, 
#:     1491.78173828125, 
#:     1431.2986653645785
#:   ], 
#:   "warpage_hot_um": -96.98802750790492, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

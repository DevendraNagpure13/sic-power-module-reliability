# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 14:43:16 2026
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
#: Model: d:/semiconductor/w5/sweep/da_200um/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\da_200um\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/da_200um/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 68.28659057617188, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     0.00023878947229150072, 
#:     9.480830340180488e-05, 
#:     8.321635080695464e-05, 
#:     7.864977063339572e-05, 
#:     7.63315474614501e-05
#:   ], 
#:   "residual_warpage_um": -92.35836478183046, 
#:   "warpage_end_um": -92.40006329491735, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 30.924018, 
#:     "CU_TOP": 96.792224, 
#:     "DIE": 345.331264, 
#:     "CERAMIC": 630.452032, 
#:     "CU_BOTTOM": 96.468408, 
#:     "BASEPLATE": 82.189416, 
#:     "SOLDER": 22.499478
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 25.070328, 
#:     "CU_TOP": 93.551152, 
#:     "DIE": 252.949744, 
#:     "CERAMIC": 606.736896, 
#:     "CU_BOTTOM": 94.707776, 
#:     "BASEPLATE": 81.076984, 
#:     "SOLDER": 22.477972
#:   }, 
#:   "residual_mises_MPa": {
#:     "DIE_ATTACH": 15.243113, 
#:     "CU_TOP": 96.789968, 
#:     "DIE": 341.06176, 
#:     "CERAMIC": 630.480832, 
#:     "CU_BOTTOM": 96.529536, 
#:     "BASEPLATE": 82.68548, 
#:     "SOLDER": 22.642316
#:   }, 
#:   "die_attach_band_dPENER_J_per_m3_per_cycle": [
#:     2526.755973815918, 
#:     96.35939534505223, 
#:     85.25154622395803, 
#:     79.11405436197947, 
#:     74.62613932291652
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     8.581517010952666e-05, 
#:     2.948775848684207e-06, 
#:     2.598565818819537e-06, 
#:     2.4039145500864834e-06, 
#:     2.258399035781622e-06
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     0.00015297430218197405, 
#:     9.185952755312067e-05, 
#:     8.06177849881351e-05, 
#:     7.624585608330924e-05, 
#:     7.407314842566848e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     4147.9539388020785, 
#:     2346.9376627604215, 
#:     2058.2135416666715, 
#:     1952.734537760407, 
#:     1902.588216145843
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     6674.709912617996, 
#:     2443.2970581054738, 
#:     2143.4650878906295, 
#:     2031.8485921223864, 
#:     1977.2143554687595
#:   ], 
#:   "warpage_hot_um": -96.7513769865036, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

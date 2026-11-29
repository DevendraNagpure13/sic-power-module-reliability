# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 14:41:01 2026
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
#: Model: d:/semiconductor/w5/sweep/da_150um/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\da_150um\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/da_150um/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 66.68386840820312, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     0.00021524196472455515, 
#:     8.426611869557111e-05, 
#:     7.193160126917064e-05, 
#:     6.709244917146948e-05, 
#:     6.468944290342372e-05
#:   ], 
#:   "residual_warpage_um": -92.54455653717741, 
#:   "warpage_end_um": -92.58290083380416, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 30.82518, 
#:     "CU_TOP": 96.788264, 
#:     "DIE": 345.604832, 
#:     "CERAMIC": 629.168384, 
#:     "CU_BOTTOM": 96.478048, 
#:     "BASEPLATE": 82.198248, 
#:     "SOLDER": 22.508188
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 25.2399, 
#:     "CU_TOP": 93.544104, 
#:     "DIE": 258.066336, 
#:     "CERAMIC": 606.773184, 
#:     "CU_BOTTOM": 94.715896, 
#:     "BASEPLATE": 81.07232, 
#:     "SOLDER": 22.487394
#:   }, 
#:   "residual_mises_MPa": {
#:     "DIE_ATTACH": 15.284007, 
#:     "CU_TOP": 96.786, 
#:     "DIE": 342.807584, 
#:     "CERAMIC": 629.238208, 
#:     "CU_BOTTOM": 96.539232, 
#:     "BASEPLATE": 82.700664, 
#:     "SOLDER": 22.651464
#:   }, 
#:   "die_attach_band_dPENER_J_per_m3_per_cycle": [
#:     2005.031418164571, 
#:     2.529052734375, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     6.774564371880842e-05, 
#:     7.197741069830954e-08, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     0.00014749632100574672, 
#:     8.41941412848728e-05, 
#:     7.193160126917064e-05, 
#:     6.709244917146948e-05, 
#:     6.468944290342372e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     4000.83837890625, 
#:     2118.7395833333285, 
#:     1798.42529296875, 
#:     1679.385579427093, 
#:     1622.71240234375
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     6005.869797070821, 
#:     2121.2686360677035, 
#:     1798.42529296875, 
#:     1679.385579427093, 
#:     1622.71240234375
#:   ], 
#:   "warpage_hot_um": -96.83789539849386, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

# -*- coding: mbcs -*-
#
# Abaqus/CAE Release 2021 replay file
# Internal Version: 2020_03_06-20.20.37 167380
# Run by STU-MES on Fri Nov 27 15:00:54 2026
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
#: Model: d:/semiconductor/w5/sweep/cu_800um/W2_pulsed.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          12
#: Number of Steps:              3
#: Note: could not deactivate T0 ('Temperature' object has no attribute 'deactivate')
#: The model database has been saved to "d:\semiconductor\w5\sweep\cu_800um\W3_from_w2.cae".
#: Running solver: abaqus job=W3_from_w2 interactive ask_delete=OFF
#: Solver exit code: 0
#: Model: d:/semiconductor/w5/sweep/cu_800um/W3_from_w2.odb
#: Number of Assemblies:         1
#: Number of Assembly instances: 0
#: Number of Part instances:     1
#: Number of Meshes:             1
#: Number of Element Sets:       11
#: Number of Node Sets:          14
#: Number of Steps:              3
#: {
#:   "Tj_hot_C": 60.597957611083984, 
#:   "die_attach_band_d_inelastic_per_cycle": [
#:     0.00030048699018910517, 
#:     0.00011687636530647617, 
#:     9.902888753761906e-05, 
#:     9.087555614920896e-05, 
#:     8.613821895172256e-05
#:   ], 
#:   "residual_warpage_um": -68.04584700148553, 
#:   "warpage_end_um": -68.13402433181182, 
#:   "plasticity": true, 
#:   "max_mises_end_MPa": {
#:     "DIE_ATTACH": 31.154022, 
#:     "CU_TOP": 95.92768, 
#:     "DIE": 339.307616, 
#:     "CERAMIC": 704.428672, 
#:     "CU_BOTTOM": 97.410872, 
#:     "BASEPLATE": 81.282488, 
#:     "SOLDER": 19.642744
#:   }, 
#:   "max_mises_hot_MPa": {
#:     "DIE_ATTACH": 27.1295, 
#:     "CU_TOP": 87.7546, 
#:     "DIE": 263.129904, 
#:     "CERAMIC": 667.320256, 
#:     "CU_BOTTOM": 93.686432, 
#:     "BASEPLATE": 81.1158, 
#:     "SOLDER": 21.063818
#:   }, 
#:   "residual_mises_MPa": {
#:     "DIE_ATTACH": 15.32301, 
#:     "CU_TOP": 95.92384, 
#:     "DIE": 337.592128, 
#:     "CERAMIC": 705.404224, 
#:     "CU_BOTTOM": 97.426928, 
#:     "BASEPLATE": 81.543576, 
#:     "SOLDER": 19.824448
#:   }, 
#:   "die_attach_band_dPENER_J_per_m3_per_cycle": [
#:     3515.574880282084, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "die_attach_band_dPEEQ_per_cycle": [
#:     0.00011558224503005476, 
#:     0.0, 
#:     0.0, 
#:     0.0, 
#:     0.0
#:   ], 
#:   "job_completed": true, 
#:   "die_attach_band_dCEEQ_per_cycle": [
#:     0.0001849047451590504, 
#:     0.00011687636530647617, 
#:     9.902888753761906e-05, 
#:     9.087555614920896e-05, 
#:     8.613821895172256e-05
#:   ], 
#:   "mode": "from_w2", 
#:   "mesh_refine": 2.0, 
#:   "T_stress_free_C": 217.0, 
#:   "die_attach_band_dCENER_J_per_m3_per_cycle": [
#:     5295.57080078125, 
#:     3145.224283854186, 
#:     2621.46142578125, 
#:     2391.64306640625, 
#:     2261.3837890625
#:   ], 
#:   "t_hot_s": 26.0, 
#:   "nodes": 1931, 
#:   "die_attach_band_dW_inelastic_J_per_m3_per_cycle": [
#:     8811.145681063334, 
#:     3145.224283854186, 
#:     2621.46142578125, 
#:     2391.64306640625, 
#:     2261.3837890625
#:   ], 
#:   "warpage_hot_um": -73.11881927307695, 
#:   "creep": true
#: }
print 'RT script done'
#: RT script done

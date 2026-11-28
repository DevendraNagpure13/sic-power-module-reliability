"""Analytical curvature of a free multilayer strip under a uniform temperature rise.

Plane-strain beam theory (each layer: E' = E/(1-nu^2), alpha' = (1+nu)*alpha).
Strain e(z) = e0 + k*z ; force and moment balance give e0 and k.
Compare with w3_thermal_stress.py run with uniform_width = true,
mode = uniform_dT, plasticity = false.  Run:  python w3_beam_check.py
"""
import json, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "params.json"))
dT = p["w3"]["dT_uniform_K"]
A = B = C = F = M = 0.0
z = 0.0
for L in p["layers"]:
    m = p["materials"][L["material"]]
    Ep = m["E"] / (1 - m["nu"] ** 2)
    ap = (1 + m["nu"]) * m["alpha"]
    z0, z1 = z, z + L["thick"]
    A += Ep * (z1 - z0); B += Ep * (z1**2 - z0**2) / 2; C += Ep * (z1**3 - z0**3) / 3
    F += Ep * ap * dT * (z1 - z0); M += Ep * ap * dT * (z1**2 - z0**2) / 2
    z = z1
det = A * C - B * B
e0 = (F * C - M * B) / det
k = (A * M - B * F) / det
print("Uniform dT = %.1f K, total thickness %.3f mm" % (dT, z * 1e3))
print("Curvature k = %.5f 1/m  (radius %.3f m)" % (k, 1 / k if k else float('inf')))
print("Abaqus comparison: fit U2 = a + b*x^2 on the bottom edge -> curvature = -2b should equal k")
print("(k > 0: top layers expand more -> centre bows UP; k < 0: bottom expands more -> edges curl UP)")

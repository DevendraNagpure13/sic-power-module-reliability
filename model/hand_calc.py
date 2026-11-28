"""1D series thermal-resistance check for the W1 steady thermal model.

Run:  python hand_calc.py [params.json] [--uniform]
--uniform gives every layer the die width, i.e. pure 1D heat flow. Run the
Abaqus model with "uniform_width": true and compare its peak temperature to
this number: they should agree within a few percent.
Without --uniform it also prints a rough 45-degree heat-spreading estimate
for the real stepped geometry (an engineering approximation only).
"""
import json, math, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
p = json.load(open(args[0] if args else "params.json"))
uniform = "--uniform" in sys.argv or p.get("uniform_width", False)
D, P, Tc = p["depth"], p["power_W"], p["T_cold_C"]
mats = p["materials"]
layers = p["layers"]
heated = p["heated_layer"]
w_die = [L for L in layers if L["name"] == heated][0]["width"]

print("Layer          k[W/mK]  t[mm]   R_1D[K/W]  R_spread[K/W]")
R1 = 0.0; Rs = 0.0
# walk top-down for spreading: footprint grows by 2*t per layer (45 deg), capped at layer width
w_heat = w_die
for L in reversed(layers):
    k, t = mats[L["material"]]["k"], L["thick"]
    w_layer = w_die if uniform else L["width"]
    # heated layer: uniform volumetric generation -> peak rise P*t/(2kA)
    f = 0.5 if L["name"] == heated else 1.0
    r1 = f * t / (k * w_die * D)
    if L["name"] == heated or uniform:
        rs = r1; w_out = w_heat
    else:
        w_out = min(w_heat + 2 * t, w_layer)
        # 2D trapezoid conduction (spreads in x only; depth fixed = D)
        rs = t / (k * D * w_heat) if w_out == w_heat else math.log(w_out / w_heat) * t / (k * D * (w_out - w_heat))
    R1 += r1; Rs += rs; w_heat = w_out
    print("%-13s %7.1f %7.3f %10.4f %12.4f" % (L["name"], k, t * 1e3, r1, rs))

print("\nP = %.1f W, T_cold = %.1f C, uniform_width = %s" % (P, Tc, uniform))
print("1D (no spreading):      R = %.4f K/W   T_peak = %.2f C" % (R1, Tc + P * R1))
if not uniform:
    print("45-deg spread estimate: R = %.4f K/W   T_peak = %.2f C  (rough; FE should land near/below this)" % (Rs, Tc + P * Rs))

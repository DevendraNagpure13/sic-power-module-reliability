"""W4: die-attach solder fatigue life from the stabilised W3 cycle. Plain Python 3.

Run:
    python w4_life.py                         # uses w3_results.json
    python w4_life.py w3_results_mesh1.json w3_results_mesh2.json   # + mesh convergence

Life models (SnAgCu solder, accumulated creep per cycle, volume/band averaged):
  Energy based  (Syed 2004):  N_f = 1 / (0.0019 * dW)      dW  = creep energy density per cycle [MJ/m^3 = MPa]
  Strain based  (Syed 2004):  N_f = 1 / (0.0468 * deps)    deps = creep strain per cycle [-]
Both were calibrated with averaged (not peak) values, which is why W3 reports a band
average next to the die edge. Treat the result as an order-of-magnitude estimate and use
it mainly to COMPARE designs (W5), not as an absolute guarantee.
"""
import json, sys

files = sys.argv[1:] or ["w3_results.json"]
rows = []
for fn in files:
    r = json.load(open(fn))
    dW = r["die_attach_band_dCENER_J_per_m3_per_cycle"]
    de = r["die_attach_band_dCEEQ_per_cycle"]
    dWl, del_ = dW[-1], de[-1]
    stab_W = abs(dW[-1] - dW[-2]) / dW[-1] if dW[-1] else float("nan")
    Nw = 1.0 / (0.0019 * dWl / 1e6)
    Ne = 1.0 / (0.0468 * del_)
    rows.append((fn, r.get("mesh_refine", 1.0), r.get("nodes"), dWl, del_, stab_W, Nw, Ne))
    print("\n== %s  (mesh_refine %s, %s nodes)" % (fn, r.get("mesh_refine", 1.0), r.get("nodes")))
    print("Tj swing: %.1f C peak (cycle %d of %d)" % (r.get("Tj_hot_C", float("nan")), len(dW), len(dW)))
    print("Per-cycle creep energy dW [J/m3]:", ", ".join("%.0f" % x for x in dW))
    print("Per-cycle creep strain     [-]  :", ", ".join("%.2e" % x for x in de))
    print("Stabilisation (last two cycles): %.1f %% change %s" %
          (100 * stab_W, "OK (<5%)" if stab_W < 0.05 else "-> run more cycles (raise n_cycles)"))
    print("Life, energy model : N_f = %.3g cycles" % Nw)
    print("Life, strain model : N_f = %.3g cycles" % Ne)
    print("Residual warpage %.1f um; die-attach residual von Mises %.1f MPa" %
          (r.get("residual_warpage_um", float("nan")), r.get("residual_mises_MPa", {}).get("DIE_ATTACH", float("nan"))))

if len(rows) > 1:
    base = rows[0]
    print("\n== Mesh convergence (relative to %s)" % base[0])
    for fn, mr, nn, dWl, del_, _, Nw, Ne in rows[1:]:
        ch = abs(dWl - base[3]) / base[3]
        print("mesh_refine %s: dW %.0f J/m3 (%.1f %% change) %s" %
              (mr, dWl, 100 * ch, "converged (<10%)" if ch < 0.10 else "NOT converged: refine further"))

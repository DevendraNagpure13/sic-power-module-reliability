"""W5: one-at-a-time parameter sweep. Plain Python 3 (drives Abaqus for you).

For every case it makes a folder sweep/<case>/, writes a modified params.json there,
runs W2 (pulsed Joule heating) then W3 (reflow + creep stress) in that folder, and
computes the W4 die-attach life. At the end it writes sweep/w5_summary.csv and plots.

Run from this folder (the one with params.json, w2_pulsed_joule.py, w3_thermal_stress.py):
    python w5_sweep.py --list            # show the cases, run nothing
    python w5_sweep.py --dry-run         # write the case folders + params, run nothing
    python w5_sweep.py                   # run every case (finished cases are skipped)
    python w5_sweep.py --only base,da_150um,cer_AlN     # just some cases
    python w5_sweep.py --force           # rerun cases even if they finished before
    python w5_sweep.py --collect         # no Abaqus: rebuild the CSV and plots
    python w5_sweep.py --why             # print the Abaqus error lines of cases that failed
Options:
    --mesh-refine X   mesh for ALL cases (default: the value in params.json).
                      1.0 is ~490 nodes (fits the Learning Edition 1000-node limit);
                      1.4 also fits; 2.0 (~1900 nodes) does not.
    --abaqus CMD      Abaqus command (default: "abaqus_cmd" in params.json, else "abaqus")
    --clean           after a case succeeds, delete its .odb files to save disk space

One design variable changes per case; everything else stays at the params.json baseline.
Life uses the same Syed (2004) SnAgCu models as w4_life.py, so compare cases with each
other (relative trends), not as absolute guarantees.
"""
import argparse, copy, csv, json, math, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SWEEP_DIR = os.path.join(HERE, "sweep")
SCRIPTS = ("w2_pulsed_joule.py", "w3_thermal_stress.py")

# Ceramic data that params.json does not have yet (typical AMB Si3N4 values).
EXTRA_MATERIALS = {
    "Si3N4": {"k": 90.0, "rho": 3220, "cp": 680, "sigma": 1e-10,
              "E": 310e9, "nu": 0.27, "alpha": 2.8e-6},
}

# ---- the sweep: (case id, variable, value, label) --------------------------------
# variable: "da_thick" (die-attach thickness, m), "ceramic" (material name),
#           "cu_thick" (top AND bottom DBC copper thickness, m), "power" (W while on)
# The baseline value of each variable is the "base" case; it is not repeated.
CASES = [
    ("base",       None,       None,     "baseline"),
    ("da_50um",    "da_thick", 50e-6,    "die attach 50 um"),
    ("da_75um",    "da_thick", 75e-6,    "die attach 75 um"),
    ("da_150um",   "da_thick", 150e-6,   "die attach 150 um"),
    ("da_200um",   "da_thick", 200e-6,   "die attach 200 um"),
    ("cer_AlN",    "ceramic",  "AlN",    "AlN ceramic"),
    ("cer_Si3N4",  "ceramic",  "Si3N4",  "Si3N4 ceramic"),
    ("cu_200um",   "cu_thick", 200e-6,   "DBC Cu 0.2 mm"),
    ("cu_400um",   "cu_thick", 400e-6,   "DBC Cu 0.4 mm"),
    ("cu_600um",   "cu_thick", 600e-6,   "DBC Cu 0.6 mm"),
    ("cu_800um",   "cu_thick", 800e-6,   "DBC Cu 0.8 mm"),
    ("pw_30W",     "power",    30.0,     "30 W pulses"),
    ("pw_40W",     "power",    40.0,     "40 W pulses"),
    ("pw_65W",     "power",    65.0,     "65 W pulses"),
    ("pw_80W",     "power",    80.0,     "80 W pulses"),
    # ceramics at matched delta Tj (~40 K, like the baseline): power raised so the comparison is mechanical
    ("cerT_AlN",   "ceramic_dTj40", "AlN",   "AlN, 90.5 W (dTj ~40 K)"),
    ("cerT_Si3N4", "ceramic_dTj40", "Si3N4", "Si3N4, 79.4 W (dTj ~40 K)"),
    # backup for cerT_Si3N4 with the 5 s reflow cap (not plotted; use it if cerT_Si3N4 does not converge)
    ("cerT_Si3N4_cap", "ceramic_backup", "Si3N4", "Si3N4, 79.4 W, cetol 1e-3 + 5 s cap (backup)"),
    # accuracy check, not plotted: baseline with the looser creep tolerance used for cer_AlN
    ("chk_cetol",  "check",    None,     "baseline with cer_AlN solver settings (check)"),
]

# Per-case solver overrides (merged into params.json).
# cer_AlN stopped ("time increment required is less than the minimum") at cetol 1e-4 but ran at 1e-3,
# while the baseline ran at 1e-4 but stopped at 1e-3: convergence here depends on the increment path,
# not on the tolerance alone. Both AlN and its check now use the same solver settings: cetol 1e-3 plus
# a 5 s increment cap in the reflow Cool and Dwell steps, so the path is smooth. chk_cetol is the
# baseline with exactly AlN's settings: if it matches base (3.68e5), the settings do not move the answer.
SOLVER_B = {"w3": {"cetol": 1e-3, "max_inc_pre_s": 5.0}}
def _power(P_W, n_cycles=7):
    # delta Tj is linear in power here (50 W -> 40.08 K, 65 W -> 52.10 K), so P = 50 W * 40.08 / dTj(50 W).
    # 7 cycles instead of 5: cer_Si3N4 had not stabilised after 5.
    return {"electrical": {"current_A": math.sqrt(P_W / 0.005), "n_cycles": n_cycles}, "power_W": P_W}


CASE_OVERRIDES = {
    "cer_AlN":   {"w3": {"cetol": 1e-3}},   # ran at this setting (3.77e6); with the 5 s cap it did not converge
    "chk_cetol": SOLVER_B,
    # AlN converged at cetol 1e-3 (no cap); Si3N4 converged at the default 1e-4
    "cerT_AlN":   dict(_power(90.5), w3={"cetol": 1e-3}),
    # Si3N4 at 79.4 W stopped at cetol 1e-4 ("time increment less than the minimum"): use AlN's setting,
    # and run the capped setting (validated by chk_cetol) alongside as a backup
    "cerT_Si3N4": dict(_power(79.4), w3={"cetol": 1e-3}),
    "cerT_Si3N4_cap": dict(_power(79.4), w3={"cetol": 1e-3, "max_inc_pre_s": 5.0}),
}


def deep_merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            deep_merge(dst[k], v)
        else:
            dst[k] = v

VAR_INFO = {   # axis label, unit scale for plotting, baseline getter
    "da_thick": ("Die-attach thickness [um]", 1e6),
    "ceramic":  ("Ceramic", None),
    "ceramic_dTj40": ("Ceramic, power set for delta Tj ~40 K", None),
    "cu_thick": ("DBC copper thickness, each side [mm]", 1e3),
    "power":    ("Pulse power [W]  (sets delta Tj)", 1.0),
}


def layer(P, name):
    return [L for L in P["layers"] if L["name"] == name][0]


def baseline_value(P, var):
    if var == "da_thick":
        return layer(P, "DIE_ATTACH")["thick"]
    if var in ("ceramic", "ceramic_dTj40"):
        return layer(P, "CERAMIC")["material"]
    if var == "cu_thick":
        return layer(P, "CU_TOP")["thick"]
    if var == "power":
        e = P["electrical"]
        return e["current_A"] ** 2 * e["R_die_ohm"]


def make_params(P0, var, value, mesh_refine):
    P = copy.deepcopy(P0)
    for k, v in EXTRA_MATERIALS.items():
        P["materials"].setdefault(k, v)
    P["mesh_refine"] = mesh_refine
    # the sweep is always the real run
    P["uniform_width"] = False
    P["w3"]["mode"] = "from_w2"
    if var == "da_thick":
        layer(P, "DIE_ATTACH")["thick"] = value
    elif var in ("ceramic", "ceramic_dTj40", "ceramic_backup"):
        if value not in P["materials"]:
            raise KeyError("Ceramic %s is not in params.json materials or EXTRA_MATERIALS" % value)
        layer(P, "CERAMIC")["material"] = value
    elif var == "cu_thick":
        layer(P, "CU_TOP")["thick"] = value
        layer(P, "CU_BOTTOM")["thick"] = value
    elif var == "power":
        # W2 heats through I^2 R: change the current, keep the device resistance
        P["electrical"]["current_A"] = math.sqrt(value / P["electrical"]["R_die_ohm"])
        P["power_W"] = value
    return P


def run_logged(cmd, cwd, logfile):
    """Run cmd in cwd, echo its output and keep a copy in logfile. Returns exit code."""
    print("  > " + cmd)
    with open(logfile, "w") as log:
        proc = subprocess.Popen(cmd, cwd=cwd, shell=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, universal_newlines=True)
        for line in proc.stdout:
            log.write(line)
            sys.stdout.write("    " + line)
        return proc.wait()


def life_from_w3(r):
    """Same models and inputs as w4_life.py (last, stabilised cycle)."""
    dW = r.get("die_attach_band_dCENER_J_per_m3_per_cycle") or []
    de = r.get("die_attach_band_dCEEQ_per_cycle") or []
    out = {}
    if dW:
        out["dW_J_per_m3"] = dW[-1]
        out["stabilisation_pct"] = 100 * abs(dW[-1] - dW[-2]) / dW[-1] if len(dW) > 1 and dW[-1] else float("nan")
        out["N_energy"] = 1.0 / (0.0019 * dW[-1] / 1e6) if dW[-1] > 0 else float("inf")
    if de:
        out["deps_cr"] = de[-1]
        out["N_strain"] = 1.0 / (0.0468 * de[-1]) if de[-1] > 0 else float("inf")
    return out


def failure_reason(cdir, full=False):
    """Pull the Abaqus error lines for a case that did not finish."""
    out = []
    for stage, job in (("W2", "W2_pulsed"), ("W3", "W3_from_w2")):
        for ext in (".dat", ".msg"):
            fn = os.path.join(cdir, job + ext)
            if os.path.exists(fn):
                lines = open(fn, errors="replace").readlines()
                for i, ln in enumerate(lines):
                    if "***ERROR" in ln:
                        out.append("%s%s: %s" % (job, ext, " ".join(x.strip() for x in lines[i:i + 3])))
        sta = os.path.join(cdir, job + ".sta")
        if full and os.path.exists(sta):
            out.append("%s.sta (last lines):\n      " % job + "      ".join(open(sta, errors="replace").readlines()[-6:]))
    for stage in ("w3", "w2"):
        fn = os.path.join(cdir, "log_%s.txt" % stage)
        if os.path.exists(fn):
            txt = open(fn, errors="replace").readlines()
            hits = [ln.strip() for ln in txt if any(k in ln for k in ("Error", "ERROR", "rror:", "Traceback", "***"))]
            if hits:
                out.append("log_%s.txt: %s" % (stage, " | ".join(hits[-4:])))
                if full:
                    out.append("log_%s.txt (last lines):\n      " % stage + "      ".join(txt[-20:]))
                break
    # de-duplicate, keep order
    seen, res = set(), []
    for o in out:
        if o not in seen:
            seen.add(o); res.append(o)
    return res


def summarise_case(cdir):
    s = {}
    f2, f3 = os.path.join(cdir, "w2_results.json"), os.path.join(cdir, "w3_results.json")
    if os.path.exists(f2):
        r2 = json.load(open(f2))
        s.update(Tj_max_C=r2.get("Tj_max_last_cycle_C"), Tj_min_C=r2.get("Tj_min_last_cycle_C"),
                 dTj_K=r2.get("dTj_last_cycle_K"), R_V_over_I_mohm=1e3 * r2.get("R_from_V_over_I_ohm", float("nan")),
                 w2_completed=r2.get("job_completed"))
    if os.path.exists(f3):
        r3 = json.load(open(f3))
        s.update(nodes=r3.get("nodes"), w3_completed=r3.get("job_completed"),
                 residual_warpage_um=r3.get("residual_warpage_um"),
                 warpage_hot_um=r3.get("warpage_hot_um"), warpage_end_um=r3.get("warpage_end_um"),
                 da_residual_mises_MPa=(r3.get("residual_mises_MPa") or {}).get("DIE_ATTACH"),
                 da_hot_mises_MPa=(r3.get("max_mises_hot_MPa") or {}).get("DIE_ATTACH"))
        s.update(life_from_w3(r3))
    return s


def run_case(cid, P, abaqus, clean):
    cdir = os.path.join(SWEEP_DIR, cid)
    t0 = time.time()
    for fn in ("w2_results.json", "w3_results.json", "case_done.json"):   # no stale results
        if os.path.exists(os.path.join(cdir, fn)):
            os.remove(os.path.join(cdir, fn))
    rc2 = run_logged('%s cae noGUI=w2_pulsed_joule.py -- params.json' % abaqus, cdir, os.path.join(cdir, "log_w2.txt"))
    ok2 = os.path.exists(os.path.join(cdir, "w2_results.json")) and \
        json.load(open(os.path.join(cdir, "w2_results.json"))).get("job_completed")
    if not ok2:
        return False, "W2 failed (exit %s): see sweep/%s/log_w2.txt and W2_pulsed.msg" % (rc2, cid)
    rc3 = run_logged('%s cae noGUI=w3_thermal_stress.py -- params.json' % abaqus, cdir, os.path.join(cdir, "log_w3.txt"))
    f3 = os.path.join(cdir, "w3_results.json")
    ok3 = os.path.exists(f3) and json.load(open(f3)).get("job_completed")
    if not ok3:
        return False, "W3 failed (exit %s): see sweep/%s/log_w3.txt and W3_from_w2.msg" % (rc3, cid)
    json.dump({"finished": time.strftime("%Y-%m-%d %H:%M:%S"), "minutes": (time.time() - t0) / 60},
              open(os.path.join(cdir, "case_done.json"), "w"), indent=2)
    if clean:
        for fn in os.listdir(cdir):
            if fn.endswith(".odb"):
                os.remove(os.path.join(cdir, fn))
    return True, "%.1f min" % ((time.time() - t0) / 60)


def collect(P0, cases):
    rows = []
    for cid, var, value, label in CASES:
        if cid not in cases:
            continue
        cdir = os.path.join(SWEEP_DIR, cid)
        row = {"case": cid, "variable": var or "baseline", "value": value if value is not None else "", "label": label,
               "status": "done" if os.path.exists(os.path.join(cdir, "case_done.json")) else "not run / failed"}
        row.update(summarise_case(cdir))
        if row["status"] != "done":
            fr = failure_reason(cdir)
            row["failure"] = fr[0][:300] if fr else ""
        rows.append(row)
    base = [r for r in rows if r["case"] == "base" and r.get("N_energy")]
    def lesit(r):   # thermal-only life factor (Held et al. 1997, LESIT): dTj^-5.039 * exp(Ea / k Tm)
        Tm = 0.5 * (r["Tj_max_C"] + r["Tj_min_C"]) + 273.15
        return r["dTj_K"] ** -5.039 * math.exp(9.89e-20 / 1.380649e-23 / Tm)
    for r in rows:
        if base and r.get("N_energy"):
            r["life_vs_base"] = r["N_energy"] / base[0]["N_energy"]
        if base and r.get("dTj_K") and base[0].get("dTj_K"):
            r["lesit_thermal_vs_base"] = lesit(r) / lesit(base[0])
            if r.get("life_vs_base"):
                # what is left after removing the change in dTj and Tm = the mechanical (design) effect
                r["life_vs_base_same_dTj"] = r["life_vs_base"] / r["lesit_thermal_vs_base"]
    cols = ["case", "variable", "value", "label", "status", "nodes", "Tj_max_C", "Tj_min_C", "dTj_K",
            "R_V_over_I_mohm", "residual_warpage_um", "warpage_hot_um", "warpage_end_um",
            "da_residual_mises_MPa", "da_hot_mises_MPa", "dW_J_per_m3", "deps_cr", "stabilisation_pct",
            "N_energy", "N_strain", "life_vs_base", "lesit_thermal_vs_base", "life_vs_base_same_dTj", "failure"]
    out = os.path.join(SWEEP_DIR, "w5_summary.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("\nWrote " + out)
    print("%-11s %8s %8s %11s %11s %9s %7s %8s" % ("case", "dTj[K]", "Tjmax", "N_energy", "N_strain", "warp[um]", "vsBase", "sameDTj"))
    for r in rows:
        def g(k, fmt):
            v = r.get(k)
            return fmt % v if isinstance(v, (int, float)) else "-"
        print("%-11s %8s %8s %11s %11s %9s %7s %8s" % (r["case"], g("dTj_K", "%.1f"), g("Tj_max_C", "%.1f"),
              g("N_energy", "%.3g"), g("N_strain", "%.3g"), g("residual_warpage_um", "%.1f"), g("life_vs_base", "%.2f"),
              g("life_vs_base_same_dTj", "%.2f")))
        if r["status"] != "done" and r.get("failure"):
            print("    failed: " + r["failure"])
        if isinstance(r.get("stabilisation_pct"), float) and r["stabilisation_pct"] > 5:
            print("    note: %s not stabilised (%.1f %% change in last cycle); raise n_cycles for it"
                  % (r["case"], r["stabilisation_pct"]))
    plot(P0, rows)
    return rows


def plot(P0, rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not found: run  python -m pip install matplotlib  then  python w5_sweep.py --collect")
        return
    BLUE, ORANGE, INK, GRID = "#257de0", "#f47230", "#333333", "#e3e3e3"
    base = [r for r in rows if r["case"] == "base"]
    base = base[0] if base else None

    def series(var):
        pts = [r for r in rows if r["variable"] == var]
        if base:
            pts = pts + [dict(base, value=baseline_value(P0, var))]
        scale = VAR_INFO[var][1]
        if scale is None:   # categorical (ceramic): keep a fixed order
            order = ["Al2O3", "AlN", "Si3N4"]
            pts.sort(key=lambda r: order.index(r["value"]) if r["value"] in order else 99)
            xs = list(range(len(pts)))
            ticks = [str(r["value"]) for r in pts]
        else:
            pts.sort(key=lambda r: float(r["value"]))
            xs = [float(r["value"]) * scale for r in pts]
            ticks = None
        return pts, xs, ticks

    def style(ax, var, ticks, xs):
        ax.set_xlabel(VAR_INFO[var][0], color=INK)
        ax.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#9c9c9c")
        ax.tick_params(colors=INK)
        if ticks:
            ax.set_xticks(xs)
            ax.set_xticklabels(ticks)

    def is_base(r):
        return r["case"] == "base"

    vars_ = [v for v in VAR_INFO if any(r["variable"] == v for r in rows)]
    if not vars_:
        print("No sweep results yet to plot.")
        return
    figs = (("life", "Die-attach fatigue life (Syed 2004 models)", "Cycles to failure"),
            ("warpage", "Residual warpage after reflow (edge minus centre)", "Warpage [um]"),
            ("dTj", "Junction temperature swing, last cycle", "delta Tj [K]"))
    for key, title, ylab in figs:
        n = len(vars_)
        ncol = 2 if n > 1 else 1
        nrow = int(math.ceil(n / float(ncol)))
        fig, axs = plt.subplots(nrow, ncol, figsize=(5.2 * ncol, 3.8 * nrow), squeeze=False)
        for i, var in enumerate(vars_):
            ax = axs[i // ncol][i % ncol]
            pts, xs, ticks = series(var)
            if key == "life":
                for k_, col, lab in (("N_energy", BLUE, "energy model"), ("N_strain", ORANGE, "strain model")):
                    xy = [(x, r[k_]) for x, r in zip(xs, pts) if isinstance(r.get(k_), float) and math.isfinite(r[k_])]
                    if xy:
                        ax.plot([a for a, _ in xy], [b for _, b in xy], "o" if ticks else "-o", color=col, lw=2, ms=7, label=lab)
                ax.set_yscale("log")
                ys = [r[k_] for r in pts for k_ in ("N_energy", "N_strain")
                      if isinstance(r.get(k_), float) and math.isfinite(r[k_]) and r[k_] > 0]
                if ys and max(ys) / min(ys) < 4:   # small change: don't let autoscale exaggerate it
                    g = math.sqrt(max(ys) * min(ys))
                    ax.set_ylim(g / 2.5, g * 2.5)
            else:
                k_ = "residual_warpage_um" if key == "warpage" else "dTj_K"
                xy = [(x, r[k_]) for x, r in zip(xs, pts) if isinstance(r.get(k_), (int, float))]
                if xy:
                    ax.plot([a for a, _ in xy], [b for _, b in xy], "o" if ticks else "-o", color=BLUE, lw=2, ms=7)
            # ring the baseline point
            for x, r in zip(xs, pts):
                if is_base(r):
                    yk = "N_energy" if key == "life" else ("residual_warpage_um" if key == "warpage" else "dTj_K")
                    if isinstance(r.get(yk), (int, float)):
                        ax.plot([x], [r[yk]], "o", ms=12, mfc="none", mec=INK, mew=1.2)
                        ax.annotate("baseline", (x, r[yk]), textcoords="offset points", xytext=(8, 6),
                                    fontsize=8, color=INK)
            style(ax, var, ticks, xs)
            ax.set_ylabel(ylab, color=INK)
            if key == "life" and i == 0:
                ax.legend(frameon=False, fontsize=9)
        for j in range(n, nrow * ncol):
            axs[j // ncol][j % ncol].axis("off")
        fig.suptitle(title, color=INK, fontsize=12)
        fig.tight_layout()
        out = os.path.join(SWEEP_DIR, "w5_%s.png" % key)
        fig.savefig(out, dpi=150)
        plt.close(fig)
        print("Wrote " + out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--why", action="store_true", help="print the Abaqus errors of cases that did not finish")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--mesh-refine", type=float, default=None)
    ap.add_argument("--abaqus", default=None)
    ap.add_argument("--params", default=os.path.join(HERE, "params.json"))
    a = ap.parse_args()

    P0 = json.load(open(a.params))
    mesh_refine = a.mesh_refine if a.mesh_refine is not None else P0.get("mesh_refine", 1.0)
    abaqus = a.abaqus or P0.get("abaqus_cmd", "abaqus")
    ids = [c[0] for c in CASES]
    want = [s.strip() for s in a.only.split(",") if s.strip()] or ids
    bad = [s for s in want if s not in ids]
    if bad:
        sys.exit("Unknown case(s): %s. Known: %s" % (", ".join(bad), ", ".join(ids)))

    if a.list:
        for cid, var, value, label in CASES:
            print("%-11s %-9s %-10s %s" % (cid, var or "-", value if value is not None else "-", label))
        print("%d cases, mesh_refine %s" % (len(CASES), mesh_refine))
        return
    if a.collect:
        collect(P0, want)
        return
    if a.why:
        for cid in want:
            cdir = os.path.join(SWEEP_DIR, cid)
            if os.path.exists(os.path.join(cdir, "case_done.json")) or not os.path.isdir(cdir):
                continue
            print("\n=== %s" % cid)
            for line in failure_reason(cdir, full=True) or ["no error lines found; send sweep/%s/log_w3.txt" % cid]:
                print("  " + line)
        return

    if mesh_refine > 1.4:
        print("Note: mesh_refine %s is about %d nodes; the Abaqus Learning Edition stops at 1000 (use 1.0 or 1.4)."
              % (mesh_refine, int(490 * mesh_refine ** 2)))
    os.makedirs(SWEEP_DIR, exist_ok=True)
    todo = []
    for cid, var, value, label in CASES:
        if cid not in want:
            continue
        cdir = os.path.join(SWEEP_DIR, cid)
        os.makedirs(cdir, exist_ok=True)
        P = make_params(P0, var, value, mesh_refine)
        deep_merge(P, CASE_OVERRIDES.get(cid, {}))
        P["_w5_case"] = {"id": cid, "variable": var, "value": value, "label": label}
        old = os.path.join(cdir, "params.json")
        same = os.path.exists(old) and json.load(open(old)) == json.loads(json.dumps(P))
        json.dump(P, open(old, "w"), indent=2)
        for s in SCRIPTS:
            shutil.copy2(os.path.join(HERE, s), cdir)
        done = os.path.exists(os.path.join(cdir, "case_done.json"))
        if done and same and not a.force:
            print("skip %-11s (finished before with the same params; --force to rerun)" % cid)
            continue
        todo.append((cid, P, label))
    if a.dry_run:
        print("Dry run: wrote params for %d case(s) in %s; would run: %s"
              % (len(want), SWEEP_DIR, ", ".join(c[0] for c in todo) or "nothing"))
        return

    durations, failed = [], []
    for i, (cid, P, label) in enumerate(todo):
        eta = ""
        if durations:
            eta = ", about %.0f min left" % (sum(durations) / len(durations) * (len(todo) - i) / 60)
        print("\n=== [%d/%d] %s: %s (mesh_refine %s%s)" % (i + 1, len(todo), cid, label, mesh_refine, eta))
        t0 = time.time()
        ok, msg = run_case(cid, P, abaqus, a.clean)
        durations.append(time.time() - t0)
        print("=== %s: %s" % (cid, "OK, " + msg if ok else "FAILED, " + msg))
        if not ok:
            failed.append((cid, msg))
    collect(P0, ids)   # table and plots always cover every case that has results
    if failed:
        print("\n%d case(s) failed (the others still ran):" % len(failed))
        for cid, msg in failed:
            print("  %s: %s" % (cid, msg))
        print("Fix the cause, then run  python w5_sweep.py --only " + ",".join(c for c, _ in failed))


if __name__ == "__main__":
    main()

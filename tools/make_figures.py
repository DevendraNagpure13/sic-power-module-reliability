"""Build the final report figures from results/w5_summary_all.csv and model/params.json.

Run from the repo root:   python tools/make_figures.py
Needs matplotlib (python -m pip install matplotlib). No Abaqus needed.
Writes PNG (300 dpi) and PDF versions of each figure to figures/.
"""
import csv, json, math, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "results", "w5_summary_all.csv")
PARAMS = os.path.join(ROOT, "model", "params.json")
OUT = os.path.join(ROOT, "figures")

# ---- style ---------------------------------------------------------------
TEXT, TEXT2, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#b3b3b3"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"   # categorical slots 1-3
BAND = "#eaf3fd"                                         # recommended window (blue 100, lightened)

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.titlesize": 9.5, "axes.titleweight": "semibold", "axes.titlelocation": "left",
    "axes.labelsize": 8.5, "axes.labelcolor": TEXT, "axes.edgecolor": AXIS,
    "axes.linewidth": 0.8, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.minor.size": 0, "ytick.minor.size": 0,
    "legend.frameon": False, "legend.fontsize": 8, "text.color": TEXT,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
    "lines.linewidth": 2, "lines.markersize": 6,
})


def load():
    rows = {}
    with open(CSV) as f:
        for r in csv.DictReader(f):
            for k, v in r.items():
                try:
                    r[k] = float(v)
                except (TypeError, ValueError):
                    pass
            rows[r["case"]] = r
    return rows


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, "%s.%s" % (name, ext)))
    plt.close(fig)
    print("wrote figures/%s.png/.pdf" % name)


def ref_line(ax, y=1.0, horizontal=True):
    (ax.axhline if horizontal else ax.axvline)(y, color=TEXT2, lw=0.9, ls=(0, (3, 2)), zorder=1)


# ---- Fig 1: stack cross-section -------------------------------------------
def fig_stack():
    P = json.load(open(PARAMS))
    fill = {"Cu": "#e8a77a", "SAC305": "#b9bec6", "Al2O3": "#f3efe4", "SiC": "#4a4f57"}
    names = {"BASEPLATE": "Cu baseplate", "SOLDER": "Substrate solder (SAC305)",
             "CU_BOTTOM": "DBC Cu (bottom)", "CERAMIC": "Ceramic (Al$_2$O$_3$, swept)",
             "CU_TOP": "DBC Cu (top)", "DIE_ATTACH": "Die attach (SAC305, swept)",
             "DIE": "SiC die (heat source)"}
    # display heights: thin layers are exaggerated so every layer is visible (not to scale)
    disp = lambda t: 0.55 + 2.6 * math.sqrt(t / 0.003)
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.grid(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    y = 0.0
    W = 30.0
    for L in P["layers"]:
        w = L["width"] * 1e3
        h = disp(L["thick"])
        ax.add_patch(Rectangle((-w / 2, y), w, h, fc=fill[L["material"]], ec="white", lw=1.2, zorder=2))
        ty = y + h / 2
        ax.plot([w / 2 + 0.3, W / 2 + 1.2], [ty, ty], color=AXIS, lw=0.6, zorder=1)
        ax.text(W / 2 + 1.5, ty, "%s  %.0f µm" % (names[L["name"]], L["thick"] * 1e6) if L["thick"] < 1e-3
                else "%s  %.1f mm" % (names[L["name"]], L["thick"] * 1e3),
                va="center", ha="left", fontsize=7.6, color=TEXT)
        top_die = y + h
        y += h
    # cold plate
    ax.add_patch(Rectangle((-W / 2, -0.55), W, 0.45, fc="#cce3fd", ec="none", zorder=2))
    ax.text(-W / 2 - 0.6, -0.33, "Cold plate 25 °C", ha="right", va="center", fontsize=7.6, color=TEXT2)
    # heat input on die
    for x in (-1.6, 0, 1.6):
        ax.add_patch(FancyArrowPatch((x, top_die + 1.35), (x, top_die + 0.15), arrowstyle="-|>",
                                     mutation_scale=8, color=ORANGE, lw=1.4, zorder=3))
    ax.text(-2.8, top_die + 0.8, "Joule heating\n100 A pulses, 2 s on / 4 s off", ha="right",
            va="center", fontsize=7.6, color=TEXT)
    # symmetry line
    ax.plot([0, 0], [-0.7, top_die + 1.6], color=TEXT2, lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=4)
    ax.text(0.3, -0.95, "x = 0 symmetry (model is the right half)", fontsize=7, color=TEXT2, va="top")
    ax.text(-W / 2, top_die + 1.7, "2D plane-strain slice, 30 mm wide, layer thicknesses not to scale",
            fontsize=7, color=TEXT2, va="bottom")
    ax.set_xlim(-W / 2 - 7, W / 2 + 15.5)
    ax.set_ylim(-1.4, top_die + 2.3)
    save(fig, "fig1_stack")


# ---- Fig 2: die-attach and DBC copper thickness ---------------------------
def fig_geometry(R):
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.6), sharey=True)
    specs = [
        (axs[0], ["da_50um", "da_75um", "base", "da_150um", "da_200um"], [50, 75, 100, 150, 200],
         "Die-attach thickness [µm]", (75, 100), "a  Die-attach (SAC305) thickness"),
        (axs[1], ["cu_200um", "base", "cu_400um", "cu_600um", "cu_800um"], [0.2, 0.3, 0.4, 0.6, 0.8],
         "DBC copper thickness, top and bottom [mm]", (0.2, 0.3), "b  DBC copper thickness"),
    ]
    for ax, cases, xs, xlabel, band, title in specs:
        fp = [R[c]["life_vs_base"] for c in cases]
        sd = [R[c]["life_vs_base_same_dTj"] for c in cases]
        ax.axvspan(*band, color=BAND, zorder=0, lw=0)
        ref_line(ax)
        ax.plot(xs, sd, color=ORANGE, marker="o", ms=5.5, mec="white", mew=1.2, zorder=3,
                label="At baseline ΔTj (mechanical effect)")
        ax.plot(xs, fp, color=BLUE, marker="o", ms=5.5, mec="white", mew=1.2, zorder=4,
                label="At fixed 50 W (net, as built)")
        bi = cases.index("base")
        ax.plot(xs[bi], 1, "o", ms=8, mfc="none", mec=TEXT, mew=1.1, zorder=5)
        ax.set_xlabel(xlabel)
        ax.set_title(title)
        ax.text(sum(band) / 2, 0.205, "recommended", ha="center", va="bottom", fontsize=7, color=BLUE)
        # direct labels at the right end
        ax.annotate("%.2f×" % sd[-1], (xs[-1], sd[-1]), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=7.5, color=TEXT)
        ax.annotate("%.2f×" % fp[-1], (xs[-1], fp[-1]), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=7.5, color=TEXT)
    axs[0].set_xlim(35, 225); axs[1].set_xlim(0.14, 0.9)
    axs[0].set_ylim(0.2, 1.4)
    axs[0].set_ylabel("Die-attach life / baseline")
    axs[0].annotate("baseline", (100, 1), xytext=(6, 7), textcoords="offset points", fontsize=7, color=TEXT2)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc="upper left", bbox_to_anchor=(0.06, 1.02), ncol=2)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    save(fig, "fig2_geometry")


# ---- Fig 3: life vs junction temperature swing ----------------------------
def fig_dTj(R):
    cases = ["pw_30W", "pw_40W", "base", "pw_65W", "pw_80W"]
    pw = [30, 40, 50, 65, 80]
    dT = [R[c]["dTj_K"] for c in cases]
    life = [R[c]["life_vs_base"] for c in cases]
    b = R["base"]

    def lesit(dtj):  # same definition as w5_sweep.py, Tj_min = 25 C
        Tm = 25 + dtj / 2 + 273.15
        return dtj ** -5.039 * math.exp(9.89e-20 / 1.380649e-23 / Tm)
    xs = [20 + i * 0.5 for i in range(101)]
    lb = lesit(b["dTj_K"])
    fig, ax = plt.subplots(figsize=(3.3, 3.05))
    ax.set_xscale("log"); ax.set_yscale("log")
    ref_line(ax)
    ax.plot(xs, [lesit(x) / lb for x in xs], color=TEXT2, lw=1.4, zorder=2,
            label="LESIT empirical (Held 1997)")
    ax.plot(dT, life, color=BLUE, marker="o", ms=6, mec="white", mew=1.2, zorder=4,
            label="This model (FE + Syed 2004)")
    for x, y, p in zip(dT, life, pw):
        ax.annotate("%d W" % p, (x, y), xytext=(5, 3), textcoords="offset points", fontsize=7, color=TEXT2)
    # local slope through 40-65 W
    s = math.log(life[3] / life[1]) / math.log(dT[3] / dT[1])
    ax.text(0.97, 0.95, "local slope ≈ ΔTj$^{%.0f}$\nnear baseline" % s, transform=ax.transAxes,
            ha="right", va="top", fontsize=7.5, color=TEXT)
    ax.set_xticks([20, 30, 40, 50, 60, 70]); ax.set_xticklabels(["20", "30", "40", "50", "60", "70"])
    ax.set_yticks([0.1, 1, 10]); ax.set_yticklabels(["0.1×", "1×", "10×"])
    ax.set_xlim(20, 72); ax.set_ylim(0.03, 150)
    ax.set_xlabel("Junction temperature swing ΔTj [K]")
    ax.set_ylabel("Die-attach life / baseline")
    ax.set_title("c  ΔTj sets life")
    ax.legend(loc="lower left", fontsize=7.2)
    fig.tight_layout()
    save(fig, "fig3_dTj_life")


# ---- Fig 4: ceramic choice -------------------------------------------------
def fig_ceramic(R):
    cer = ["Al$_2$O$_3$", "AlN", "Si$_3$N$_4$"]
    fixed = [R["base"], R["cer_AlN"], R["cer_Si3N4"]]
    match = [R["base"], R["cerT_AlN"], R["cerT_Si3N4"]]
    fig, ax = plt.subplots(figsize=(3.3, 3.05))
    ax.set_xscale("log")
    ref_line(ax, 1.0, horizontal=False)
    ys = [2, 1, 0]
    for i, y in enumerate(ys):
        a, m = fixed[i]["life_vs_base"], match[i]["life_vs_base"]
        ax.plot([m, a], [y, y], color=GRID, lw=3, zorder=1, solid_capstyle="round")
        unstab = fixed[i]["stabilisation_pct"] > 10
        ax.plot(a, y, "o", ms=7, mfc="white" if unstab else BLUE, mec=BLUE, mew=1.6, zorder=3)
        ax.plot(m, y, "s", ms=6.5, color=ORANGE, mec="white", mew=1.0, zorder=3)
        if i:
            ax.annotate("%.1f×\nΔTj %.0f K" % (a, fixed[i]["dTj_K"]), (a, y), xytext=(0, 7),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7, color=TEXT)
            ax.annotate("%.2f×" % m, (m, y), xytext=(0, -8), textcoords="offset points",
                        ha="center", va="top", fontsize=7, color=TEXT)
        warp = match[i]["residual_warpage_um"]
        ax.text(42, y, ("%.0f µm" % warp).replace("-", "\u2212"), ha="right", va="center", fontsize=7, color=TEXT2)
    ax.text(42, 2.62, "residual\nwarpage", ha="right", va="bottom", fontsize=6.8, color=TEXT2)
    ax.set_yticks(ys); ax.set_yticklabels(cer, color=TEXT, fontsize=8.5)
    ax.grid(axis="y", visible=False)
    ax.set_xticks([0.3, 1, 3, 10]); ax.set_xticklabels(["0.3×", "1×", "3×", "10×"])
    ax.set_xlim(0.25, 45); ax.set_ylim(-0.75, 3.15)
    ax.set_xlabel("Die-attach life / baseline (Al$_2$O$_3$, 50 W)")
    ax.set_title("d  Ceramic: thermal gain vs mechanical cost")
    ax.plot([], [], "o", color=BLUE, label="Fixed 50 W (ΔTj drops)")
    ax.plot([], [], "s", color=ORANGE, label="Matched ΔTj ≈ 40 K")
    ax.plot([], [], "o", mfc="white", mec=BLUE, mew=1.6, label="not stabilised (18.6 %)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, fontsize=6.8,
              handletextpad=0.3, columnspacing=0.8)
    fig.tight_layout()
    save(fig, "fig4_ceramic")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    R = load()
    fig_stack()
    fig_geometry(R)
    fig_dTj(R)
    fig_ceramic(R)

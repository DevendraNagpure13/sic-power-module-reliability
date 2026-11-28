"""Build the 2-page technical report (report/sic_module_reliability_report.pdf).

Run from the repo root after tools/make_figures.py:   python tools/build_report.py
Needs reportlab (python -m pip install reportlab). Numbers come from results/w5_summary_all.csv.
"""
import csv, os

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = lambda n: os.path.join(ROOT, "figures", n)
OUT = os.path.join(ROOT, "report", "sic_module_reliability_report.pdf")
AUTHOR = "Dev"          # change to your full name

R = {r["case"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results", "w5_summary_all.csv")))}
f = lambda c, k: float(R[c][k])

# Fonts: DejaVu has every symbol we need (Δ, µ, ≈). matplotlib ships it, so this works on any OS.
import matplotlib
FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for name, fn in (("Body", "DejaVuSans.ttf"), ("Body-B", "DejaVuSans-Bold.ttf"),
                 ("Body-I", "DejaVuSans-Oblique.ttf"), ("Body-BI", "DejaVuSans-BoldOblique.ttf")):
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, fn)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")

INK, INK2, ACCENT, RULE = colors.HexColor("#191919"), colors.HexColor("#555555"), \
    colors.HexColor("#1b64be"), colors.HexColor("#d0d0d0")
st = dict(
    title=ParagraphStyle("t", fontName="Body-B", fontSize=14.5, leading=17.5, textColor=INK),
    sub=ParagraphStyle("s", fontName="Body", fontSize=8.2, leading=10.5, textColor=INK2),
    h=ParagraphStyle("h", fontName="Body-B", fontSize=9.6, leading=12, textColor=ACCENT,
                     spaceBefore=5, spaceAfter=1.5),
    p=ParagraphStyle("p", fontName="Body", fontSize=8.15, leading=10.6, textColor=INK,
                     alignment=TA_JUSTIFY, spaceAfter=3),
    cap=ParagraphStyle("c", fontName="Body", fontSize=7.2, leading=9, textColor=INK2, spaceAfter=4),
    cell=ParagraphStyle("cell", fontName="Body", fontSize=7.3, leading=8.9, textColor=INK),
    cellb=ParagraphStyle("cellb", fontName="Body-B", fontSize=7.3, leading=8.9, textColor=INK),
    rule=ParagraphStyle("r", fontName="Body", fontSize=8.6, leading=11.4, textColor=INK),
    ref=ParagraphStyle("ref", fontName="Body", fontSize=6.9, leading=8.6, textColor=INK2),
)
P = lambda t, s="p": Paragraph(t, st[s])
W = A4[0] - 2 * 15 * mm


def img(name, width):
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(FIG(name)).getSize()
    return Image(FIG(name), width=width, height=width * ih / iw)


base_N = f("base", "N_energy")
story = [
    P("Power-cycling reliability of a SiC power module: a simplified FE study of die-attach fatigue", "title"),
    Spacer(1, 2),
    P("%s · Abaqus/Standard 2D thermal-electrical-structural model with Python automation · "
      "code and data: see repository README" % AUTHOR, "sub"),
    Spacer(1, 4),
    P("<b>Summary.</b> A single-die SiC module was modelled as a 2D cross-section and loaded with pulsed "
      "current. The die-attach solder life was predicted from the creep energy of the stabilised cycle, "
      "and a 15-case parameter sweep (die-attach thickness, DBC copper thickness, ceramic, power) ranked "
      "the design levers. The junction temperature swing ΔTj dominates: near the baseline, life scales "
      "as about ΔTj<sup>−7</sup>, so a 10 % cut in ΔTj roughly doubles life. Die-attach thickness moves "
      "life by −28 to +24 % at constant ΔTj, and thicker DBC copper costs up to 70 %. The result is one design rule (Section 5)."),
    P("1  Model", "h"),
    img("fig1_stack.png", W * 0.74),
    P("<b>Figure 1.</b> Modelled stack (baseline). Half symmetry about x = 0; the cold plate is an ideal 25 °C "
      "boundary; all interfaces are bonded (shared nodes).", "cap"),
    P("The analysis is sequentially coupled. <b>(i) Thermal-electrical</b> (DC2D4E, transient): the die "
      "conductivity is set so its resistance equals an on-state resistance of 5 mΩ, so 100 A gives I²R = 50 W; "
      "five pulses of 2 s on / 4 s off. <b>(ii) Thermal stress</b> (CPE4I, plane strain) reads the nodal "
      "temperatures step by step. The stack is stress-free at the SAC305 solidification temperature (217 °C), "
      "cools to 25 °C over 600 s, dwells 600 s and is then power-cycled, so reflow residual stress is included. "
      "SAC305 is elastic-plastic with Garofalo (sinh) creep (Schubert et al. 2003); Cu is elastic-plastic; SiC "
      "and ceramics are elastic. <b>(iii) Life</b>: the creep energy density per cycle ΔW is averaged over a "
      "0.5 mm band of the die attach next to the die edge (the failure-initiation site), taken from the last "
      "cycle, and converted with the Syed (2004) SnAgCu model N<sub>f</sub> = (0.0019·ΔW[MPa])<sup>−1</sup>. "
      "A strain-based Syed model agrees within 1 % at baseline. The sweep (mesh 1931 nodes) is driven by a Python script "
      "that writes one folder per case and changes one variable at a time."),
    P("2  Verification", "h"),
]

rows = [["Check", "Model", "Reference", "Result"],
        ["W1 steady peak T, uniform-width stack (50 W)", "82.57 °C", "1D resistance hand calc 82.57 °C", "<0.1 %"],
        ["W2 electrical: R = V/I, Joule power", "5.001 mΩ, 50.01 W", "5.000 mΩ, I²R = 50 W", "<0.1 %"],
        ["W3 elastic curvature, 40 mm strip, ΔT = 100 K", "−0.38425 m⁻¹", "Timoshenko multilayer beam", "<0.1 %"],
        ["W4 mesh convergence of life (~490 → 1931 nodes)", "3.68×10⁵ cycles", "3.5×10⁵ cycles", "≈5 %"],
        ["W5 life ratio 65 W / 50 W", "0.174", "LESIT (Held 1997) 0.176", "1 %"],
        ["W5 solver-setting check (looser creep tolerance)", "0.998× base", "baseline settings", "0.2 %"]]
t = Table([[P(c, "cellb" if i == 0 else "cell") for c in r] for i, r in enumerate(rows)],
          colWidths=[W * 0.40, W * 0.17, W * 0.31, W * 0.12])
t.setStyle(TableStyle([
    ("LINEABOVE", (0, 0), (-1, 0), 0.8, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.5, INK),
    ("LINEBELOW", (0, -1), (-1, -1), 0.8, INK), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f7fa")])]))
story += [t, Spacer(1, 3),
          P("Each stage was checked before it was used: closed-form references for the thermal, electrical and "
            "elastic-mechanical steps, then a mesh-convergence and a trend check against the empirical LESIT power-cycling "
            "law. Two physics decisions came from the checks: rate-independent plasticity alone gave elastic shakedown "
            "(infinite life), so creep was added; and a stress-free state at 25 °C "
            "was replaced by a 217 °C reflow cool-down so residual stress is included. Peak von Mises at the ceramic and die corners (624 and 345 MPa) "
            "is a bi-material singularity and was not used for any conclusion."),
          P("3  Results", "h"),
          P("<b>Baseline</b> (Al<sub>2</sub>O<sub>3</sub> DBC, 100 µm die attach, 0.3 mm Cu, 50 W): ΔTj = %.1f K, "
            "T<sub>j,max</sub> = %.1f °C, residual warpage %.0f µm (edges down), ΔW = %.2f kJ/m³ per cycle, "
            "N<sub>f</sub> ≈ %.2f×10⁵ cycles (last-cycle change %.1f %%). Absolute life is an order-of-magnitude estimate; "
            "the sweep is read as ratios to this baseline. Because the ceramic and copper also change ΔTj at fixed "
            "power, each case is shown two ways: <i>net</i> at 50 W, and at the baseline ΔTj after dividing out the "
            "LESIT thermal factor (the mechanical effect of the design change)."
            % (f("base", "dTj_K"), f("base", "Tj_max_C"), f("base", "residual_warpage_um"),
               f("base", "dW_J_per_m3") / 1e3, base_N / 1e5, f("base", "stabilisation_pct"))),
          P("<b>Die attach (Fig. 2a).</b> At the same ΔTj, life rises with thickness (50 → 200 µm: 0.72 → 1.24×), "
            "as published SAC studies report. At fixed power each extra 50 µm of solder raises ΔTj by about 1.6 K, which "
            "outweighs the gain above 100 µm (200 µm: 0.75× net). "
            "<b>DBC copper (Fig. 2b).</b> The weakest lever thermally, but the strongest geometric one mechanically: "
            "0.8 mm copper lowers ΔTj by 4.5 K and still gives 0.63× net (0.30× at the same ΔTj). "
            "<b>Ceramic (Fig. 3d).</b> The 10× gain from AlN at fixed power is thermal: k = 170 vs 24 W/m·K. "
            "At matched ΔTj ≈ 40 K, AlN (0.53×) and Si<sub>3</sub>N<sub>4</sub> (0.46×) do worse than Al<sub>2</sub>O<sub>3</sub>; "
            "a lower-CTE ceramic on a thick Cu baseplate bends the stack more (−106 and −115 µm vs −93 µm). "
            "<b>ΔTj (Fig. 3c)</b> is therefore the controlling variable, and every design lever should be judged first by what it does to ΔTj."),
          ]

story += [
    KeepTogether([img("fig2_geometry.png", W), P(
        "<b>Figure 2.</b> Geometry levers. (a) A thicker die attach lowers the shear strain (orange rises) but adds "
        "thermal resistance, so at fixed power the net life peaks at 75–100 µm. (b) Thicker DBC copper makes the "
        "substrate expand more like copper, raising the mismatch with SiC; better spreading only partly offsets it.", "cap")]),
    Table([[img("fig3_dTj_life.png", W * 0.48), img("fig4_ceramic.png", W * 0.48)]],
          colWidths=[W * 0.5, W * 0.5], style=[("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                                               ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                               ("RIGHTPADDING", (0, 0), (-1, -1), 0)]),
    P("<b>Figure 3.</b> (c) Power sweep 30–80 W: the model follows LESIT around the baseline (65 W: 0.174 vs 0.176) "
      "and is steeper (≈ ΔTj<sup>−7</sup>) because creep is thermally activated and the mean temperature rises with ΔTj. "
      "(d) At fixed 50 W, AlN cuts ΔTj from 40 to 22 K and gives 10× life. At matched ΔTj, both low-CTE ceramics "
      "<i>shorten</i> life, in the same order as the residual warpage.", "cap"),
    P("4  Limitations", "h"),
    P("(1) <b>2D plane-strain slice:</b> heat spreads in one direction only, so ΔTj is overestimated relative to 3D, and plane "
      "strain stiffens the out-of-plane direction; the die-corner strain field of a real 3D die is not captured. "
      "(2) <b>Placeholder Cu and SAC305 plastic curves</b> (literature-typical values); the copper-thickness and ceramic "
      "results depend on them. The creep constants are published (Schubert 2003). "
      "(3) <b>Only die-attach life is assessed:</b> substrate-solder fatigue, wire-bond lift-off and ceramic cracking, "
      "which often limit modules with thick Cu or low-CTE ceramics, are not. "
      "(4) Most cases change by 1–7 % in the last cycle; pw_40W (11 %) and Si<sub>3</sub>N<sub>4</sub> at 50 W (18.6 %) "
      "are not stabilised. (5) Syed's model gives the life to crack initiation for averaged creep energy; "
      "use the absolute life only to order of magnitude. Next steps: 3D quarter model, measured "
      "constitutive data, substrate-solder life, and a test-matched power-cycling comparison."),
    P("5  Design rule", "h"),
    Table([[P("<b>Cut ΔTj first, then tune the stack.</b> Near the baseline, die-attach life scales as about "
              "ΔTj<sup>−7</sup>: a 10 % lower ΔTj roughly doubles life, more than any geometry change in this study. "
              "The largest single gain at fixed power is a high-conductivity ceramic (AlN: ΔTj 40 → 22 K, about 10× life). "
              "Its benefit is thermal only, so keep the ΔTj reduction rather than spending it on more power. "
              "Then keep the <b>die attach at 75–100 µm</b> and the <b>DBC copper at 0.2–0.3 mm</b>.", "rule")]],
          colWidths=[W], style=[("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eaf3fd")),
                                ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT),
                                ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                                ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]),
    Spacer(1, 5),
    P("<b>References.</b> Held M. et al., “Fast power cycling test for IGBT modules in traction application,” Proc. PEDS, 1997 (LESIT). "
      "Schubert A. et al., “Fatigue life models for SnAgCu and SnPb solder joints evaluated by experiments and simulation,” "
      "Proc. ECTC, 2003. Syed A., “Accumulated creep strain and energy density based thermal fatigue life prediction models for "
      "SnAgCu solder joints,” Proc. ECTC, 2004. Timoshenko S., “Analysis of bi-metal thermostats,” J. Opt. Soc. Am. 11, 1925.", "ref"),
]


def deco(c, d):
    c.saveState()
    c.setFont("Body", 6.8); c.setFillColor(INK2)
    c.drawString(15 * mm, 9 * mm, "SiC power module reliability · simplified Abaqus study")
    c.drawRightString(A4[0] - 15 * mm, 9 * mm, "%d / 2" % d.page)
    c.restoreState()


os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=13 * mm,
                        bottomMargin=14 * mm, title="SiC power module power-cycling reliability", author=AUTHOR)
doc.build(story, onFirstPage=deco, onLaterPages=deco)
print("wrote", os.path.relpath(OUT, ROOT))

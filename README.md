# SiC power module: power-cycling reliability with Abaqus

A simplified finite-element study of a single-die SiC power module under pulsed current.
The model predicts the junction temperature, the warpage and the fatigue life of the die-attach
solder. A scripted 15-case parameter sweep then ranks the design levers and gives one design rule.

**Tools:** Abaqus/CAE scripting (Python), coupled thermal-electrical and thermal-stress analysis,
creep with a Garofalo law, energy-based fatigue life, and Python post-processing.

📄 **[2-page technical report (PDF)](report/sic_module_reliability_report.pdf)**

![Die-attach life vs die-attach and DBC copper thickness](figures/fig2_geometry.png)

## Design rule

> **Cut ΔTj first, then tune the stack.** Near the baseline, die-attach life scales as about
> ΔTj<sup>−7</sup>, so a 10 % lower junction temperature swing roughly doubles life. No geometry
> change in this study does as much. The largest single gain at fixed power is a high-conductivity
> ceramic: AlN cuts ΔTj from 40 to 22 K and gives about 10× life. Its benefit is thermal only,
> so keep the ΔTj reduction rather than spending it on more power. Then keep the **die attach at
> 75–100 µm** and the **DBC copper at 0.2–0.3 mm**.

## Key results

| Lever (one change from the baseline) | Net life at fixed 50 W | Life at the same ΔTj |
|---|---|---|
| Power 40 W / 65 W (ΔTj 32 / 52 K) | 5.4× / 0.17× | n/a |
| Die attach 50 / 75 / 150 / 200 µm (baseline 100 µm) | 0.94 / 1.01 / 0.88 / 0.75× | 0.72 / 0.89 / 1.14 / 1.24× |
| DBC Cu 0.2 / 0.4 / 0.6 / 0.8 mm (baseline 0.3 mm) | 0.94 / 0.94 / 0.77 / 0.63× | 1.23 / 0.76 / 0.45 / 0.30× |
| AlN / Si₃N₄ instead of Al₂O₃ | 10.3× / 1.8×¹ | 0.53× / 0.46×² |

Baseline: Al₂O₃ DBC, 100 µm SAC305 die attach, 0.3 mm DBC copper, 50 W pulses (2 s on, 4 s off).
It gives ΔTj = 40.1 K, T<sub>j,max</sub> = 65.1 °C, a residual warpage of −93 µm and N<sub>f</sub> ≈ 3.7×10⁵ cycles.
Absolute life is an order-of-magnitude estimate, so the study compares designs as ratios to the baseline.
"Same ΔTj" divides out the LESIT thermal factor to isolate the mechanical effect.
¹ Si₃N₄ at 50 W is not stabilised (18.6 % change in the last cycle).
² These are direct runs at a raised power so that ΔTj ≈ 40 K, with no correction applied.

| | |
|---|---|
| ![Life vs ΔTj](figures/fig3_dTj_life.png) | ![Ceramic comparison](figures/fig4_ceramic.png) |

## Model

![Modelled stack](figures/fig1_stack.png)

- **Geometry:** 2D plane-strain cross-section with half symmetry. The stack is a SiC die, a SAC305 die attach,
  a DBC (Cu / ceramic / Cu), a SAC305 substrate solder and a 3 mm Cu baseplate on an ideal 25 °C cold plate.
  All inputs are in [`model/params.json`](model/params.json).
- **Thermal-electrical step** (DC2D4E, transient): the die conductivity is set so that its resistance equals
  an on-state resistance of 5 mΩ. A 100 A pulse then gives I²R = 50 W.
- **Thermal-stress step** (CPE4I) is sequentially coupled and reads the temperatures step by step.
  The stack is stress-free at 217 °C (solder solidification). It cools to 25 °C, dwells, then runs the power cycles.
- **Materials:** SAC305 is elastic-plastic with Garofalo creep (Schubert et al. 2003). Cu is elastic-plastic.
  SiC and the ceramics are elastic.
- **Life:** the creep energy density per cycle is averaged over a 0.5 mm band of the die attach at the die edge
  and taken from the last cycle. It is converted with the Syed (2004) SnAgCu model, N<sub>f</sub> = 1 / (0.0019 ΔW[MPa]).

## Verification

Each stage was checked against a reference before the next stage was built on it.

| Check | Model | Reference | Error |
|---|---|---|---|
| W1 steady peak T, uniform-width stack | 82.57 °C | 1D thermal-resistance hand calc, 82.57 °C | < 0.1 % |
| W2 electrical: R = V/I and Joule power | 5.001 mΩ, 50.01 W | 5.000 mΩ, I²R = 50 W | < 0.1 % |
| W3 elastic curvature, 40 mm strip, ΔT = 100 K | −0.38425 m⁻¹ | Timoshenko multilayer beam | < 0.1 % |
| W4 mesh convergence of life (~490 → 1931 nodes) | 3.68×10⁵ | 3.5×10⁵ | ≈ 5 % |
| W5 life ratio, 65 W vs 50 W | 0.174 | LESIT (Held 1997), 0.176 | 1 % |
| W5 solver-setting check (looser creep tolerance) | 0.998× | baseline settings | 0.2 % |

The checks also shaped the physics. Rate-independent plasticity alone shakes down to elastic cycling,
which predicts infinite life, so creep was added. A stress-free start at 25 °C was replaced by a reflow
cool-down from 217 °C, so the model includes the residual stress. The peak von Mises stress at the
bi-material corners is singular and is not used for any conclusion.

## Limitations

1. **2D plane-strain slice.** Heat spreads in one direction only, so ΔTj is higher than in 3D, and the 3D die-corner strain field is not captured.
2. **Placeholder Cu and SAC305 plastic curves** use literature-typical values. The copper-thickness and ceramic trends depend on them.
3. **Only die-attach life is assessed.** Substrate-solder fatigue, wire-bond lift-off and ceramic cracking are not.
4. Most cases change by 1–7 % in the last cycle. Two are not stabilised: the 40 W case (11 %) and Si₃N₄ at 50 W (18.6 %).

Next steps: a 3D quarter model, measured constitutive data, substrate-solder life, and a comparison with a power-cycling test.

## Repository layout

```
model/            Abaqus + Python scripts and the single input file (params.json)
  params.json       geometry, materials, loads, solver settings
  hand_calc.py      W1  1D thermal-resistance hand calculation
  w1_steady_thermal.py   W1  steady heat transfer (validation vs hand calc)
  w2_pulsed_joule.py     W2  coupled thermal-electrical, pulsed current
  w3_beam_check.py       W3  analytical multilayer-beam curvature
  w3_thermal_stress.py   W3  reflow + power-cycling thermal stress with SAC305 creep
  w4_life.py             W4  Syed energy / strain life, mesh convergence
  w5_sweep.py            W5  parameter-sweep driver (one folder per case)
results/
  w5_summary_all.csv     merged sweep table (all cases, mesh_refine 2.0)
  w5_raw_plots/          the sweep driver's own quick-look plots
figures/          final figures (PNG 300 dpi + vector PDF)
report/           2-page technical report (PDF)
tools/            make_figures.py, build_report.py (no Abaqus needed)
docs/
  dev_log.md        week-by-week log: every run, failure and fix
  slides/           weekly progress slides
```

## Reproduce

FE runs (Abaqus/CAE, run inside `model/`):

```bash
cd model
python hand_calc.py --uniform                 # W1 reference: 82.6 °C
abaqus cae noGUI=w1_steady_thermal.py         # W1
abaqus cae noGUI=w2_pulsed_joule.py           # W2 (rerun before W3: W3 reads W2_pulsed.odb)
abaqus cae noGUI=w3_thermal_stress.py         # W3
python w4_life.py                             # W4
python w5_sweep.py --list                     # W5: list the cases
python w5_sweep.py                            # W5: run all cases (writes model/sweep/)
```

The validation modes (`uniform_width`, and `w3.mode = "uniform_dT"`) are switched in `params.json`.
[`docs/dev_log.md`](docs/dev_log.md) has the details. The sweep needs about 1900 nodes at `mesh_refine` 2.0.
On the Learning Edition (1000-node limit), use 1.0 or 1.4.
`results/w5_summary_all.csv` merges several sweep reruns. Its `source` column records which run produced each row.

Figures and report (no Abaqus needed):

```bash
python -m pip install -r requirements.txt
python tools/make_figures.py
python tools/build_report.py
```

## References

- Held M. et al., "Fast power cycling test for IGBT modules in traction application", PEDS 1997 (LESIT).
- Schubert A. et al., "Fatigue life models for SnAgCu and SnPb solder joints evaluated by experiments and simulation", ECTC 2003.
- Syed A., "Accumulated creep strain and energy density based thermal fatigue life prediction models for SnAgCu solder joints", ECTC 2004.
- Timoshenko S., "Analysis of bi-metal thermostats", J. Opt. Soc. Am. 11, 1925.

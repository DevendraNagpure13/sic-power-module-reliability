# SiC power module: power-cycling reliability (simplified Abaqus study)

Single-die SiC module, 2D cross-section, half symmetry. Goal: predict junction
temperature, warpage and die-attach solder fatigue life under power cycling,
and recommend one design change.

| Week | Deliverable | Validation check |
|---|---|---|
| W1 | Steady thermal model (`w1_steady_thermal.py`) | Peak T within ~5% of 1D hand calc |
| W2 | Thermal-electrical Joule heating, pulsed current | Energy balance: Joule heat = I²R |
| W3 | Thermal stress, then temperature-dependent plasticity | Elastic warpage vs Timoshenko bimetal |
| W4 | 3–5 power cycles, ΔPEEQ, Coffin-Manson life | Mesh convergence of volume-averaged ΔPEEQ |
| W5 | Python parameter sweep (12–18 runs) | Trends vs published SiC studies |
| W6 | Repo, figures, 2-page report, one design rule | |

## W1: how to run

1. Hand calculation (any Python 3):
   ```
   python hand_calc.py --uniform     # pure 1D case -> 82.6 C at 50 W
   python hand_calc.py               # real stepped geometry, rough spreading estimate ~68 C
   ```
2. Validation run: set `"uniform_width": true` in `params.json`, then
   ```
   abaqus cae noGUI=w1_steady_thermal.py
   ```
   `w1_results.json` should give T_peak close to 82.6 C. If it is off by more
   than ~5%, check units, the section thickness (= depth) and the heat-flux region.
3. Real geometry: set `"uniform_width": false` and run again. Expect a peak
   below the 1D value (heat spreads in the DBC and baseplate), roughly near
   the 45° estimate. Look at the HFL vectors to see where heat spreads.

Mesh is about 490 nodes, so it fits the Abaqus Learning Edition node limit.

## Assumptions (W1)
- Units SI (m, W, K); temperatures in °C.
- Perfect contact between layers (shared nodes); no TIM; ideal cold plate at 25 °C.
- Constant conductivities; temperature dependence comes later.
- 2D means the module is treated as infinitely long in depth, so heat spreads
  in x only. That over-predicts temperature a little versus 3D, and the report should say so.

## W1 result
Uniform-width validation: Abaqus 82.57 °C vs hand calc 82.57 °C (R_th = 1.1513 K/W). Passed.

## W2: pulsed-current Joule heating (`w2_pulsed_joule.py`)
```
abaqus cae noGUI=w2_pulsed_joule.py
```
- Coupled thermal-electrical transient (DC2D4E), 5 cycles of 100 A, 2 s on / 4 s off.
- The die's conductivity is set so that its resistance equals `R_die_ohm` (5 mΩ, an
  on-state resistance), so heat = I²R = 50 W while on, the same power as W1.
- Current enters at the die top and leaves at the outer edge of the top copper trace (V = 0).
- Outputs: `w2_Tj_history.csv` (plot Tj vs time) and `w2_results.json`.

Checks:
1. `R_from_V_over_I_ohm` should be ~5 mΩ (a bit higher: die attach + copper add resistance).
2. With uniform_width = true, Tj at the end of each 2 s pulse should approach the
   W1 value of 82.6 °C (the stack's thermal time constant is well under 2 s).

## W2 result
R from V/I = 5.001 mΩ (set 5 mΩ), P = 50.01 W. Passed. Tj swing in cycle 5: 25.0 → 65.1 °C.

## W3: thermal stress and warpage (`w3_thermal_stress.py`)
Sequentially coupled: the same mesh as W2 with CPE4I plane-strain elements, reading nodal
temperatures from `W2_pulsed.odb`. x = 0 symmetry; bottom centre node held in y, so the
stack is free to warp. Stress free at 25 °C (reflow residual stress is a later step).

**Step 1: validation (elastic, uniform heating).** In `params.json` → `"w3"`:
`"mode": "uniform_dT"`, `"plasticity": false`, then
```
python w3_beam_check.py            # analytical: k = -0.384 1/m for dT = 100 K
abaqus cae noGUI=w3_thermal_stress.py
```
`curvature_FE_1_per_m` in `w3_results.json` should be within ~5% of the analytical value.
(This mode makes every layer 40 mm wide, a thin strip, so beam theory is valid.)

**Step 2: real run.** You need a `W2_pulsed.odb` made with `"uniform_width": false`; if your W2
run used `true`, rerun W2 first. Then set `"mode": "from_w2"`, `"plasticity": true` and run
the script again. Outputs: warpage at the hottest point and after cool-down, max von Mises
per layer, and die-attach PEEQ added per cycle (averaged over the 0.5 mm next to the die edge).

The Cu and SAC305 plastic curves in `params.json` are **placeholders**. Replace them with your
own true stress vs plastic strain data: rows of [stress Pa, plastic strain, temperature °C].

## W3 validation result
Uniform ΔT = 100 K, elastic, 40 mm strip: FE curvature −0.38425 1/m vs beam theory −0.38425 1/m
(agreement < 0.1%). Edge deflection 76.4 µm, consistent with κx²/2 at x = 20 mm (76.9 µm). Passed.
Elastic die-attach von Mises reaches 158 MPa, far above the SAC305 yield (~35 MPa), so plasticity is needed for the real run.

## W3 Run 2 (elastic-plastic, stress free at 25 °C): elastic shakedown
Tj 25 → 65 °C. Die-attach band ΔPEEQ = 4.8e-4 in cycle 1, then 0. With rate-independent isotropic
hardening the solder yields once, hardens, and then cycles elastically, so the predicted life would be infinite.
That is not physical: at 25–65 °C SAC305 is above 0.6 of its melting temperature (homologous), and **creep**
dominates. Every cycle relaxes and reloads the solder, so inelastic strain keeps accumulating.

## W3 Run 3: reflow residual stress + SAC305 creep (current default)
- Stress free at 217 °C (solder solidification); cool to 25 °C over 600 s; dwell 600 s; then the W2 cycles.
- SAC305: elastic + plastic (placeholder) + Garofalo hyperbolic-sine creep (Schubert et al. constants).
- Visco steps (creep is only active in Visco). Absolute zero set to −273.15 °C.
- Outputs per cycle in the die-attach band: ΔPEEQ, ΔCEEQ, their sum (Δε_in), and the inelastic
  energy density ΔW = ΔPENER + ΔCENER. W4 uses the stabilised (last) cycle for life.

### Step matching (sequentially coupled)
W2 now runs the same step sequence as W3: Cool (cold plate ramps 217 → 25 °C over 600 s) → Dwell (600 s) → Pulses.
W3 step n reads W2 step n. **Rerun W2 first**, then W3. W3 stops with a clear message if the step lists differ.

## W3 Run 3 result (reflow + creep)
- Die-attach band creep strain per cycle: 1.56e-4 → 8.3e-5 → 6.8e-5 → 6.3e-5 → 6.0e-5 (stabilising, 4.4% change in the last cycle).
- ΔW (creep energy) in cycle 5: 1.46 kJ/m³. Plastic strain only in cycle 1, then creep carries the cycling (as expected for SAC305).
- Residual warpage after reflow: −93 µm (edges down). Plausibility: elastic strip curvature × (192/100) gives about −83 µm. Same order.
- Peak von Mises 624 MPa (ceramic) and 345 MPa (die) sit at free-edge / bi-material corners. These are **singular**:
  they grow with mesh refinement and are not real strengths. Ceramic and SiC are brittle, so judge them by the
  maximum principal stress away from the corner, not by peak von Mises.

## W4: fatigue life (`w4_life.py`, plain Python)
```
python w4_life.py                     # life from the last (stabilised) cycle in w3_results.json
```
Syed (2004) SnAgCu models: N_f = 1/(0.0019·ΔW[MPa]) and N_f = 1/(0.0468·Δε_cr).
Base mesh result: about 3.5e5 cycles from both models (ΔTj = 40 K, 2 s / 4 s).

Mesh convergence: set `"mesh_refine": 2.0` (about 4× nodes), rerun W2 then W3, then
```
python w4_life.py w3_results_mesh1.json w3_results_mesh2.json
```
ΔW should change by < 10%. On the Abaqus Learning Edition (1000-node limit) use 1.4 instead of 2.0.

## W5: parameter sweep (`w5_sweep.py`, plain Python 3 that calls Abaqus)
One variable changes per case; everything else stays at the `params.json` baseline. 15 cases:

| Variable | Values (baseline in bold) |
|---|---|
| Die-attach (SAC305) thickness | 50, 75, **100**, 150, 200 µm |
| Ceramic | **Al2O3**, AlN, Si3N4 (Si3N4 data added by the script: k 90, E 310 GPa, α 2.8 ppm/K) |
| DBC copper, top and bottom together | 0.2, **0.3**, 0.4, 0.6, 0.8 mm |
| Pulse power (sets ΔTj) | 30, 40, **50**, 65, 80 W (current = √(P/R_die)) |

Each case gets its own folder `sweep/<case>/` with its own `params.json`, copies of the W2/W3 scripts,
logs and odb files, so cases never overwrite each other. The driver runs W2, then W3, then computes
the W4 life (same Syed models as `w4_life.py`, last cycle).

```
python w5_sweep.py --list          # see the cases
python w5_sweep.py --dry-run       # write the case folders only, check one params.json
python w5_sweep.py --only base     # run the baseline first and compare with W4 (~3.5e5 cycles at mesh 1.0)
python w5_sweep.py                 # run the rest (finished cases are skipped)
python w5_sweep.py --collect       # rebuild the table and plots without running Abaqus
python w5_sweep.py --why           # print the Abaqus error lines of the cases that failed
```
`life_vs_base_same_dTj` divides out the LESIT thermal factor (Held 1997: ΔTj^-5.039 · exp(Ea/kTm)), so it shows the
mechanical effect of a design change at the baseline ΔTj. Use it for the geometry and ceramic cases, not the power cases.
Outputs in `sweep/`: `w5_summary.csv` (ΔTj, Tj max, warpage, die-attach ΔW and Δε_cr, life from both
models, life relative to baseline), `w5_life.png`, `w5_warpage.png`, `w5_dTj.png`.

- Mesh: default is `mesh_refine` from `params.json`. Use 1.0 (≈490 nodes) or 1.4 on the Learning Edition.
  Trends only need the same mesh for every case; W4 showed 1.0 vs 2.0 differs by a few percent.
- If a case fails, the others still run. The end of the output names the failed cases and the rerun command.
- `--clean` deletes each case's odb after it succeeds, if disk space is short.
- Plots need matplotlib (`python -m pip install matplotlib`). The CSV does not.

### W5 validation: expected trends from published SiC / SAC die-attach studies
1. Thicker die attach → lower shear strain → **longer** life (roughly life ∝ thickness^0.5–1).
2. AlN / Si3N4 instead of Al2O3 → DBC CTE closer to SiC (and lower Tj for AlN) → **longer** die-attach life;
   residual warpage changes because the ceramic CTE mismatch with copper changes.
3. Thicker DBC copper → the substrate expands more like copper → **shorter** die-attach life, partly offset by better
   heat spreading (lower Tj). Expect a weaker effect than 1, 2 or 4.
4. Higher ΔTj → life drops steeply (Coffin-Manson; LESIT-type ΔTj exponents of about −4 to −5).
   On a log-log plot of life vs ΔTj, the slope from `w5_summary.csv` should be steep and negative.
Coupled effects to state in the report: at fixed power the ceramic and copper cases also change ΔTj, so part of
their life change is thermal, not mechanical. The Cu/SAC305 curves are still literature placeholders.

## W5 run 1 result (mesh_refine 2.0, 1931 nodes)
9 of 15 cases finished; base 3.68e5 cycles. W3 failed for da_50um, da_75um, cer_AlN, cer_Si3N4, cu_400um, cu_600um
(W2 finished for all). All 6 stopped a few increments into the **Dwell** step (step 2, step time 0.03–0.07 s) with
"too many attempts": Newton iterations did not converge even at 1e-7 s increments. The Garofalo creep law is extremely
stiff at the die-attach corner, and the default parabolic extrapolation of the previous increment overshoots when creep
relaxes the reflow stress quickly. Fix in `w3_thermal_stress.py` (`"robust_controls": true`, the default): no
extrapolation, 1e-3 s first increment, 1e-12 s minimum, more iterations before a cutback, 20 cutbacks, line search,
unsymmetric solver. These change how Abaqus gets to the answer, not the model, so base must reproduce 3.68e5 cycles.
Rerun: `python w5_sweep.py --force --only base,da_50um,da_75um,cer_AlN,cer_Si3N4,cu_400um,cu_600um`.

| Case | ΔTj [K] | Life vs base | LESIT thermal factor | Life at same ΔTj (mechanical) |
|---|---|---|---|---|
| da 150 µm | 41.7 | 0.88 | 0.78 | 1.14 |
| da 200 µm | 43.3 | 0.75 | 0.61 | 1.24 |
| Cu 0.2 mm | 41.8 | 0.94 | 0.76 | 1.23 |
| Cu 0.8 mm | 35.6 | 0.63 | 2.13 | 0.30 |

- Power sweep vs LESIT: 65 W gives 0.174 (LESIT 0.176), 40 W gives 5.4 (LESIT 4.1). Local slope ≈ −7 in ΔTj, steeper than
  −5 because Tm rises too and creep is thermally activated. At 30 W and 80 W the FE and LESIT ratios diverge (creep nearly
  stops at low T, and LESIT is an empirical fit to IGBT module tests, not a solder model). pw_40W was not stabilised (11 % change in the last cycle).
- Thicker die attach: shorter life at fixed power only because the extra solder raises ΔTj; at the same ΔTj it is longer,
  as the literature says.
- Thicker Cu: much shorter die-attach life at the same ΔTj (substrate expands more like copper, so more mismatch with SiC),
  partly hidden at fixed power by lower ΔTj. Direction matches literature; the size depends on the placeholder Cu curve.

## W5 rerun 2 (robust W3 controls)
Base reproduced 3.68e5 cycles. da_50um, da_75um, cer_Si3N4, cu_400um, cu_600um now pass. cer_AlN still stopped with
"time increment required is less than the minimum": at cetol 1e-4 the creep-strain tolerance keeps shrinking the increment
at the stiff die-attach corner. `w5_sweep.py` now gives cer_AlN `cetol = 1e-3` (CASE_OVERRIDES) and adds `chk_cetol`, the
baseline at the same tolerance, to measure what the looser tolerance alone does to life. Rerun:
`python w5_sweep.py --only cer_AlN,chk_cetol`. If chk_cetol is within ~5 % of base, the AlN result is comparable.
Note: cer_Si3N4 changed 18.6 % in its last cycle, so it is not stabilised yet (needs more cycles).

## W5 rerun 3
cer_AlN ran at cetol 1e-3: 3.77e6 cycles (10.3x base, mostly because its ΔTj is 22 K vs 40 K), stabilisation 6.3 %.
chk_cetol (base at cetol 1e-3) stopped with "time increment less than the minimum", although base runs at 1e-4 and AlN
fails at 1e-4. So convergence depends on the increment path, not the tolerance alone. Now cer_AlN and chk_cetol share
one solver setting: cetol 1e-3 plus `"max_inc_pre_s": 5` (5 s increment cap in the reflow Cool and Dwell steps; the old
caps were 30 s and 60 s). Rerun both: `python w5_sweep.py --force --only cer_AlN,chk_cetol`.
The LESIT same-ΔTj column is not reliable for the ceramics (ΔTj 22–25 K vs 40 K is far outside where the FE and LESIT agree).

## W5 final (all 15 cases + check)
chk_cetol (base with cetol 1e-3 + 5 s cap) = 3.67e5, 0.998x base: these solver settings do not change the answer.
cer_AlN is taken from rerun 3 (cetol 1e-3, no cap, converged, 3.77e6); with the cap it did not converge, which is a
convergence-path problem, not a different answer. Consolidated table and plots: `w5_results/` (w5_summary_all.csv,
w5_life.png, w5_warpage.png, w5_dTj.png). Life at the same ΔTj (LESIT-corrected):
die attach 50/75/100/150/200 µm → 0.72/0.89/1/1.14/1.24; DBC Cu 0.2/0.3/0.4/0.6/0.8 mm → 1.23/1/0.76/0.45/0.30.
Ceramics: raw 10.3x (AlN) and 1.8x (Si3N4) come mostly from lower ΔTj (22 and 25 K vs 40 K); the LESIT correction is not
reliable that far out, and Si3N4 is not stabilised (18.6 %). A clean ceramic comparison needs runs at matched ΔTj.

## W5 ceramics at matched ΔTj
`cerT_AlN` (90.5 W) and `cerT_Si3N4` (79.4 W): power raised so ΔTj ≈ 40 K like the baseline, 7 cycles instead of 5.
AlN uses cetol 1e-3 (the setting it converged with). In a fresh folder with params.json, w2/w3 scripts and w5_sweep.py:
`python w5_sweep.py --only base,cerT_AlN,cerT_Si3N4`. Compare `life_vs_base` directly; no LESIT correction needed.
Rerun 5: cerT_AlN finished at ΔTj 40.07 K: 1.94e5 cycles = **0.53x base** (stabilisation 5.5 %). At matched ΔTj, AlN shortens
die-attach life in this model, the opposite of the usual "lower CTE substrate helps the die attach" expectation; residual
warpage is larger (−105.6 vs −92.8 µm), so stack bending from the AlN/Cu-baseplate mismatch is a likely reason. The 2D
plane-strain model and placeholder Cu/SAC curves should be stated as limits. cerT_Si3N4 stopped at cetol 1e-4; rerun with
cetol 1e-3 plus a capped backup: `python w5_sweep.py --only cerT_Si3N4,cerT_Si3N4_cap`.

## W5 summary for the report (all cases, mesh_refine 2.0)
Merged table and plots: `w5_results/` (w5_summary_all.csv, w5_life.png, w5_warpage.png, w5_dTj.png).
cerT_Si3N4 is the run with cetol 1e-3 + 5 s cap (the uncapped run did not converge); chk_cetol shows these settings give 0.998x base.

1. **ΔTj dominates.** Life falls as about ΔTj^-7 near the baseline (30→80 W: 56x → 0.09x). At 65 W the FE ratio (0.174) matches LESIT (0.176).
2. **Die attach thickness.** At the same ΔTj thicker is better (50→200 µm: 0.72 → 1.24x), as in the literature. At fixed power the extra
   solder raises ΔTj, so net life falls above 100 µm (200 µm: 0.75x). Best net life is at 75–100 µm.
3. **DBC copper thickness.** Thicker copper hurts the die attach: 0.8 mm gives 0.63x at fixed power even though ΔTj drops 4.5 K,
   0.30x at the same ΔTj. 0.2–0.3 mm is best for the die attach.
4. **Ceramic.** At fixed 50 W, AlN gives 10x mainly because ΔTj drops from 40 to 22 K. At matched ΔTj ≈ 40 K, AlN gives 0.53x and
   Si3N4 0.46x, in the same order as residual warpage (−92.8 / −105.6 / −115.0 µm): lower-CTE ceramics on a Cu baseplate bend the stack more.
**Design rule:** reduce ΔTj first (a high-conductivity ceramic such as AlN is the largest single gain at fixed power), keep the die
attach about 75–100 µm and DBC copper 0.2–0.3 mm.
**Limits:** 2D plane strain; Cu and SAC305 curves are placeholders; only die-attach life is assessed (substrate solder not);
several cases change 5–7 % in the last cycle (pw_40W 11 %, cer_Si3N4 at 50 W 18.6 %).

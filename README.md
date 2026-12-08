# ALP-ttbar Toy MC v3.6 — Post-Registration

**Loss-Budget Scan of the Two-Stage Discriminator and Location of the Signal Removed by Stage 1 — Results**

- DOI: [10.5281/zenodo.24964324](https://doi.org/10.5281/zenodo.24964324)
- Pre-registration: [10.5281/zenodo.24958008](https://doi.org/10.5281/zenodo.24958008)
- Predecessor: v3.5 post-registration, [10.5281/zenodo.24917540](https://doi.org/10.5281/zenodo.24917540)
- Date: 2026-12-08
- Author: W. S. Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study (displaced ALP → e⁺e⁻ in tt̄), not a detector simulation.

## Result

**Registered verdict: SUPPORTED.** Gates G0–G2 passed; C1–C4 confirmed. Arm M, x = 0, means over seeds 100–149 (ρ = UL_2s/UL_full):

| ε* (stage-1 loss) | f_fit | sensitivity cost | in-band share of lost signal |
|---|---|---|---|
| 0.98 (2%) | 0.338 | -0.002% | 0.99 |
| 0.97 (3%) | 0.109 | +0.010% | 0.75 |
| 0.95 (5%) | 0.029 | +1.361% | 0.40 |

The v3.5 refutation at ε* = 0.95 replicates on new seeds (S1). S4 refuted: at 5% most lost signal lies outside the material bands. f_fit is a toy cost proxy, not a CPU time.

## Execution

The registered runner (`run_v36_prereg.py`, MD5 `895a95d97171ca22901b1b0e47508a7b`) was started three times after the pre-registration was finalised: attempt 0 was stopped because it had started before publication was confirmed, and attempt 1 was lost in a container restart; in both, the log ends after the module-integrity checks, with no G0 completion message or registered output files recorded. The third execution, started at 05:40:19 UTC on 2026-12-08, completed and produced every result. Logs of all three are included; a check run from a fresh copy is in `repro_check.json`.

## Files

| File | Content |
|---|---|
| `ALP-ttbar_Toy-MC_v3.6_Post-Registration_..._Results_2026-12-08.pdf` | Post-registration document |
| `v36_prereg_results.json`, `v36_prereg_per_seed.csv`, `v36_prereg_prediction_scorecard.csv` | Registered outputs |
| `registered_run.log`, `registered_run_start_utc.txt`, `run_attempt0_*.log`, `run_attempt1_*.log` | Run logs |
| `repro_check.json` | Check run from a fresh copy (not a second registered run) |
| `generate_v36_postreg.py` | PDF generator |
| `run_v36_prereg.py`, `analytic_expectations_v36.json` | Registered runner and pre-run analytic expectation (unchanged) |
| `run_v35_prereg.py`, `v35_prereg_per_seed.csv`, `run_v34_prereg.py`, `run_v33_prereg.py`, `fitterm_v33.py`, `run_v32_prereg.py`, `pileup_v32.py`, `v34_prereg_per_seed.csv`, `v32_prereg_per_seed.csv` | Unchanged earlier modules and reference data |
| `frozen/` | `endcap_sim.py`, `mtag_v24.py`, `mtag_v22.py` (unchanged since v3.0) |

## Reproduce

```
pip install numpy scipy matplotlib reportlab
python run_v36_prereg.py        # registered run (G0 on seeds 50–99, then seeds 100–149)
python generate_v36_postreg.py
```

## MD5

```
e895139bff015a14a7d48d2fdef9d493  v36_prereg_results.json
1091143a097c1998b06cc7f01820cebb  v36_prereg_per_seed.csv
3ec3992b82bc0d95262b92bc2d56eb05  v36_prereg_prediction_scorecard.csv
895a95d97171ca22901b1b0e47508a7b  run_v36_prereg.py
a748663ac862f0180b2de29888a7e784  run_v35_prereg.py
6159dffd3e3e4651a17d98203c2bbb6f  v35_prereg_per_seed.csv
7daa81b2723a1c13df68ee69b428c2d0  frozen/endcap_sim.py
39451a2189d71ec4a9d5990eacb54c6e  frozen/mtag_v24.py
a687701efe4476a999e27b32341c8c39  frozen/mtag_v22.py
```

PDF SHA-256: `ea6f565f5ce1b40ba7977561a21bf6415019ee72544b812872f706f4773ed124`

## License

Text and figures: CC BY 4.0. Code: MIT.

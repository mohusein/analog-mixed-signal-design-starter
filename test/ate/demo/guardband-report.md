# ATE Guardband Calculation Summary

> **Demonstration only.** The input characterization data is synthetic, and the specifications and uncertainty values are provisional project assumptions. This report is not a production test limit release.

- Characterization input: `work/ate/production_measurements_demo.csv`
- Spec / uncertainty input: `{spec_path}`

Candidate test limits move each engineering spec inward by the supplied expanded measurement uncertainty: `LSL + U` and `USL - U`. One-sided limits are moved inward on their specified side. A collapsed interval is flagged infeasible.

| Parameter | Engineering spec | Expanded U | Candidate test interval | Demo pass / total | Cpk to spec | Feasible |
|---|---:|---:|---:|---:|---:|:---:|
| input_offset (mV) | -2 to 2 | 0.1 | -1.9 to 1.9 | 12/12 | 1.92 | yes |
| closed_loop_gain_error (percent) | -1 to 1 | 0.05 | -0.95 to 0.95 | 12/12 | 1.86 | yes |
| unity_gain_bandwidth (MHz) | 10 to — | 0.2 | 10.2 to — | 5/12 | 0.06 | yes |
| positive_slew_rate (V_per_us) | 5 to — | 0.2 | 5.2 to — | 11/12 | 0.58 | yes |
| negative_slew_rate (V_per_us) | 5 to — | 0.2 | 5.2 to — | 11/12 | 0.63 | yes |
| supply_current (uA) | — to 200 | 2 | — to 198 | 12/12 | 13.39 | yes |

Cpk is calculated against the engineering specification, not the candidate test limits. The demo pass count only illustrates the algorithm. It is not an estimate of product yield, false-accept risk, or false-reject risk.

## Release checks required

Before production use, replace the demo inputs with approved electrical limits and measurement-system data; verify tester-to-lab correlation, repeatability/reproducibility, multisite effects, load-board parasitics, temperature behavior, and false-accept/false-reject risk. Review every candidate limit with design, product, quality, and test owners.

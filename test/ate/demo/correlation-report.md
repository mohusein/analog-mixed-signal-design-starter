# Tester-to-Bench Correlation Demo

![Paired bench and ATE measurements](correlation-scatter.svg)

![Bland-Altman agreement plots](correlation-bland-altman.svg)

> **Synthetic demonstration only.** These data are generated from an illustrative model and are not silicon measurements, tester qualification, or a production guardband input.

- Paired input file: `paired_measurements_demo.csv`
- 30 synthetic devices per parameter, measured at two synthetic tester sites with three repeats at each site.
- Differences are calculated as ATE minus bench; repeated readings are averaged by device for agreement and regression metrics.

## Summary

| Parameter | Devices (pairs) | Bias of device means | 95% LoA of device means | Repeatability SD | Pearson r | Site bias span |
|---|---:|---:|---:|---:|---:|---:|
| input_offset (mV) | 30 (180) | 0.05628 | -0.007478 to 0.12 | 0.08927 | 0.9966 | 0.005653 |
| slew_rate (V_per_us) | 30 (180) | -0.01029 | -0.09287 to 0.07229 | 0.09837 | 0.9907 | 0.04914 |
| unity_gain_bandwidth (MHz) | 30 (180) | 0.175 | 0.09429 to 0.2558 | 0.1003 | 0.9931 | 0.04751 |

## How to interpret this report

Correlation describes whether two methods move together; it does not establish agreement. Review bias, limits of agreement, regression slope/intercept, repeatability, and site-to-site shifts together. Repeated readings are averaged by device across sites before calculating bias, limits of agreement, regression, and correlation, so repeated measurements are not treated as independent devices. The 95% limits of agreement are the device-mean difference ± 1.96 sample standard deviations; they describe averages across the demo repeats/sites, not a single production read. The bias interval uses a normal approximation over 30 synthetic device means.

The pooled repeatability standard deviation comes from repeated ATE readings grouped by device and tester site. It does not include all sources of reproducibility such as different operators, days, load boards, temperature chambers, or tester models.

## ATE engineering use

For real correlation, preserve paired identities and test conditions across bench and ATE. Include production-representative sites, testers, load boards, temperatures, and repetitions. Investigate systematic slope/intercept and site shifts before converting characterization results into guardband uncertainty. Keep this correlation analysis separate from product-spec limit approval.

No pass/fail decision is issued by this script. Do not treat these synthetic statistics as measurement uncertainty or production limits.

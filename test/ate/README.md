# ATE planning assets

These files add an ATE viewpoint to the op amp portfolio project. They are planning and tooling examples only; no silicon measurements, tester program, product spec release, or production limits are represented.

- `opamp-ate-strategy.md` describes characterization, production screening, DFT recommendations, measurement-system control, and closure criteria.
- `opamp-ate-test-matrix.csv` maps block parameters to characterization and production methods.
- `calculate_guardbands.py` calculates candidate test limits from approved engineering limits and expanded measurement uncertainty.
- `spec_limits.csv` contains provisional example specs and uncertainty values.
- `production_measurements_demo.csv` contains synthetic example observations for demonstrating the calculator.
- `demo/` contains a generated report and CSV summary for those synthetic inputs.
- `analyze_correlation.py` and `paired_measurements_demo.csv` provide a separate synthetic bench-to-ATE correlation and repeatability study, with plots under `demo/`.

Run the example from the repository root:

```sh
python3 test/ate/calculate_guardbands.py \
  --spec test/ate/spec_limits.csv \
  --data test/ate/production_measurements_demo.csv \
  --out outputs/ate-demo-guardband-summary.csv \
  --report outputs/ate-demo-guardband-report.md
```

Run the correlation analysis from the repository root with `python3 test/ate/analyze_correlation.py --data test/ate/paired_measurements_demo.csv --out outputs/ate-correlation-summary.csv --report outputs/ate-correlation-report.md`. It reports device-level agreement, site bias, and within-site repeatability. Correlation does not by itself establish agreement.

The calculator moves the engineering LSL inward by the supplied expanded uncertainty U (`test LSL = LSL + U`) and the engineering USL inward (`test USL = USL - U`). It flags a collapsed interval. The demo pass count is not product yield, escape rate, or a released test limit.

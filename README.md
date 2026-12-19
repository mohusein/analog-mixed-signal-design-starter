# Analog / Mixed-Signal Design Starter

A learning and portfolio project that moves from an analog block target to behavioral verification and an ATE-oriented test plan.

## Current contents

- `docs/ams-design-brief.md` — intake brief for requirements and process information.
- `design/opamp/` — provisional op amp target, architecture, and first-pass sizing notes.
- `simulations/` — standard-library Python follower models, analysis, plots, and reproducible data.
- `test/ate/` — production-test strategy, spec-to-test matrix, uncertainty-based guardband calculator, and synthetic bench-to-ATE correlation/repeatability analysis.
- `.github/workflows/behavioral-analysis.yml` — regenerates simulation, guardband, and correlation outputs on relevant branch updates.

## Maturity

The circuit results are behavioral illustrations, not transistor-level SPICE, foundry PVT, mismatch, or silicon characterization. The ATE limits and sample measurements are synthetic and provisional. Use a selected PDK, actual product specifications, calibrated tester data, and cross-functional review before treating any value as a design or production limit.

# Analog / Mixed-Signal Design Starter

A starting point for capturing requirements and planning an analog or mixed-signal circuit design.

## Current contents

- `docs/ams-design-brief.md` — intake brief for the circuit, performance targets, process, verification, implementation, and test constraints.\n- `design/opamp/00-target-and-architecture.md` — provisional op amp learning target, first-pass architecture, and hand checks.\n- `design/opamp/01-first-pass-sizing.md` — hand calculations for initial gm/current targets and the next verification steps.\n- `simulations/` — a standard-library Python behavioral follower model, plot, and results with explicit limitations.\n- `simulations/opamp_closed_loop_analysis.py` and `simulations/opamp-loaded-loop-analysis.md` — loaded AC/phase analysis, transient checks, and reproducible sensitivity study.\n- `.github/workflows/behavioral-analysis.yml` — regenerates simulation outputs on branch updates and stores them as a 30-day workflow artifact.

## Getting started

Fill in the design brief, beginning with the target block and its use case. Once requirements are available, the architecture, circuit plan, verification matrix, layout constraints, and silicon test strategy can be developed.

No process-specific schematic or simulation files are included yet because no target circuit, foundry PDK, or performance requirements have been selected.

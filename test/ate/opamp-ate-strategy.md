# Op Amp ATE Strategy and Silicon Test Plan

**Maturity:** portfolio planning document. No silicon, tester, load board, PDK, or production specification has been selected. Values in the companion demo files are synthetic or provisional.

## Test objective

Screen each die for the product requirements that can be measured repeatably at wafer sort or final test, while retaining enough characterization coverage to validate the design and correlate ATE results to bench measurements. Keep direct functional measurements for production where practical; use validated proxies for expensive tests only after correlation.

## Testability recommendations for the design

- Provide a way to select a known common-mode input and a unity-gain loopback path. Keep switch resistance, leakage, and parasitic capacitance low enough that test mode does not invalidate the specs.
- Add a controllable offset or bias trim only if characterization shows the untrimmed distribution needs it. Preserve readback and a repeatable trim algorithm.
- Make supply current measurable separately from unrelated blocks where the power architecture permits it.
- Provide a documented output observation path and a way to apply a representative load. A loop-break or injection path can support characterization of open-loop stability; include it only if its parasitics and area are acceptable.
- Define a safe power-up and test-mode sequence. Ensure no test state can overstress input pins or back-power an unpowered domain.

These are design recommendations, not claims that the current behavioral model contains such hooks.

## Proposed production sequence

1. **Contact and safety checks:** continuity, pin leakage, valid supply ramp, and an early current-abort threshold.
2. **Quiescent operating point:** supply current and required bias/monitor values at the approved nominal condition.
3. **DC accuracy:** input offset in the specified common-mode and closed-loop gain error at selected input levels.
4. **Dynamic performance:** bandwidth proxy and positive/negative slew under the approved output load. Capture waveforms during characterization to validate the production algorithm.
5. **Output capability:** verify high/low output limits with the specified load. Do not infer unloaded swing from a loaded test.
6. **Optional trim:** trim offset or bias only when the product architecture supports it; record pre-trim and post-trim values and rerun affected limits.
7. **Disposition and traceability:** bin pass/fail consistently and store raw measurements with die/site, tester and program revision, calibration state, temperature, supply, and load-board identity.

The sequence is ordered to catch unsafe or gross failures before spending test time on precision AC measurements. Actual parallel-site count and test time must be established on the selected ATE platform.

## Characterization versus production test

Characterization should include full DC sweeps, open-loop gain and phase measurement or validated loop injection, full frequency response, positive and negative slew, settling and overshoot, noise, distortion, supply sensitivity, common-mode rejection, temperature/supply corners, and correlation between bench and ATE.

Production test should select a compact set of direct measurements and proxies that predict customer requirements with acceptable false-accept and false-reject risk. Phase margin is usually a characterization measurement; a production step-response or ringing check is only a proxy and must be correlated across the intended load and conditions.

## Limit setting and measurement-system control

1. Freeze the electrical specification and its measurement conditions first: supply, common-mode, load, frequency, temperature, and settling window.
2. Characterize tester, cabling, switching, sockets/probes, load board, instrument range, timing, and environmental contributions. Use repeatability/reproducibility and tester-to-lab correlation to determine expanded measurement uncertainty.
3. For an approved uncertainty U, calculate candidate limits as `LSL + U` and `USL - U`. For one-sided specs, move the applicable bound inward by U. If the guarded interval collapses, the measurement method or specification is not adequate for production screening.
4. Evaluate guardbands against characterized process distributions and explicit false-accept/false-reject targets. Do not move engineering specs to chase yield. Get design, product, quality, and test approval before releasing limits.
5. Revisit limits after tester changes, load-board changes, calibration changes, program changes, or significant process shifts.

The companion calculator demonstrates this arithmetic and reports Cpk against the engineering spec. Its inputs and outputs are intentionally labeled synthetic/provisional; its demo pass count is not yield or escape evidence.

## Risks and closure criteria

- **Dynamic test parasitics:** probe, socket, relay, and load-board capacitance can change the measured response. De-embed or control the measurement path and correlate it to the bench setup.
- **Measurement repeatability:** small offsets and timing-based slew results can be sensitive to tester noise, range, aperture, and algorithm thresholds. Quantify the uncertainty at the actual test condition.
- **Over-testing:** repeated full sweeps can dominate test time. Keep full characterization off the production path unless it has a clear screen value.
- **Test-mode impact:** muxes and loop-break paths can degrade normal operation. Include their parasitics in design verification and compare test-mode results with functional-mode behavior.

Close the plan when the product limits, ATE platform, load board, test conditions, measurement uncertainty, correlation data, test-time budget, binning policy, and sign-off owners are approved.

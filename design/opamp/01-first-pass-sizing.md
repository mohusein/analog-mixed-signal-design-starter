# Op Amp Starter: First-Pass Sizing Worksheet

This worksheet translates the provisional target into starting current and transconductance estimates. It is a hand calculation only: no transistor-level simulation or PDK model has been used.

## Assumptions carried forward

- Single 1.8 V supply
- Two-stage CMOS architecture with Miller compensation
- Unity-gain target bandwidth: 10 MHz
- Trial compensation capacitor: 1 pF
- Load: 10 kOhm in parallel with 5 pF
- Slew-rate target: 5 V/us
- Supply-current ceiling: 200 uA
- Illustrative input-pair overdrive: 0.15 V
- Illustrative second-stage overdrive: 0.20 V

These overdrive values are design starting points only. They need to be checked against the selected process, operating region, matching needs, and available voltage headroom.

## Input stage estimate

For a Miller-compensated two-stage op amp, use the first-order estimate

`fu ≈ gm1 / (2π Cc)`

Therefore, for `fu = 10 MHz` and `Cc = 1 pF`:

- Required input-stage transconductance: `gm1 ≈ 62.8 uS`
- With a long-channel strong-inversion estimate `gm ≈ 2 Id / Vov` and `Vov = 0.15 V`, current per input transistor is about `4.7 uA`
- Differential-pair tail current is about `9.4 uA`

This estimate omits short-channel effects, weak/moderate-inversion operation, body effect, finite output resistance, and parasitic capacitance.

## Slew-rate screen

A first-order current limit is

`SR ≈ Itail / Cc`

With `Itail ≈ 9.4 uA` and `Cc = 1 pF`, the idealized result is about `9.4 V/us`, above the provisional `5 V/us` goal. This is only a screening estimate; check positive and negative slew separately in transient simulation.

## Output-stage screen

A rough two-pole stability screen is to place the output-stage pole above the unity-gain frequency. For a simplified two-pole response, 60 degrees of phase margin requires the second pole to be at least about `1.73 × 2π fu`. With `CL = 5 pF`, that implies a rough output-stage transconductance floor of:

- `gm2 ≳ 0.54 mS`

At an illustrative `Vov2 = 0.20 V`, the square-law estimate gives about `54 uA` for the output-stage bias current. This is not a stability guarantee: the actual two-stage loop has additional poles and a Miller-created zero. Simulate loop gain and consider a series nulling resistor with the compensation capacitor.

The estimated input-tail plus output-stage currents are roughly `64 uA`, before bias circuitry and any other loads. That leaves nominal budget under the 200 uA ceiling, but corner and startup currents have not been checked.

## What remains before transistor dimensions

Do not assign final transistor `W/L` from these numbers alone. The square-law relation

`Id ≈ (1/2) μCox (W/L) Vov²`

needs process-specific `μCox`, threshold voltage, channel-length effects, and model behavior. Obtain the PDK, then choose channel lengths and use its device models to size the input pair, mirror load, tail source, second stage, and bias network.

## Next verification artifacts

1. A transistor-level schematic and a PDK-backed DC operating-point check
2. AC loop-gain and phase-margin testbench, including the 5 pF load
3. Positive and negative large-step transient tests for slew and settling
4. Process, supply, and temperature corner runs, followed by mismatch Monte Carlo
5. Extracted-parasitic checks after layout

## Tool availability

No `ngspice`, `xschem`, `spectre`, or `virtuoso` executable was available in the current environment during this step. No simulation results are claimed.

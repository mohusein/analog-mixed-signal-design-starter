# Op Amp Starter: Target and First-Pass Architecture

## Purpose

Use this small, generic CMOS op amp as a learning design exercise. These are starting targets for architecture and hand calculations, not foundry-qualified specifications. Replace them when the intended application and process design kit (PDK) are known.

## Provisional design target

| Parameter | Starting target | Status |
| --- | ---: | --- |
| Supply | 1.8 V single supply | Assumption |
| Closed-loop use | Unity-gain follower, stable with capacitive load | Design goal |
| Open-loop DC gain | At least 60 dB | Provisional |
| Gain-bandwidth product | At least 10 MHz | Provisional |
| Phase margin | At least 60 degrees at unity gain | Provisional |
| Slew rate | At least 5 V/us | Provisional |
| Load | 10 kOhm in parallel with 5 pF | Assumption |
| Supply current | At most 200 uA (360 uW at 1.8 V) | Provisional |
| Input common-mode range | 0.3 V to 1.3 V | Provisional |
| Output range | 0.2 V to 1.6 V under the stated load | Provisional; check headroom |
| Temperature and process | PDK-defined corners | Unknown until process is selected |
| Noise, offset, distortion | No limit set yet | Application-dependent |

## First-pass architecture

Use a two-stage CMOS op amp:

1. An NMOS differential input pair with a PMOS current-mirror active load converts differential input voltage to a single-ended first-stage signal.
2. A common-source second stage provides additional voltage gain and drives the load.
3. A Miller compensation capacitor, with a series nulling resistor if analysis calls for it, sets the dominant pole and improves stability.
4. A bias circuit provides the input-pair tail current and second-stage current. Add startup behavior and bias verification once the device topology is selected.

This is a useful teaching architecture, but the input pair, output stage, and compensation must be revisited if the final common-mode range, output swing, load, or process requires it.

## First hand checks

For a first estimate, the unity-gain bandwidth of a Miller-compensated two-stage design is approximately

`fu ≈ gm1 / (2π Cc)`,

where `gm1` is the input-stage transconductance and `Cc` is the compensation capacitor. With `fu = 10 MHz` and a trial `Cc = 1 pF`, this implies `gm1 ≈ 63 uS`.

A first slew-rate estimate is

`SR ≈ Itail / Cc`.

For `SR = 5 V/us` and `Cc = 1 pF`, the tail current needs to be about `5 uA` in the idealized charging direction. Real sizing must account for current steering, large-signal behavior, parasitics, bias margins, and the PDK models.

These estimates are starting points only. They do not establish phase margin, settling, output swing, noise, mismatch, or manufacturability.

## Verification plan

Before transistor sizing, create a behavioral/reference model and a specification-to-test table. Once a PDK is selected, verify at minimum:

- DC operating point, bias startup, input common-mode range, and output swing
- Open-loop gain and phase, unity-gain stability, and closed-loop settling
- Transient slew rate for both polarities and representative output steps
- Power across process, voltage, and temperature corners
- Device mismatch/Monte Carlo for offset and gain spread
- Extracted-parasitic stability and settling after layout

## Decisions needed before a process-specific schematic

- Intended application and signal range
- Foundry/process and available transistor options
- Actual supply and allowed power/area
- Required noise, offset, settling, and distortion
- Load and output swing requirements
- Available design/simulation tools

Until those are known, do not treat the provisional numbers as sign-off criteria or claim PDK-specific simulation results.

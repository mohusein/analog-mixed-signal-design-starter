# Loaded Follower AC and Sensitivity Analysis

![Loaded follower AC response](results/opamp-loaded-ac-response.svg)

## Why this analysis exists

The first behavioral model omitted the load. This follow-on model adds a finite output resistance and an explicit 10 kOhm load in parallel with the selected output capacitance. It estimates the effect on closed-loop gain, bandwidth, and phase margin, then runs large- and small-signal steps and a seeded parameter sensitivity sweep.

## Model

The amplifier is represented by one open-loop dominant pole with finite DC gain. The output stage is a finite resistance driving Rload || Cload. The feedback loop is closed around the loaded output. The transient model adds a 5 V/us internal slew limit and a 200 uA output-current limit.

| Parameter | Value | Meaning |
| --- | ---: | --- |
| Open-loop gain | 1000 V/V (60 dB) | Assumed nominal |
| Gain-bandwidth target | 10 MHz | Sets the dominant open-loop pole to 10 kHz |
| Output resistance | 100 ohm | Illustrative assumption |
| Resistive load | 10 kOhm | Carried from the starter target |
| Capacitive load | 1, 5, and 10 pF | AC sweep cases |
| Slew-rate limit | 5 V/us | Transient model parameter |
| Output-current limit | 200 uA | Transient model parameter |

For loop gain L(s), the follower transfer is H(s) = L(s)/(1 + L(s)). The model calculates phase margin at the frequency where |L| = 1. The closed-loop bandwidth is the frequency where the response falls 3 dB from its low-frequency gain.

## Nominal results

| Cload | Loop crossover | Phase margin | Closed-loop -3 dB bandwidth |
| ---: | ---: | ---: | ---: |
| 1 pF | 9.901 MHz | 89.70 degrees | 9.972 MHz |
| 5 pF | 9.896 MHz | 88.29 degrees | 10.226 MHz |
| 10 pF | 9.882 MHz | 86.54 degrees | 10.558 MHz |

Loaded transient results at 5 pF:

- A 10 mV step has a simulated 10%-to-90% rise time of 34.2 ns.
- A 1.2 V step has a simulated 10%-to-90% rise time of 0.194 us. The ideal 5 V/us full-step slew time is 0.240 us.
- The finite-gain output for a 1.4 V input settles near 1.3986 V in this model.

## Seeded sensitivity study

The script runs 1000 deterministic draws, using independent Gaussian perturbations of 10% for open-loop gain, 15% for gain-bandwidth, 20% for output resistance, and 10% for the 5 pF load. The random seed is fixed so the results reproduce exactly.

| Metric | Median | 5th to 95th percentile |
| --- | ---: | ---: |
| Loop crossover | 9.84 MHz | 7.48 to 12.29 MHz |
| Phase margin | 88.34 degrees | 87.45 to 89.01 degrees |
| Closed-loop bandwidth | 10.15 MHz | 7.67 to 12.79 MHz |
| DC gain error | -0.0088 dB | -0.0105 to -0.0076 dB |

These are sensitivity ranges for assumed model parameters. They are not foundry process-voltage-temperature corners, transistor mismatch, Monte Carlo silicon yield, or production limits.

## Reproduce

Run with Python 3 and no third-party packages:

```sh
python3 simulations/opamp_closed_loop_analysis.py
```

The script writes AC sweeps, transient data, and the SVG plot under `outputs/`.

## Important limitations

This is still a behavioral control-system model. It contains no MOSFETs, transistor bias network, Miller compensation capacitor or nulling zero, noise, offset, distortion, device mismatch, layout parasitics, or foundry models. Its phase-margin values describe this simplified two-pole loop only; they do not validate a transistor-level design. Replace this model with a PDK-backed SPICE testbench before making circuit or product claims.

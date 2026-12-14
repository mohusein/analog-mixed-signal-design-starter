# Behavioral Op Amp Follower Simulation

## Circuit simulated

A unity-gain follower represented by a single-dominant-pole open-loop model with finite DC gain and a slew-rate clamp. This is a behavioral illustration of small- and large-signal response, not a transistor-level CMOS simulation.

## Parameters

- Open-loop DC gain: 1000 V/V (60 dB)
- Gain-bandwidth target: 10 MHz
- Corresponding open-loop pole: 10 kHz
- Slew-rate clamp: 5 V/us
- Output rails: 0.2 V to 1.6 V
- Small-signal case: 10 mV input step, 0.700 V to 0.710 V
- Large-signal case: 1.2 V input step, 0.200 V to 1.400 V

## Results

- Approximate closed-loop follower bandwidth: 10.01 MHz
- Small-signal time constant: 15.90 ns
- Small-signal 10%-to-90% rise time: 35 ns
- Ideal full-scale slew time for 1.2 V at 5 V/us: 0.240 us
- Simulated large-signal 10%-to-90% rise time: 0.19 us
- Finite-gain final error for 1.4 V input: about 1.40 mV

## Limits

The assumed 10 kOhm || 5 pF load is not represented in the model. It has no transistor models, output-stage current limit, noise, mismatch, process corners, parasitic extraction, or realistic compensation network. Therefore, it cannot prove stability, phase margin, load drive, power, or manufacturability. Use a PDK-backed SPICE simulation for those questions.

The Python script uses only the standard library and writes CSV and SVG results under `outputs/`.

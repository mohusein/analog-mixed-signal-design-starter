#!/usr/bin/env python3
"""Standard-library behavioral step simulation for an idealized op-amp follower.

This does not model a transistor-level circuit, the 10 kOhm / 5 pF load,
output current limits, or phase margin. It is an educational closed-loop model.
"""
from math import pi
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
A0 = 1000.0
GBW_HZ = 10e6
FP_HZ = GBW_HZ / A0
WP = 2 * pi * FP_HZ
SR = 5e6  # V/s = 5 V/us
VLOW, VHIGH = 0.2, 1.6
DT = 0.5e-9


def deriv(vout, vin):
    raw = WP * (A0 * (vin - vout) - vout)
    if vout <= VLOW and raw < 0:
        return 0.0
    if vout >= VHIGH and raw > 0:
        return 0.0
    return max(-SR, min(SR, raw))


def rk4_step(v, vin, dt):
    k1 = deriv(v, vin)
    k2 = deriv(v + 0.5 * dt * k1, vin)
    k3 = deriv(v + 0.5 * dt * k2, vin)
    k4 = deriv(v + dt * k3, vin)
    vn = v + dt * (k1 + 2*k2 + 2*k3 + k4) / 6
    return min(VHIGH, max(VLOW, vn))


def run_step(name, start, end, duration, sample_step):
    n = round(duration / DT)
    sample_every = max(1, round(sample_step / DT))
    v = start
    rows = []
    final = A0 / (A0 + 1) * end
    threshold10 = start + 0.1 * (final - start)
    threshold90 = start + 0.9 * (final - start)
    t10 = t90 = None
    for i in range(n + 1):
        t = i * DT
        if i % sample_every == 0 or i == n:
            rows.append((t, v))
        if t >= 0:
            if t10 is None and ((end > start and v >= threshold10) or (end < start and v <= threshold10)):
                t10 = t
            if t90 is None and ((end > start and v >= threshold90) or (end < start and v <= threshold90)):
                t90 = t
        if i < n:
            v = rk4_step(v, end, DT)
    return rows, final, t10, t90

small, small_final, small_t10, small_t90 = run_step("small", 0.700, 0.710, 0.25e-6, 0.5e-9)
large, large_final, large_t10, large_t90 = run_step("large", 0.200, 1.400, 260e-6, 0.1e-6)

with (OUT / "opamp-follower-step-data.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["case", "time_s", "vin_V", "vout_V"])
    for t, v in small:
        w.writerow(["small_signal_10mV", f"{t:.12g}", "0.710", f"{v:.9g}"])
    for t, v in large:
        w.writerow(["large_signal_1p2V", f"{t:.12g}", "1.400", f"{v:.9g}"])

# Build a dependency-free SVG with both step responses.
W, H = 1100, 650
left, right, top, bottom = 92, 1040, 60, 580
panels = [
    (small, 0.0, 0.20e-6, 0.695, 0.715, "Small signal: 10 mV step", "Time (ns)", 1e9),
    (large, 0.0, 250e-6, 0.15, 1.45, "Large signal: 1.2 V step with slew limit", "Time (us)", 1e6),
]
colors = {"vin": "#888888", "vout": "#1769aa"}
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<rect width="100%" height="100%" fill="white"/>',
       '<style>text{font-family:Arial,sans-serif;fill:#222}.title{font-size:19px;font-weight:bold}.axis{font-size:14px}.tick{font-size:12px}</style>',
       '<text x="550" y="30" text-anchor="middle" class="title">Behavioral op amp follower step response</text>']
for panel_i, (rows, xmin, xmax, ymin, ymax, title, xlabel, xscale) in enumerate(panels):
    y0 = top + panel_i * 300
    y1 = y0 + 245
    x0, x1 = left, right
    svg.append(f'<text x="{x0}" y="{y0-12}" class="title">{title}</text>')
    for k in range(6):
        frac = k / 5
        x = x0 + frac * (x1-x0)
        tval = xmin + frac * (xmax-xmin)
        label = f"{tval*xscale:.0f}"
        svg.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="#ddd"/>')
        svg.append(f'<text x="{x:.1f}" y="{y1+18}" text-anchor="middle" class="tick">{label}</text>')
        vval = ymin + frac * (ymax-ymin)
        yy = y1 - frac*(y1-y0)
        svg.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#eee"/>')
        svg.append(f'<text x="{x0-10}" y="{yy+4:.1f}" text-anchor="end" class="tick">{vval:.2f}</text>')
    svg.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#333"/>')
    svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#333"/>')
    pts=[]
    for t,v in rows:
        if t > xmax: continue
        x=x0+(t-xmin)/(xmax-xmin)*(x1-x0)
        y=y1-(v-ymin)/(ymax-ymin)*(y1-y0)
        pts.append(f"{x:.1f},{y:.1f}")
    svg.append(f'<polyline fill="none" stroke="{colors["vout"]}" stroke-width="2" points="{" ".join(pts)}"/>')
    # input step as a dashed line, at initial then final value
    start_v, final_v = ((0.700, 0.710) if panel_i == 0 else (0.200, 1.400))
    ystart=y1-(start_v-ymin)/(ymax-ymin)*(y1-y0)
    yfinal=y1-(final_v-ymin)/(ymax-ymin)*(y1-y0)
    svg.append(f'<path d="M{x0},{ystart:.1f} H{x0+6} V{yfinal:.1f} H{x1}" fill="none" stroke="{colors["vin"]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.append(f'<text x="{(x0+x1)/2}" y="{y1+42}" text-anchor="middle" class="axis">{xlabel}</text>')
svg += ['<line x1="770" y1="620" x2="810" y2="620" stroke="#1769aa" stroke-width="2"/><text x="816" y="625" class="axis">Vout</text>',
        '<line x1="900" y1="620" x2="940" y2="620" stroke="#888" stroke-width="1.5" stroke-dasharray="6 4"/><text x="946" y="625" class="axis">Vin</text>', '</svg>']
(OUT / "opamp-follower-step-response.svg").write_text("\n".join(svg))

small_bw = FP_HZ * (A0 + 1)
small_tau = 1 / (2*pi*small_bw)
large_slew_duration = (1.4 - 0.2) / SR
print(f"A0={A0:.0f} V/V ({20*__import__('math').log10(A0):.1f} dB)")
print(f"Open-loop pole={FP_HZ:.0f} Hz; approximate follower bandwidth={small_bw/1e6:.3f} MHz")
print(f"Small-signal closed-loop time constant={small_tau*1e9:.2f} ns")
print(f"Large-step ideal slew time={large_slew_duration*1e6:.3f} us")
print(f"Small-step 10-90 time={((small_t90-small_t10) if small_t10 is not None and small_t90 is not None else 0)*1e9:.2f} ns")
print(f"Large-step 10-90 time={((large_t90-large_t10) if large_t10 is not None and large_t90 is not None else 0)*1e6:.2f} us")
print(f"Final large-step output={large_final:.6f} V")
print(f"CSV={OUT/'opamp-follower-step-data.csv'}")
print(f"SVG={OUT/'opamp-follower-step-response.svg'}")

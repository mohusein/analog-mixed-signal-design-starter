#!/usr/bin/env python3
"""Generate deterministic synthetic paired bench/ATE measurements for a demo."""
import csv, random
from pathlib import Path

rng=random.Random(20261219)
params={
    "input_offset": {"units":"mV","mean":0.0,"part_sigma":0.42,"bench_sigma":0.045,"ate_slope":1.015,"ate_bias":0.025,"ate_sigma":0.085,"site_bias":0.035},
    "unity_gain_bandwidth": {"units":"MHz","mean":10.25,"part_sigma":0.32,"bench_sigma":0.045,"ate_slope":1.018,"ate_bias":0.02,"ate_sigma":0.10,"site_bias":-0.045},
    "slew_rate": {"units":"V_per_us","mean":5.65,"part_sigma":0.28,"bench_sigma":0.055,"ate_slope":0.992,"ate_bias":0.025,"ate_sigma":0.09,"site_bias":0.04},
}
out=Path(__file__).resolve().parent/"paired_measurements_demo.csv"
with out.open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(["serial","parameter","tester_site","repeat","bench_value","ate_value","units"])
    for name,p in params.items():
        for i in range(1,31):
            serial=f"S{i:03d}"
            truth=p["mean"]+rng.gauss(0,p["part_sigma"])
            for site in ("SITE1","SITE2"):
                site_offset=0 if site=="SITE1" else p["site_bias"]
                for rep in (1,2,3):
                    bench=truth+rng.gauss(0,p["bench_sigma"])
                    ate=p["ate_bias"]+p["ate_slope"]*truth+site_offset+rng.gauss(0,p["ate_sigma"])
                    w.writerow([serial,name,site,rep,f"{bench:.6f}",f"{ate:.6f}",p["units"]])
print(f"Wrote {out}")

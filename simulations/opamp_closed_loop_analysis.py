#!/usr/bin/env python3
"""Loaded, behavioral two-pole op-amp follower analysis (standard library only)."""
from cmath import phase
from math import atan, atan2, cos, log10, pi, sin, sqrt
from pathlib import Path
import csv
import random

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

A0 = 1000.0
GBW = 10e6
ROUT = 100.0
RLOAD = 10e3
CLOAD = 5e-12
IMAX = 200e-6
SR = 5e6
VLOW, VHIGH = 0.2, 1.6
FP = GBW / A0
WP = 2*pi*FP


def open_loop(f, a0=A0, gbw=GBW, rout=ROUT, rload=RLOAD, cl=CLOAD):
    w = 2*pi*f
    fp = gbw/a0
    amp_mag = a0 / sqrt(1 + (f/fp)**2)
    amp_phase = -atan(f/fp)
    g0 = 1/(1+rout/rload)
    load_mag = g0 / sqrt(1+(w*rout*cl*g0)**2)
    load_phase = -atan(w*rout*cl*g0)
    return amp_mag*load_mag, amp_phase+load_phase


def closed_loop(f, a0=A0, gbw=GBW, rout=ROUT, rload=RLOAD, cl=CLOAD):
    mag_l, ph_l = open_loop(f, a0, gbw, rout, rload, cl)
    # H = L/(1+L), computed as complex arithmetic from polar loop gain.
    loop = complex(mag_l*cos(ph_l), mag_l*sin(ph_l))
    h = loop/(1+loop)
    return abs(h), atan2(h.imag, h.real)


def crossover_metrics(a0, gbw, rout, cl, rload=RLOAD):
    def loopmag(f):
        return open_loop(f,a0,gbw,rout,rload,cl)[0]
    lo, hi = 1.0, 1e10
    for _ in range(80):
        mid = sqrt(lo*hi)
        if loopmag(mid) > 1: lo = mid
        else: hi = mid
    fu = sqrt(lo*hi)
    _, ph = open_loop(fu,a0,gbw,rout,rload,cl)
    pm = 180 + ph*180/pi
    h0 = closed_loop(1e-3,a0,gbw,rout,rload,cl)[0]
    target = h0/sqrt(2)
    lo, hi = 1.0, 1e10
    for _ in range(80):
        mid = sqrt(lo*hi)
        if closed_loop(mid,a0,gbw,rout,rload,cl)[0] > target: lo=mid
        else: hi=mid
    return fu, pm, sqrt(lo*hi), h0


def dc_gain(a0, rout, rload):
    g0=1/(1+rout/rload)
    return a0*g0/(1+a0*g0)

# AC response overlays for three capacitive loads.
frequencies=[10**(i/100) for i in range(0, 901)]  # 1 Hz to 1 GHz
loads=[1e-12,5e-12,10e-12]
series=[]
metrics=[]
for cl in loads:
    data=[]
    fu,pm,bw,h0=crossover_metrics(A0,GBW,ROUT,cl)
    metrics.append((cl,fu,pm,bw,h0))
    for f in frequencies:
        mag,ph=closed_loop(f,A0,GBW,ROUT,RLOAD,cl)
        data.append((f,20*log10(mag),ph*180/pi))
    series.append(data)

with (OUT/"opamp-loaded-ac-sweep.csv").open("w",newline="") as f:
    w=csv.writer(f); w.writerow(["frequency_Hz","gain_dB_1pF","phase_deg_1pF","gain_dB_5pF","phase_deg_5pF","gain_dB_10pF","phase_deg_10pF"])
    for i,fr in enumerate(frequencies):
        w.writerow([f"{fr:.8g}"]+[f"{series[j][i][k]:.7g}" for j in range(3) for k in (1,2)])

# Seeded sensitivity sweep. These independent spreads are illustrative, not foundry distributions.
rng=random.Random(401)
mc=[]
for _ in range(1000):
    a0=max(10,rng.gauss(A0,A0*0.10))
    gbw=max(1e5,rng.gauss(GBW,GBW*0.15))
    rout=max(1,rng.gauss(ROUT,ROUT*0.20))
    cl=max(0.2e-12,rng.gauss(CLOAD,CLOAD*0.10))
    fu,pm,bw,h0=crossover_metrics(a0,gbw,rout,cl)
    mc.append((fu,pm,bw,20*log10(h0),a0,gbw,rout,cl))
with (OUT/"opamp-model-sensitivity.csv").open("w",newline="") as f:
    w=csv.writer(f); w.writerow(["unity_cross_Hz","phase_margin_deg","closed_loop_bw_Hz","dc_gain_dB","A0_VperV","GBW_Hz","Rout_ohm","Cload_F"])
    w.writerows([[f"{x:.8g}" for x in row] for row in mc])

def percentile(v,p):
    q=sorted(v); x=(len(q)-1)*p; lo=int(x); hi=min(lo+1,len(q)-1); return q[lo]+(q[hi]-q[lo])*(x-lo)

# Coupled state simulation: first-pole amplifier command plus Rout, RL||CL output.
def rk4(state,vin,dt,a0=A0,gbw=GBW,rout=ROUT,rload=RLOAD,cl=CLOAD,imax=IMAX,sr=SR):
    wp=2*pi*(gbw/a0)
    def d(s):
        x,v=s
        dx=max(-sr,min(sr,wp*(a0*(vin-v)-x)))
        io=max(-imax,min(imax,(x-v)/rout))
        dv=(io-v/rload)/cl
        return dx,dv
    x,v=state
    k1=d((x,v)); k2=d((x+dt*k1[0]/2,v+dt*k1[1]/2)); k3=d((x+dt*k2[0]/2,v+dt*k2[1]/2)); k4=d((x+dt*k3[0],v+dt*k3[1]))
    xn=x+dt*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6
    vn=v+dt*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6
    return xn,min(VHIGH,max(VLOW,vn))

def equilibrium(vin,a0=A0,rout=ROUT,rload=RLOAD):
    g0=1/(1+rout/rload); v=(a0*g0/(1+a0*g0))*vin; return v,v/g0

def transient(start,end,duration,dt,step_sample):
    v0,x0=equilibrium(start)
    state=(x0,v0); n=round(duration/dt); every=max(1,round(step_sample/dt)); rows=[]
    vf,_=equilibrium(end); vstart=v0; t10=t90=None
    lo=vstart+.1*(vf-vstart); hi=vstart+.9*(vf-vstart)
    for i in range(n+1):
        t=i*dt; x,v=state
        if i%every==0 or i==n: rows.append((t,end,v,x))
        if t10 is None and v>=lo: t10=t
        if t90 is None and v>=hi: t90=t
        if i<n: state=rk4(state,end,dt)
    return rows,vf,t10,t90

small=transient(.700,.710,0.5e-6,0.1e-9,0.5e-9)
large=transient(.200,1.400,260e-6,0.5e-9,0.1e-6)
with (OUT/"opamp-loaded-step-data.csv").open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["case","time_s","vin_V","vout_V","internal_command_V"])
    for name,result in (("small_10mV",small),("large_1p2V",large)):
        for t,vin,v,x in result[0]: w.writerow([name,f"{t:.8g}",f"{vin:.7g}",f"{v:.8g}",f"{x:.8g}"])

# SVG: magnitude response at 1, 5, and 10 pF.
W,H=1100,680; x0,x1=100,1030; top1,bottom1=70,320;top2,bottom2=410,620
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">','<rect width="100%" height="100%" fill="white"/>','<style>text{font-family:Arial,sans-serif;fill:#222}.title{font-size:20px;font-weight:bold}.axis{font-size:14px}.tick{font-size:12px}</style>','<text x="550" y="32" text-anchor="middle" class="title">Loaded unity-follower AC response</text>']
colors=['#2e8b57','#1769aa','#c0392b']
for panel in range(2):
    y0,y1=(top1,bottom1) if panel==0 else (top2,bottom2)
    ymin,ymax=(-100,5) if panel==0 else (-190,5)
    title='Closed-loop magnitude (dB)' if panel==0 else 'Closed-loop phase (degrees)'
    svg.append(f'<text x="{x0}" y="{y0-12}" class="title">{title}</text>')
    for dec in range(10):
        f=10**dec; frac=dec/9; x=x0+frac*(x1-x0)
        svg.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="#ddd"/>')
        svg.append(f'<text x="{x:.1f}" y="{y1+17}" text-anchor="middle" class="tick">10^{dec}</text>')
    for k in range(6):
        val=ymin+k*(ymax-ymin)/5; y=y1-(val-ymin)/(ymax-ymin)*(y1-y0)
        svg.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="#eee"/>')
        svg.append(f'<text x="{x0-10}" y="{y+4:.1f}" text-anchor="end" class="tick">{val:.0f}</text>')
    for j,data in enumerate(series):
        pts=[]
        for f,db,ph in data:
            val=db if panel==0 else ph
            xf=x0+log10(f)/9*(x1-x0); yf=y1-(val-ymin)/(ymax-ymin)*(y1-y0)
            pts.append(f'{xf:.1f},{yf:.1f}')
        svg.append(f'<polyline fill="none" stroke="{colors[j]}" stroke-width="2" points="{" ".join(pts)}"/>')
    svg.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#333"/>')
    svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#333"/>')
    svg.append(f'<text x="560" y="{y1+38}" text-anchor="middle" class="axis">Frequency (Hz, logarithmic)</text>')
for j,lab in enumerate(['CL = 1 pF','CL = 5 pF','CL = 10 pF']):
    x=420+j*150;svg.append(f'<line x1="{x}" y1="660" x2="{x+30}" y2="660" stroke="{colors[j]}" stroke-width="3"/><text x="{x+36}" y="665" class="axis">{lab}</text>')
svg.append('</svg>');(OUT/'opamp-loaded-ac-response.svg').write_text('\n'.join(svg))

print('Nominal AC results (10 kOhm load):')
for cl,fu,pm,bw,h0 in metrics: print(f'  CL={cl/1e-12:.0f} pF: loop crossover={fu/1e6:.3f} MHz, phase margin={pm:.2f} deg, closed-loop BW={bw/1e6:.3f} MHz, DC gain={20*log10(h0):.4f} dB')
print('Seeded 1000-run sensitivity sweep (illustrative independent parameter spreads):')
for idx,label in ((0,'loop crossover MHz'),(1,'phase margin deg'),(2,'closed-loop BW MHz'),(3,'DC gain dB')):
    vals=[r[idx]/1e6 if idx in (0,2) else r[idx] for r in mc]
    print(f'  {label}: median={percentile(vals,.50):.4g}, p05={percentile(vals,.05):.4g}, p95={percentile(vals,.95):.4g}')
print(f'Small-signal loaded 10-90 rise={(small[3]-small[2])*1e9:.2f} ns; final={small[1]:.6f} V')
print(f'Large-signal loaded 10-90 rise={(large[3]-large[2])*1e6:.3f} us; full ideal SR time={(1.4-.2)/SR*1e6:.3f} us; final={large[1]:.6f} V')
print(f'Wrote results under {OUT}')

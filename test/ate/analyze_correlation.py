#!/usr/bin/env python3
"""Summarize paired tester-to-bench correlation and repeatability (stdlib only)."""
import argparse,csv,math
from collections import defaultdict
from pathlib import Path


def mean(xs): return sum(xs)/len(xs) if xs else float('nan')
def stdev(xs):
    m=mean(xs)
    return math.sqrt(sum((x-m)**2 for x in xs)/(len(xs)-1)) if len(xs)>1 else float('nan')
def quantile(xs,p):
    x=sorted(xs); pos=(len(x)-1)*p; lo=int(pos); hi=min(lo+1,len(x)-1)
    return x[lo]+(x[hi]-x[lo])*(pos-lo)

def load(path):
    pairs=defaultdict(list); units={}; keys=set()
    with open(path,newline='',encoding='utf-8') as f:
        for row in csv.DictReader(f):
            par=row['parameter']; site=row['tester_site']; serial=row['serial']; rep=row['repeat']
            key=(par,serial,site,rep)
            if key in keys: raise ValueError(f"duplicate measurement key {key}")
            keys.add(key)
            if par in units and units[par]!=row['units']: raise ValueError(f"inconsistent units for {par}")
            units[par]=row['units']
            pairs[par].append({**row,'bench':float(row['bench_value']),'ate':float(row['ate_value'])})
    return pairs,units

def device_means(rows):
    by_device=defaultdict(lambda:{'bench':[],'ate':[]})
    for r in rows:
        by_device[r['serial']]['bench'].append(r['bench'])
        by_device[r['serial']]['ate'].append(r['ate'])
    return [{'serial':serial,'bench':mean(v['bench']),'ate':mean(v['ate'])}
            for serial,v in sorted(by_device.items())]

def analyze(rows,unit):
    # Average repeated pairs within each device before regression/agreement statistics.
    # This prevents 6 repeated readings per part from being treated as 6 independent parts.
    paired=device_means(rows)
    xs=[r['bench'] for r in paired]; ys=[r['ate'] for r in paired]
    mx,my=mean(xs),mean(ys)
    ssx=sum((x-mx)**2 for x in xs); ssy=sum((y-my)**2 for y in ys)
    cov=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    slope=cov/ssx if ssx else float('nan'); intercept=my-slope*mx
    corr=cov/math.sqrt(ssx*ssy) if ssx and ssy else float('nan')
    diffs=[y-x for x,y in zip(xs,ys)]; bias=mean(diffs); sd_diff=stdev(diffs)
    absdiff=[abs(d) for d in diffs]
    groups=defaultdict(list); site_diff=defaultdict(list)
    for r in rows:
        groups[(r['serial'],r['tester_site'])].append(r['ate'])
        site_diff[r['tester_site']].append(r['ate']-r['bench'])
    ss_within=sum(sum((x-mean(vals))**2 for x in vals) for vals in groups.values())
    dof=sum(len(v)-1 for v in groups.values())
    repeat_sd=math.sqrt(ss_within/dof) if dof else float('nan')
    site_bias={site:mean(v) for site,v in site_diff.items()}
    site_span=max(site_bias.values())-min(site_bias.values()) if site_bias else float('nan')
    return {
      'parameter':rows[0]['parameter'],'units':unit,'n_measurement_pairs':len(rows),'n_devices':len(paired),
      'n_sites':len(site_bias),'mean_bench_device_avg':mx,'mean_ate_device_avg':my,'bias_ate_minus_bench_device_avg':bias,
      'bias_ci95_low_device_avg':bias-1.96*sd_diff/math.sqrt(len(diffs)),'bias_ci95_high_device_avg':bias+1.96*sd_diff/math.sqrt(len(diffs)),
      'sd_device_mean_differences':sd_diff,'loa95_low_device_avg':bias-1.96*sd_diff,'loa95_high_device_avg':bias+1.96*sd_diff,
      'mae_device_avg':mean(absdiff),'rmse_device_avg':math.sqrt(mean([d*d for d in diffs])),'p95_abs_error_device_avg':quantile(absdiff,.95),
      'pearson_r_device_avg':corr,'regression_slope_ate_vs_bench_device_avg':slope,'regression_intercept_device_avg':intercept,'r_squared_device_avg':corr*corr,
      'pooled_ate_repeatability_sd':repeat_sd,'site_bias_min':min(site_bias.values()),'site_bias_max':max(site_bias.values()),'site_bias_span':site_span,
    }

def write_csv(path,rows):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def plot_svg(path, pairs, metrics, mode):
    width=980; panel_h=235; top=50; left=100; right=930; plot_w=right-left; bottom_pad=35
    colors={'SITE1':'#1769aa','SITE2':'#d97706'}
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{top+panel_h*len(metrics)}" viewBox="0 0 {width} {top+panel_h*len(metrics)}">','<rect width="100%" height="100%" fill="white"/>','<style>text{font-family:Arial,sans-serif;fill:#222}.title{font-size:17px;font-weight:bold}.axis{font-size:12px}.small{font-size:11px}</style>']
    for idx,m in enumerate(metrics):
        rows=device_means(pairs[m['parameter']]); ytop=top+idx*panel_h; ybot=ytop+panel_h-bottom_pad
        if mode=='scatter':
            xs=[r['bench'] for r in rows];ys=[r['ate'] for r in rows]
            lo=min(xs+ys);hi=max(xs+ys);pad=max((hi-lo)*.07,1e-6);lo-=pad;hi+=pad
            xmin=xmax=lo; xmax=hi; ymin=ymax=lo; ymax=hi
            title=f"{m['parameter']} ({m['units']}), r={m['pearson_r_device_avg']:.3f}, bias={m['bias_ate_minus_bench_device_avg']:.4g} {m['units']}"
            xx=lambda v:left+(v-xmin)/(xmax-xmin)*plot_w
            yy=lambda v:ybot-(v-ymin)/(ymax-ymin)*(ybot-ytop)
            svg.append(f'<text x="{left}" y="{ytop-12}" class="title">{title}</text>')
            svg.append(f'<line x1="{xx(lo):.1f}" y1="{yy(lo):.1f}" x2="{xx(hi):.1f}" y2="{yy(hi):.1f}" stroke="#777" stroke-dasharray="6 4"/>')
            for r in rows:
                svg.append(f'<circle cx="{xx(r["bench"]):.1f}" cy="{yy(r["ate"]):.1f}" r="2.5" fill="#1769aa" fill-opacity="0.62"/>')
            ylo=m['regression_intercept_device_avg']+m['regression_slope_ate_vs_bench_device_avg']*lo; yhi=m['regression_intercept_device_avg']+m['regression_slope_ate_vs_bench_device_avg']*hi
            svg.append(f'<line x1="{xx(lo):.1f}" y1="{yy(ylo):.1f}" x2="{xx(hi):.1f}" y2="{yy(yhi):.1f}" stroke="#b91c1c" stroke-width="2"/>')
            xlabel='Bench value';ylabel='ATE value'
        else:
            avgs=[(r['bench']+r['ate'])/2 for r in rows]; diffs=[r['ate']-r['bench'] for r in rows]
            xmin=min(avgs);xmax=max(avgs);xpad=max((xmax-xmin)*.07,1e-6);xmin-=xpad;xmax+=xpad
            ymin=min(diffs+[m['loa95_low_device_avg']]);ymax=max(diffs+[m['loa95_high_device_avg']]);ypad=max((ymax-ymin)*.12,1e-6);ymin-=ypad;ymax+=ypad
            title=f"{m['parameter']} ({m['units']}), bias={m['bias_ate_minus_bench_device_avg']:.4g}, 95% LoA [{m['loa95_low_device_avg']:.4g}, {m['loa95_high_device_avg']:.4g}]"
            xx=lambda v:left+(v-xmin)/(xmax-xmin)*plot_w
            yy=lambda v:ybot-(v-ymin)/(ymax-ymin)*(ybot-ytop)
            svg.append(f'<text x="{left}" y="{ytop-12}" class="title">{title}</text>')
            for val,color,dash in [(0,'#777','5 4'),(m['bias_ate_minus_bench_device_avg'],'#b91c1c',''),(m['loa95_low_device_avg'],'#6b7280','3 4'),(m['loa95_high_device_avg'],'#6b7280','3 4')]:
                svg.append(f'<line x1="{left}" y1="{yy(val):.1f}" x2="{right}" y2="{yy(val):.1f}" stroke="{color}" stroke-dasharray="{dash}"/>')
            for r in rows:
                avg=(r['bench']+r['ate'])/2;diff=r['ate']-r['bench']
                svg.append(f'<circle cx="{xx(avg):.1f}" cy="{yy(diff):.1f}" r="2.5" fill="#1769aa" fill-opacity="0.62"/>')
            xlabel='Mean of bench and ATE';ylabel='ATE minus bench'
        svg.append(f'<line x1="{left}" y1="{ybot}" x2="{right}" y2="{ybot}" stroke="#333"/><line x1="{left}" y1="{ytop}" x2="{left}" y2="{ybot}" stroke="#333"/>')
        svg.append(f'<text x="{(left+right)/2}" y="{ybot+25}" text-anchor="middle" class="axis">{xlabel}</text>')
        svg.append(f'<text x="20" y="{(ytop+ybot)/2}" transform="rotate(-90 20 {(ytop+ybot)/2})" text-anchor="middle" class="axis">{ylabel}</text>')
    svg.append('</svg>');Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text('\n'.join(svg),encoding='utf-8')

def report(path,metrics,data_path):
    lines=['# Tester-to-Bench Correlation Demo','',
      '![Paired bench and ATE measurements](correlation-scatter.svg)','',
      '![Bland-Altman agreement plots](correlation-bland-altman.svg)','',
      '> **Synthetic demonstration only.** These data are generated from an illustrative model and are not silicon measurements, tester qualification, or a production guardband input.','',
      f'- Paired input file: `{Path(data_path).name}`','- 30 synthetic devices per parameter, measured at two synthetic tester sites with three repeats at each site.','- Differences are calculated as ATE minus bench; repeated readings are averaged by device for agreement and regression metrics.','',
      '## Summary','',
      '| Parameter | Devices (pairs) | Bias of device means | 95% LoA of device means | Repeatability SD | Pearson r | Site bias span |','|---|---:|---:|---:|---:|---:|---:|']
    for m in metrics:
        u=m['units']; lines.append(f"| {m['parameter']} ({u}) | {m['n_devices']} ({m['n_measurement_pairs']}) | {m['bias_ate_minus_bench_device_avg']:.4g} | {m['loa95_low_device_avg']:.4g} to {m['loa95_high_device_avg']:.4g} | {m['pooled_ate_repeatability_sd']:.4g} | {m['pearson_r_device_avg']:.4f} | {m['site_bias_span']:.4g} |")
    lines += ['',
      '## How to interpret this report','',
      'Correlation describes whether two methods move together; it does not establish agreement. Review bias, limits of agreement, regression slope/intercept, repeatability, and site-to-site shifts together. Repeated readings are averaged by device across sites before calculating bias, limits of agreement, regression, and correlation, so repeated measurements are not treated as independent devices. The 95% limits of agreement are the device-mean difference ± 1.96 sample standard deviations; they describe averages across the demo repeats/sites, not a single production read. The bias interval uses a normal approximation over 30 synthetic device means.', '',
      'The pooled repeatability standard deviation comes from repeated ATE readings grouped by device and tester site. It does not include all sources of reproducibility such as different operators, days, load boards, temperature chambers, or tester models.', '',
      '## ATE engineering use','',
      'For real correlation, preserve paired identities and test conditions across bench and ATE. Include production-representative sites, testers, load boards, temperatures, and repetitions. Investigate systematic slope/intercept and site shifts before converting characterization results into guardband uncertainty. Keep this correlation analysis separate from product-spec limit approval.','',
      'No pass/fail decision is issued by this script. Do not treat these synthetic statistics as measurement uncertainty or production limits.','']
    Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text('\n'.join(lines),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--out',required=True);ap.add_argument('--report',required=True);a=ap.parse_args()
    pairs,units=load(a.data);metrics=[analyze(rows,units[name]) for name,rows in sorted(pairs.items())]
    write_csv(a.out,metrics);report(a.report,metrics,a.data)
    outdir=Path(a.report).parent
    plot_svg(outdir/'correlation-scatter.svg',pairs,metrics,'scatter')
    plot_svg(outdir/'correlation-bland-altman.svg',pairs,metrics,'bland')
    for m in metrics:
        print(f"{m['parameter']}: devices={m['n_devices']}, repeated_pairs={m['n_measurement_pairs']}, bias={m['bias_ate_minus_bench_device_avg']:.4g} {m['units']}, LoA95=[{m['loa95_low_device_avg']:.4g}, {m['loa95_high_device_avg']:.4g}], repeatability SD={m['pooled_ate_repeatability_sd']:.4g}, r={m['pearson_r_device_avg']:.4f}")
if __name__=='__main__': main()

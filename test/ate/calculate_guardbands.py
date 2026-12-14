#!/usr/bin/env python3
"""Create provisional ATE guardband summaries from spec and measurement CSVs.

The tool does not choose product specifications or measurement uncertainty. Both
must be reviewed inputs. Demo data is synthetic and must never become production
limits without characterization and measurement-system approval.
"""
import argparse
import csv
import math
from pathlib import Path


def number(value):
    return None if value is None or value.strip() == "" else float(value)


def read_specs(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    specs={}
    for row in rows:
        name=row["parameter"].strip()
        lower=number(row.get("lower_spec")); upper=number(row.get("upper_spec"))
        uncertainty=number(row.get("expanded_uncertainty"))
        if not name or (lower is None and upper is None):
            raise ValueError(f"{path}: {name or '<blank>'} needs a name and at least one spec bound")
        if uncertainty is None or uncertainty < 0:
            raise ValueError(f"{path}: {name} needs nonnegative expanded_uncertainty")
        if lower is not None and upper is not None and lower >= upper:
            raise ValueError(f"{path}: lower_spec must be less than upper_spec for {name}")
        specs[name]={**row,"lower":lower,"upper":upper,"uncertainty":uncertainty}
    return specs


def read_data(path, specs):
    values={key:[] for key in specs}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            name=row["parameter"].strip()
            if name not in specs:
                raise ValueError(f"{path}: measurement parameter {name!r} has no matching spec")
            values[name].append(float(row["value"]))
    return values


def summarize(name, spec, vals):
    lo,hi,u=spec["lower"],spec["upper"],spec["uncertainty"]
    test_lo=lo+u if lo is not None else None
    test_hi=hi-u if hi is not None else None
    feasible=(test_lo is None or test_hi is None or test_lo <= test_hi)
    n=len(vals)
    mean=sum(vals)/n if n else None
    stdev=math.sqrt(sum((x-mean)**2 for x in vals)/(n-1)) if n>1 else None
    cpk=None
    if stdev is not None and stdev>0:
        indices=[]
        if hi is not None: indices.append((hi-mean)/(3*stdev))
        if lo is not None: indices.append((mean-lo)/(3*stdev))
        cpk=min(indices) if indices else None
    passed=sum(1 for x in vals if feasible and (test_lo is None or x>=test_lo) and (test_hi is None or x<=test_hi))
    return {
      "parameter":name,"units":spec.get("units",""),"lower_spec":lo,"upper_spec":hi,
      "expanded_uncertainty":u,"candidate_lower_test_limit":test_lo,"candidate_upper_test_limit":test_hi,
      "guardband_feasible":feasible,"sample_count":n,"sample_mean":mean,"sample_stdev":stdev,
      "sample_min":min(vals) if vals else None,"sample_max":max(vals) if vals else None,
      "cpk_to_engineering_spec":cpk,"demo_pass":passed,"demo_fail":n-passed,
      "demo_pass_fraction":passed/n if n else None,
    }


def write_csv(path, rows):
    fields=list(rows[0].keys()) if rows else []
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)


def write_report(path, rows, data_path, spec_path):
    out=["# ATE Guardband Calculation Summary","",
      "> **Demonstration only.** The input characterization data is synthetic, and the specifications and uncertainty values are provisional project assumptions. This report is not a production test limit release.","",
      f"- Characterization input: `{data_path}`","- Spec / uncertainty input: `{spec_path}`","",
      "Candidate test limits move each engineering spec inward by the supplied expanded measurement uncertainty: `LSL + U` and `USL - U`. One-sided limits are moved inward on their specified side. A collapsed interval is flagged infeasible.","",
      "| Parameter | Engineering spec | Expanded U | Candidate test interval | Demo pass / total | Cpk to spec | Feasible |","|---|---:|---:|---:|---:|---:|:---:|"]
    for r in rows:
        lo="—" if r["lower_spec"] is None else f'{r["lower_spec"]:g}'
        hi="—" if r["upper_spec"] is None else f'{r["upper_spec"]:g}'
        tl="—" if r["candidate_lower_test_limit"] is None else f'{r["candidate_lower_test_limit"]:g}'
        th="—" if r["candidate_upper_test_limit"] is None else f'{r["candidate_upper_test_limit"]:g}'
        cpk="—" if r["cpk_to_engineering_spec"] is None else f'{r["cpk_to_engineering_spec"]:.2f}'
        feasible="yes" if r["guardband_feasible"] else "NO"
        out.append(f'| {r["parameter"]} ({r["units"]}) | {lo} to {hi} | {r["expanded_uncertainty"]:g} | {tl} to {th} | {r["demo_pass"]}/{r["sample_count"]} | {cpk} | {feasible} |')
    out += ["","Cpk is calculated against the engineering specification, not the candidate test limits. The demo pass count only illustrates the algorithm. It is not an estimate of product yield, false-accept risk, or false-reject risk.","",
      "## Release checks required","",
      "Before production use, replace the demo inputs with approved electrical limits and measurement-system data; verify tester-to-lab correlation, repeatability/reproducibility, multisite effects, load-board parasitics, temperature behavior, and false-accept/false-reject risk. Review every candidate limit with design, product, quality, and test owners.",""]
    Path(path).write_text("\n".join(out),encoding="utf-8")


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--spec",required=True,help="CSV: parameter,lower_spec,upper_spec,expanded_uncertainty,units")
    ap.add_argument("--data",required=True,help="CSV: serial,parameter,value")
    ap.add_argument("--out",required=True,help="Summary CSV output")
    ap.add_argument("--report",required=True,help="Markdown report output")
    a=ap.parse_args()
    specs=read_specs(a.spec); data=read_data(a.data,specs)
    rows=[summarize(k,specs[k],data[k]) for k in specs]
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    Path(a.report).parent.mkdir(parents=True,exist_ok=True)
    write_csv(a.out,rows);write_report(a.report,rows,a.data,a.spec)
    print(f"Wrote {a.out} and {a.report}; {sum(r['sample_count'] for r in rows)} synthetic measurements summarized.")
    for r in rows:
        lo=r['candidate_lower_test_limit'];hi=r['candidate_upper_test_limit']
        print(f"{r['parameter']}: candidate limits {lo if lo is not None else '-'} .. {hi if hi is not None else '-'} {r['units']}; demo pass {r['demo_pass']}/{r['sample_count']}; feasible={r['guardband_feasible']}")

if __name__=="__main__": main()

"""Works out every figure the tests compare against, from the raw CSV files only.
It does not read the model or any DAX. Writes baseline.json next to this file.
    python tests/baseline.py
"""
import csv, json, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")


def rows(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fl(x):
    return float(x) if x not in ("", None) else 0.0


progress, cost, hours = rows("fact_progress.csv"), rows("fact_cost.csv"), rows("fact_hours.csv")
safety, tests, prod, ncr = rows("fact_safety_event.csv"), rows("fact_quality_test.csv"), rows("fact_production.csv"), rows("fact_ncr.csv")
projects, events, access = rows("project.csv"), rows("event_type.csv"), rows("user_access.csv")
b = {}

counts = {"fact_progress": len(progress), "fact_cost": len(cost), "fact_hours": len(hours), "fact_change_order": len(rows("fact_change_order.csv")),
          "fact_safety_event": len(safety), "fact_quality_test": len(tests), "fact_ncr": len(ncr), "fact_equipment": len(rows("fact_equipment.csv")),
          "fact_production": len(prod)}
b["rows_total"] = sum(counts.values())
b["rows_by_file"] = counts

rev = lambda r: fl(r["Revenue Earned"])
b["revenue_all"] = sum(map(rev, progress))
b["cost_all"] = sum(fl(r["Actual Cost"]) for r in cost)
b["margin_all"] = (b["revenue_all"] - b["cost_all"]) / b["revenue_all"]
b["revenue_2026"] = sum(rev(r) for r in progress if r["Month Date"].startswith("2026"))
b["revenue_2025_to_nov"] = sum(rev(r) for r in progress if r["Month Date"][:7] in {f"2025-{m:02d}" for m in range(1, 12)})
b["revenue_growth_2026"] = (b["revenue_2026"] - b["revenue_2025_to_nov"]) / b["revenue_2025_to_nov"]

status = {p["Project Key"]: p["Project Status"] for p in projects}
active26 = {r["Project Key"] for r in progress if r["Month Date"].startswith("2026")}
open26 = {k for k in active26 if status[k] != "Completed"}
b["open_jobs_2026"] = len(open26)

ev, ac, pv = defaultdict(float), defaultdict(float), defaultdict(float)
for r in cost:
    ev[r["Project Key"]] += fl(r["Earned Value"]); ac[r["Project Key"]] += fl(r["Actual Cost"])
for r in progress:
    pv[r["Project Key"]] += fl(r["Planned Value"])
risk = [k for k in open26 if (ac[k] and ev[k] / ac[k] < 0.95) or (pv[k] and ev[k] / pv[k] < 0.90)]
b["at_risk_2026"] = len(risk)
b["weakest_cpi"] = min(ev[k] / ac[k] for k in risk)

rec = {e["Event Type Key"] for e in events if e["Is Recordable"] == "1"}
n_rec = sum(1 for r in safety if r["Event Date"].startswith("2026") and r["Event Type Key"] in rec)
h26 = sum(fl(r["Hours Worked"]) for r in hours if r["Month Date"].startswith("2026"))
b["trir_2026"] = n_rec * 200000 / h26
b["overtime_2026"] = sum(fl(r["Overtime Hours"]) for r in hours if r["Month Date"].startswith("2026")) / h26
t26 = [r for r in tests if r["Test Date"].startswith("2026")]
b["pass_rate_2026"] = sum(fl(r["Tests Passed"]) for r in t26) / sum(fl(r["Tests Taken"]) for r in t26)
b["tons_2026"] = sum(fl(r["Produced Tons"]) for r in prod if r["Production Date"].startswith("2026"))
b["ncr_closed_2026"] = sum(1 for r in ncr if r["Closed Date"].startswith("2026"))

company_of = {p["Project Key"]: p["Company Key"] for p in projects}
south = {c["Company Key"] for c in rows("company.csv") if c["Region"] == "Southeast"}
b["southeast_company_keys"] = sorted(south)
b["revenue_southeast"] = sum(rev(r) for r in progress if company_of[r["Project Key"]] in south)
mine = {a["Company Key"] for a in access if a["User Email"] == "pm.southeast@example.com"}
b["pm_southeast_company_keys"] = sorted(mine)
b["revenue_pm_southeast"] = sum(rev(r) for r in progress if company_of[r["Project Key"]] in mine)

with open(os.path.join(HERE, "baseline.json"), "w", encoding="utf-8") as f:
    json.dump(b, f, indent=2)
print(json.dumps(b, indent=2))

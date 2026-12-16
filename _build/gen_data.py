"""Synthetic data for the OwenCore concept report. Fixed seed, so re-running gives the same files.
All values are invented. Company names are invented too; every project, person, plant, asset and number is fictional.
Run:  python gen_data.py   (writes ../data/*.csv)
"""
import csv, math, os, random
from datetime import date, timedelta

random.seed(34067)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUT, exist_ok=True)
AS_OF = date(2026, 11, 30)
START, END = date(2022, 1, 1), date(2026, 12, 31)


def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name:26s}{len(rows):>8,} rows")


def month_add(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m + 1, 1)


def months_between(a, b):
    return (b.year - a.year) * 12 + b.month - a.month


MONTHS = [month_add(START, i) for i in range(months_between(START, AS_OF) + 1)]

# ---------------- dimensions ----------------
cal = []
d = START
while d <= END:
    season = "Peak season" if 5 <= d.month <= 10 else ("Shoulder season" if d.month in (4, 11) else "Winter")
    cal.append([d.isoformat(), d.year, (d.month - 1) // 3 + 1, f"Q{(d.month - 1) // 3 + 1}", d.month, d.strftime("%b"),
                d.strftime("%b %Y"), d.year * 100 + d.month, date(d.year, d.month, 1).isoformat(), d.strftime("%a"),
                d.isoweekday(), 1 if d.isoweekday() <= 5 else 0, season])
    d += timedelta(days=1)
write("date.csv", ["Date", "Year", "Quarter Number", "Quarter", "Month Number", "Month", "Month Year", "Month Year Number",
                   "Month Start", "Day Name", "Day Of Week", "Is Weekday", "Construction Season"], cal)

# key, name, region, share of work, winter factor, states
COMPANIES = [
    (1, "Ashgrove Paving", "Northeast", 0.19, 0.35, ["NJ", "NY", "PA"]),
    (2, "Kestrel Ridge Builders", "Southeast", 0.19, 0.72, ["SC", "GA", "NC"]),
    (3, "Pinecrest Civil", "Midwest", 0.16, 0.38, ["MO", "IL", "AR"]),
    (4, "Basalt Coast Contractors", "California", 0.17, 0.85, ["CA"]),
    (5, "Summit Ridge Works", "Mountain West", 0.13, 0.30, ["WY", "UT", "ID"]),
    (6, "Arctic Fjord Works", "Alaska", 0.11, 0.15, ["AK"]),
    (7, "OwenCore Solutions", "National", 0.05, 0.55, ["IN", "OH", "TX"]),
]
write("company.csv", ["Company Key", "Company", "Region"], [[c[0], c[1], c[2]] for c in COMPANIES])
COMP = {c[0]: c for c in COMPANIES}

SECTORS = [("Highway", 0.46), ("Municipal", 0.22), ("Airport", 0.09), ("Site Development", 0.15), ("Rail & Transit", 0.08)]
OWNERS = {"Highway": ["State DOT"] * 8 + ["County or City"] * 2, "Municipal": ["County or City"] * 9 + ["Private"],
          "Airport": ["Airport Authority"] * 7 + ["Federal"] * 3, "Site Development": ["Private"] * 9 + ["County or City"],
          "Rail & Transit": ["Transit Agency"] * 8 + ["Private"] * 2}
WORK = {"Highway": ["Resurfacing", "Reconstruction", "Interchange Improvements", "Bridge Approach Paving", "Mill and Overlay", "Widening"],
        "Municipal": ["Street Rehabilitation", "Utility and Paving", "Downtown Streetscape", "Chip Seal Program", "Intersection Upgrade"],
        "Airport": ["Runway Rehabilitation", "Taxiway Reconstruction", "Apron Expansion"],
        "Site Development": ["Logistics Park Site Work", "Industrial Pad and Paving", "Commercial Site Package", "Subdivision Roads"],
        "Rail & Transit": ["Rail Yard Paving", "Transit Corridor Civil Works", "Grade Crossing Program"]}
PLACES = ["Alder", "Birch Creek", "Cedar Ridge", "Dover Mill", "Eagle Pass", "Fox Hollow", "Granite Bay", "Harbor Point", "Iron Gate",
          "Juniper", "Kestrel Flats", "Larkspur", "Maple Junction", "North Fork", "Orchard Hill", "Pine Bluff", "Quarry Road",
          "Red Mesa", "Silver Lake", "Timber Run", "Union Grove", "Valley View", "Willow Bend", "Yellow Pine", "Copper Canyon",
          "Elk Meadow", "Foundry Park", "Glacier View", "Hickory Flat", "Lakeshore"]
PMS = ["A. Rivera", "B. Chen", "C. Okafor", "D. Novak", "E. Haddad", "F. Lindqvist", "G. Marsh", "H. Tanaka", "I. Delgado",
       "J. Whitfield", "K. Banerjee", "L. Romero", "M. Sokol", "N. Abara", "O. Pruitt", "P. Ivanov"]


def pick(weighted):
    r, acc = random.random(), 0
    for v, w in weighted:
        acc += w
        if r <= acc:
            return v
    return weighted[-1][0]


# later awards are larger and longer, which keeps revenue growing and leaves a realistic backlog
EXTRA = 4                      # extra months of duration for recent awards
COHORT = (1.26, 1.12, 1.41)
projects = []
key = 0
used = set()
for c in COMPANIES:
    count = max(8, round(262 * c[3]))
    for i in range(count):
        key += 1
        sector = pick(SECTORS)
        # starts spread from mid 2023 to autumn 2026 so the portfolio is steady across the three years
        start = month_add(date(2022, 1, 1), int((i + random.random()) / count * 59))
        dur = random.choice([5, 6, 7, 8, 10, 11, 12, 14, 16, 18, 22])
        value = round(math.exp(random.gauss(math.log(11_500_000), 0.75)) / 10000) * 10000
        value = max(1_200_000, min(value, 68_000_000))
        if sector == "Airport":
            value = round(value * 1.3 / 10000) * 10000
        late = max(0.0, months_between(date(2025, 1, 1), start) / 22)
        dur += round(EXTRA * late)
        value = round(value * COHORT[0 if start < date(2024, 7, 1) else (1 if start < date(2025, 7, 1) else 2)] / 10000) * 10000
        margin = round(random.uniform(0.085, 0.165), 4)
        cpi = min(1.09, max(0.86, random.gauss(0.993, 0.038)))     # cost performance factor
        spi = min(1.10, max(0.74, random.gauss(0.985, 0.062)))     # schedule performance factor
        while True:
            nm = f"{random.choice(PLACES)} {random.choice(WORK[sector])}"
            if nm not in used:
                used.add(nm)
                break
        projects.append(dict(key=key, company=c[0], number=f"P-{start.year % 100}{key:04d}", name=nm, sector=sector,
                             owner=random.choice(OWNERS[sector]),
                             contract=pick([("Unit Price", .45), ("Lump Sum", .27), ("Design-Build", .18), ("CM/GC", .10)]),
                             pm=random.choice(PMS), state=random.choice(c[5]), start=start, dur=dur,
                             finish=month_add(start, dur) - timedelta(days=1), value=value, margin=margin, cpi=cpi, spi=spi))


def curve(t, comp):
    """planned cumulative share of work at fraction t of duration (smooth S curve)."""
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t) * 0.6 + t * 0.4


def season_weight(m, winter):
    return {1: winter, 2: winter, 3: (winter + 1) / 2, 4: 0.9, 5: 1.1, 6: 1.2, 7: 1.22, 8: 1.22, 9: 1.15, 10: 1.05, 11: (winter + .8) / 2, 12: winter}[m]


def shares(p, nmonths):
    """season-weighted S-curve increments over nmonths, summing to 1."""
    w = []
    for i in range(nmonths):
        m = month_add(p["start"], i)
        inc = curve((i + 1) / nmonths, 0) - curve(i / nmonths, 0)
        w.append(inc * season_weight(m.month, COMP[p["company"]][4]))
    s = sum(w)
    return [x / s for x in w]


COSTCODES = [(1, "Labor", "Self-performed", 0.24), (2, "Materials", "Materials", 0.36), (3, "Equipment", "Self-performed", 0.15),
             (4, "Subcontract", "Subcontracted", 0.19), (5, "Field Overhead", "Indirect", 0.06)]
write("cost_code.csv", ["Cost Code Key", "Cost Type", "Cost Category"], [[c[0], c[1], c[2]] for c in COSTCODES])

CRAFTS = [(1, "Equipment Operator", "Heavy Equipment", 78.50), (2, "Paving Crew", "Paving", 66.25), (3, "Laborer", "General", 52.75),
          (4, "Truck Driver", "Hauling", 58.00), (5, "Carpenter and Concrete", "Structures", 69.40), (6, "Foreman", "Supervision", 92.00),
          (7, "Plant Operator", "Materials", 64.80), (8, "Engineer and QC", "Technical", 88.50)]
CRAFT_MIX = [0.21, 0.19, 0.23, 0.13, 0.08, 0.07, 0.04, 0.05]
write("craft.csv", ["Craft Key", "Craft", "Craft Group", "Burdened Hourly Rate"], [[c[0], c[1], c[2], f"{c[3]:.2f}"] for c in CRAFTS])

progress, cost, hours, cos = [], [], [], []
work_hours_pm = {}   # (company, project, month) -> hours
co_no = 0
for p in projects:
    bac0 = p["value"] * (1 - p["margin"])
    plan = shares(p, p["dur"])
    act_dur = max(3, round(p["dur"] / p["spi"] + random.choice([-1, 0, 0, 0, 1])))
    actual = shares(p, act_dur)
    approved_rev, approved_cost = 0.0, 0.0
    cum_ev = cum_ac = cum_rev = cum_bill = 0.0
    last = month_add(p["start"], max(p["dur"], act_dur) - 1)
    # change orders
    events = {}
    for _ in range(pick([(0, .18), (1, .24), (2, .24), (3, .18), (5, .16)])):
        off = random.randrange(1, max(2, act_dur))
        events.setdefault(off, []).append(round(p["value"] * random.uniform(-0.006, 0.032) / 500) * 500)
    drift = random.gauss(0, 0.0016)
    n = 0
    m = p["start"]
    while m <= last and m <= AS_OF:
        for amt in events.get(n, []):
            co_no += 1
            day = m + timedelta(days=random.randrange(0, 27))
            age = (AS_OF - day).days
            status = pick([("Approved", .78), ("Pending", .15), ("Rejected", .07)]) if age < 150 else pick([("Approved", .88), ("Pending", .03), ("Rejected", .09)])
            reason = pick([("Owner Scope Change", .38), ("Differing Site Conditions", .24), ("Design Revision", .18), ("Quantity Overrun", .14), ("Weather and Delay", .06)])
            cos.append([f"CO-{co_no:05d}", day.isoformat(), p["company"], p["key"], status, reason, amt, round(amt * (1 - p["margin"] * random.uniform(.5, 1.2)))])
            if status == "Approved":
                approved_rev += amt
                approved_cost += cos[-1][7]
        bac = bac0 + approved_cost
        rev_total = p["value"] + approved_rev
        pv = bac * plan[n] if n < len(plan) else 0.0
        ev = bac * actual[n] * random.uniform(0.93, 1.07) if n < len(actual) else 0.0
        ev = min(ev, max(0.0, bac - cum_ev))
        if n == act_dur - 1:
            ev = max(0.0, bac - cum_ev)
        pace = p["cpi"] - drift * n
        ac_total = 0.0
        for cc, cname, _, mix in COSTCODES:
            bias = {1: 0.975, 2: 1.0, 3: 0.99, 4: 1.012, 5: 0.985}[cc]
            ev_cc = ev * mix * random.uniform(0.96, 1.04)
            ac_cc = ev_cc / (pace * bias + random.gauss(0.008, 0.028))
            if ev > 0:
                cost.append([m.isoformat(), p["company"], p["key"], cc, round(ev_cc, 2), round(ac_cc, 2)])
                ac_total += ac_cc
        # rescale so cost-type earned values add to the month's earned value exactly
        if ev > 0:
            rows = cost[-5:]
            diff = round(ev - sum(r[4] for r in rows), 2)
            rows[1][4] = round(rows[1][4] + diff, 2)
        cum_ev += ev
        cum_ac += ac_total
        cpi_td = cum_ev / cum_ac if cum_ac else p["cpi"]
        pct = cum_ev / bac if bac else 0
        # forecast cost at completion trusts actual performance more as the job advances
        eac = cum_ac + (bac - cum_ev) / (1 + (cpi_td - 1) * (0.35 + 0.5 * pct))
        rev_cum_target = rev_total * pct
        rev = rev_cum_target - cum_rev
        cum_rev = rev_cum_target
        bill_target = cum_rev * (1 + random.gauss(0.012, 0.045))
        billed = max(0.0, bill_target - cum_bill)
        cum_bill += billed
        progress.append([m.isoformat(), p["company"], p["key"], round(pv, 2), round(rev, 2), round(billed, 2), round(eac, 2), round(rev_total, 2)])
        # labor hours follow labor cost
        lab = sum(r[5] for r in cost[-5:] if r[3] == 1) if ev > 0 else 0
        total_h = lab / 66.0
        for (ck, _, _, rate), mix in zip(CRAFTS, CRAFT_MIX):
            h = total_h * mix * random.uniform(0.88, 1.12)
            if h < 8:
                continue
            ot_rate = {5: .13, 6: .17, 7: .19, 8: .18, 9: .16, 10: .12}.get(m.month, .06) * random.uniform(.7, 1.35)
            heads = max(1, round(h / (158 + 25 * ot_rate)))
            hours.append([m.isoformat(), p["company"], p["key"], ck, round(h, 1), round(h * ot_rate, 1), heads])
        work_hours_pm[(p["company"], p["key"], m)] = total_h
        n += 1
        m = month_add(m, 1)
    p["last_month"] = month_add(m, -1) if n else None
    p["done"] = cum_ev >= bac0 * 0.995 and p["last_month"] is not None and p["last_month"] < date(2026, 11, 1)
    if p["start"] > AS_OF:
        p["status"] = "Not Started"
    elif p["done"]:
        p["status"] = "Completed"
    else:
        p["status"] = "On Hold" if random.random() < 0.035 else "Active"

write("project.csv", ["Project Key", "Company Key", "Project Number", "Project Name", "Market Sector", "Owner Type", "Contract Type",
                      "Project Manager", "State", "Project Status", "Start Date", "Planned Finish", "Original Contract Value", "Original Margin Pct"],
      [[p["key"], p["company"], p["number"], p["name"], p["sector"], p["owner"], p["contract"], p["pm"], p["state"], p["status"],
        p["start"].isoformat(), p["finish"].isoformat(), p["value"], p["margin"]] for p in projects])
write("fact_progress.csv", ["Month Date", "Company Key", "Project Key", "Planned Value", "Revenue Earned", "Billed Amount", "Forecast Cost At Completion", "Forecast Revenue At Completion"], progress)
write("fact_cost.csv", ["Month Date", "Company Key", "Project Key", "Cost Code Key", "Earned Value", "Actual Cost"], cost)
write("fact_hours.csv", ["Month Date", "Company Key", "Project Key", "Craft Key", "Hours Worked", "Overtime Hours", "Headcount"], hours)
write("fact_change_order.csv", ["Change Order Number", "Submitted Date", "Company Key", "Project Key", "Change Order Status", "Change Reason", "Revenue Amount", "Cost Amount"], cos)

# ---------------- safety ----------------
# key, type, class, recordable, DART, lost time, events per 200,000 hours in 2024, sort
ETYPES = [(1, "Safety Observation", "Leading Indicator", 0, 0, 0, 120.0), (2, "Near Miss", "Leading Indicator", 0, 0, 0, 24.0),
          (3, "First Aid", "Non-Recordable", 0, 0, 0, 6.5), (4, "Property Damage", "Non-Recordable", 0, 0, 0, 3.4),
          (5, "Medical Treatment", "Recordable", 1, 0, 0, 0.85), (6, "Restricted Duty", "Recordable", 1, 1, 0, 0.52),
          (7, "Lost Time", "Recordable", 1, 1, 1, 0.36)]
write("event_type.csv", ["Event Type Key", "Event Type", "Event Class", "Is Recordable", "Is DART", "Is Lost Time"], [[e[0], e[1], e[2], e[3], e[4], e[5]] for e in ETYPES])
CAUSES = [("Struck By", .24), ("Slip, Trip or Fall", .22), ("Caught In or Between", .10), ("Vehicle or Equipment", .21), ("Heat or Cold Stress", .08), ("Strain or Overexertion", .15)]


def poisson(lam):
    if lam > 30:
        return max(0, round(random.gauss(lam, math.sqrt(lam))))
    L, k, pr = math.exp(-lam), 0, 1.0
    while True:
        pr *= random.random()
        if pr <= L:
            return k
        k += 1


def rand_day(m):
    nxt = month_add(m, 1)
    days = [m + timedelta(days=i) for i in range((nxt - m).days) if (m + timedelta(days=i)).isoweekday() <= 5]
    return random.choice(days)


events = []
ev_no = 0
for (comp, pkey, m), h in work_hours_pm.items():
    yr = m.year - 2024      # relative to 2024
    for e in ETYPES:
        trend = (1 + 0.14 * yr) if e[0] <= 2 else (1 - 0.13 * yr)       # more reporting, fewer injuries
        seas = 1.25 if (e[0] >= 3 and m.month in (7, 8)) else 1.0
        cf = {1: 1.0, 2: 1.08, 3: .94, 4: .88, 5: 1.12, 6: .97, 7: .75}[comp]
        for _ in range(poisson(h / 200000 * e[6] * trend * seas * (cf if e[0] >= 3 else 1))):
            ev_no += 1
            lost = random.choice([2, 3, 4, 5, 8, 12, 21]) if e[5] else 0
            restr = random.choice([2, 3, 5, 7, 10, 14]) if e[0] == 6 else 0
            events.append([f"SE-{ev_no:06d}", rand_day(m).isoformat(), comp, pkey, e[0], pick(CAUSES), lost, restr])
write("fact_safety_event.csv", ["Event Number", "Event Date", "Company Key", "Project Key", "Event Type Key", "Incident Cause", "Days Away", "Days Restricted"], events)

# ---------------- quality ----------------
TESTS = [(1, "Asphalt Density", "Asphalt", .955), (2, "Asphalt Content", "Asphalt", .96), (3, "Gradation", "Aggregate", .95),
         (4, "Soil Compaction", "Soils", .94), (5, "Concrete Compressive Strength", "Concrete", .975), (6, "Pavement Smoothness", "Asphalt", .93),
         (7, "Slump and Air", "Concrete", .96)]
write("test_type.csv", ["Test Type Key", "Test Type", "Material Family", "Target Pass Rate"], [list(t) for t in TESTS])
qrows = []
ncrs = []
ncr_no = 0
qf = {p["key"]: random.gauss(0, 0.014) for p in projects}
for (comp, pkey, m), h in work_hours_pm.items():
    nt = max(0, round(h / 420 * random.uniform(.7, 1.3)))
    for t in random.sample(TESTS, k=min(len(TESTS), 4)):
        taken = round(nt * random.uniform(.6, 1.4) / 2)
        if taken < 1:
            continue
        rate = min(.998, max(.80, t[3] + qf[pkey] + (m.year - 2025) * 0.006 + random.gauss(0.004, .012)))
        passed = sum(1 for _ in range(taken) if random.random() < rate)
        qrows.append([rand_day(m).isoformat(), comp, pkey, t[0], taken, passed])
    for _ in range(poisson(h / 6200 * (1 - 0.1 * (m.year - 2025)) * (1 - 12 * qf[pkey] if qf[pkey] < 0 else 1 / (1 + 25 * qf[pkey])))):
        ncr_no += 1
        opened = rand_day(m)
        sev = pick([("Minor", .64), ("Major", .30), ("Critical", .06)])
        life = max(1, round(random.expovariate(1 / {"Minor": 14, "Major": 31, "Critical": 55}[sev])))
        closed = opened + timedelta(days=life)
        rework = {"Minor": random.uniform(300, 4500), "Major": random.uniform(4000, 32000), "Critical": random.uniform(25000, 140000)}[sev]
        cat = pick([("Compaction", .22), ("Mix Temperature", .15), ("Grade and Alignment", .20), ("Concrete Defect", .14), ("Smoothness", .12), ("Documentation", .17)])
        ncrs.append([f"NCR-{ncr_no:05d}", opened.isoformat(), closed.isoformat() if closed <= AS_OF else "", comp, pkey, cat, sev, round(rework, 2)])
write("fact_quality_test.csv", ["Test Date", "Company Key", "Project Key", "Test Type Key", "Tests Taken", "Tests Passed"], qrows)
write("fact_ncr.csv", ["NCR Number", "Opened Date", "Closed Date", "Company Key", "Project Key", "NCR Category", "Severity", "Rework Cost"], ncrs)

# ---------------- equipment ----------------
CLASSES = [("Asphalt Paver", 285, 11), ("Compaction Roller", 190, 6), ("Cold Mill", 340, 24), ("Excavator", 175, 8),
           ("Wheel Loader", 165, 7), ("Haul Truck", 120, 9), ("Motor Grader", 180, 6)]
equip, usage = [], []
ek = 0
for c in COMPANIES[:6]:
    for _ in range(round(150 * c[3]) + 4):
        ek += 1
        cl = random.choices(CLASSES, weights=[2, 3, 1, 3, 3, 4, 1])[0]
        year = random.randint(2013, 2024)
        own = pick([("Owned", .72), ("Leased", .18), ("Rented", .10)])
        equip.append([ek, c[0], f"{cl[0].split()[-1][:3].upper()}-{ek:04d}", cl[0], own, year])
        base_u = random.uniform(.52, .80)
        for m in MONTHS:
            avail = round(210 * season_weight(m.month, max(c[4], .35)) * random.uniform(.92, 1.08), 1)
            down_p = max(.01, random.gauss(.045 + (2025 - year) * .0045, .018))
            down = round(avail * down_p, 1)
            oper = round((avail - down) * min(.95, max(.25, base_u + random.gauss(0, .06))), 1)
            idle = round(max(0, avail - down - oper), 1)
            maint = round(down * cl[1] * random.uniform(.8, 1.9) + 600, 2)
            fuel = round(oper * cl[2] * random.uniform(.85, 1.15), 1)
            usage.append([m.isoformat(), c[0], ek, avail, oper, idle, down, maint, fuel])
write("equipment.csv", ["Equipment Key", "Company Key", "Asset Number", "Equipment Class", "Ownership", "Model Year"], equip)
write("fact_equipment.csv", ["Month Date", "Company Key", "Equipment Key", "Available Hours", "Operating Hours", "Idle Hours", "Downtime Hours", "Maintenance Cost", "Fuel Gallons"], usage)

# ---------------- plants and materials ----------------
MATERIALS = [(1, "Hot Mix Asphalt Surface", "Asphalt Mix"), (2, "Hot Mix Asphalt Base", "Asphalt Mix"), (3, "Warm Mix Asphalt", "Asphalt Mix"),
             (4, "Asphalt Emulsion", "Liquid Asphalt"), (5, "Crushed Stone", "Aggregate"), (6, "Sand and Gravel", "Aggregate")]
write("material.csv", ["Material Key", "Material", "Material Group"], [list(x) for x in MATERIALS])
plants = []
plk = 0
for c in COMPANIES:
    kinds = ["Asphalt Plant", "Asphalt Plant", "Aggregate Site"] if c[0] != 7 else ["Emulsion Terminal"] * 3
    if c[0] in (1, 2, 3):
        kinds += ["Asphalt Plant"]
    for i, kind in enumerate(kinds):
        plk += 1
        plants.append((plk, c[0], f"{random.choice(PLACES)} {kind.split()[-1]} {plk:02d}", kind, random.choice(c[5])))
write("plant.csv", ["Plant Key", "Company Key", "Plant", "Plant Type", "State"], [list(x) for x in plants])
prod = []
workdays = [START + timedelta(days=i) for i in range((AS_OF - START).days + 1) if (START + timedelta(days=i)).isoweekday() <= 5]
for pl in plants:
    mats = {"Asphalt Plant": [(1, 520), (2, 380), (3, 190)], "Aggregate Site": [(5, 1300), (6, 700)], "Emulsion Terminal": [(4, 240)]}[pl[3]]
    eff = random.uniform(.91, 1.04)
    rap = random.uniform(.17, .29)
    winter = max(COMP[pl[1]][4], .08)
    for wk, d in enumerate(workdays):
        if d.isoweekday() != 3:      # one weekly record per plant and material, dated Wednesday
            continue
        sw = season_weight(d.month, winter)
        for mk, base in mats:
            planned = round(base * 5 * sw * random.uniform(.9, 1.1))
            made = round(planned * min(1.15, max(.6, random.gauss(eff + (d.year - 2025) * .008, .075))))
            sched = round(45 * min(1.1, sw + .1), 1)
            run = round(sched * min(.99, max(.55, random.gauss(.86, .06))), 1)
            rapt = round(made * max(0, rap + (d.year - 2024) * .017 + random.gauss(0, .018))) if mk <= 3 else 0
            reject = round(made * max(0, random.gauss(.011, .005))) if mk <= 4 else 0
            price = {1: 94, 2: 83, 3: 97, 4: 640, 5: 17, 6: 13}[mk] * (1 + .028 * (d.year - 2024))
            cst = price * random.uniform(.74, .83)
            prod.append([d.isoformat(), pl[1], pl[0], mk, planned, made, rapt, reject, sched, run, round(made * price, 2), round(made * cst, 2)])
write("fact_production.csv", ["Production Date", "Company Key", "Plant Key", "Material Key", "Planned Tons", "Produced Tons", "RAP Tons", "Rejected Tons", "Scheduled Hours", "Run Hours", "Material Sales", "Material Cost"], prod)

# ---------------- security mapping (invented addresses) ----------------
access = [["pm.northeast@example.com", 1], ["pm.southeast@example.com", 2], ["pm.midwest@example.com", 3], ["pm.california@example.com", 4],
          ["pm.mountain@example.com", 5], ["pm.alaska@example.com", 6], ["pm.solutions@example.com", 7],
          ["vp.east@example.com", 1], ["vp.east@example.com", 2]]
write("user_access.csv", ["User Email", "Company Key"], access)

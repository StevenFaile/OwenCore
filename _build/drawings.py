"""Drawing measures of OwenCore (see story.py for how they work)."""
import os
from story import draw, card, txt, mono, esc, HEAD, M, md, C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda x, y, lines, size=17, fill="@MUTED@", lh=24, weight=400: "".join(txt(x, y + i * lh, t, size, fill, weight) for i, t in enumerate(lines))
EVID = lambda group, item, col: "{{LOOKUPVALUE ( 'Evidence'[%s], 'Evidence'[Check Group], \"%s\", 'Evidence'[Item], \"%s\" )}}" % (col, group, item)


def chip(x, y, w, h, label, fill="@Y@", ink="@BG@", size=17, weight=700):
    return card(x, y, w, h, fill, fill, h // 2) + txt(x + w // 2, y + h // 2 + size // 3, label, size, ink, weight, "middle")


def title(name, kicker, headline, sub, alt):
    """Page title: small kicker, big headline, one sentence under it. sub may be live."""
    draw(name, 1500, 132, "".join([
        txt(2, 22, kicker, 17, "@Y@", 700, extra="letter-spacing='3'"),
        txt(-2, 84, headline, 62, "@INK@", 700, extra=HEAD),
        txt(2, 122, sub, 22, "@MUTED@"),
    ]), f"Page title drawing: {headline}", alt)


# ---------------------------------------------------------------- cover
draw("Draw cover headline", 940, 430, "".join([
    txt(2, 30, "SENIOR POWER BI DEVELOPER  |  A CONCEPT BY STEVEN FAILE", 19, "@Y@", 700, extra="letter-spacing='3'"),
    txt(-4, 190, "BI, built", 144, "@INK@", 700, extra=HEAD),
    txt(-4, 340, "like <tspan fill='@Y@'>software.</tspan>", 144, "@INK@", 700, extra=HEAD),
    txt(2, 414, "A tested, secured and documented model, shown on a fictional OwenCore portfolio.", 25, "@MUTED@"),
]), "Cover headline, drawn: BI, built like software.", "Headline: BI, built like software. A tested, secured and documented model, shown on a fictional OwenCore portfolio.")

PILLARS = [
    ("01", "Model tables", "{{[Fact Tables]}} + {{[Dimension Tables]}}", "fact and dimension tables", ["Star schema, {{[Measure Count]}} measures,", "no calculated columns."]),
    ("02", "Time views", "{{[Time Views]}} views", "from one definition", ["One shared rule adds year to date,", "prior year and more to any measure."]),
    ("03", "Access rules", "{{[Security Roles]}} roles", "row level and object level", ["A fixed region, a hidden pay rate", "and a sign-in mapping. Two tested."]),
    ("04", "Reconciliation", "17 of 17", "figures match the source files", ["Reproduced from the raw files in", "plain Python, not from the report."]),
    ("05", "Descriptions", "{{IF ( [Undescribed Objects] = 0, \"0\", FORMAT ( [Undescribed Objects], \"#,0\" ) )}}", "objects without a description", ["Every table, column and measure has", "a description and a lineage line."]),
    ("06", "Query speed", "{{FORMAT ( [Median Query ms], \"#,0\" )}} ms", "median of {{[Queries Timed]}} timed queries", ["Slowest query {{FORMAT ( [Slowest Query ms], \"#,0\" )}} ms,", "timed against the loaded model."]),
]
for i, (n, ttl, big, small, note) in enumerate(PILLARS, 1):
    draw(f"Draw pillar {i}", 289, 300, "".join([
        card(0, 0, 289, 300),
        txt(26, 56, n, 20, "@Y@", 700, extra="letter-spacing='2'"),
        txt(26, 94, ttl, 25, "@INK@", 700),
        txt(26, 168, big, 50, "@Y@", 700, extra=HEAD),
        txt(26, 200, small, 16, "@INK@"),
        L(26, 244, note, 15, "@MUTED@", 21),
    ]), f"Pillar {i}: {ttl}.", f"Pillar {i}: {ttl}.")

# ---------------------------------------------------------------- the example
title("Draw title example", "RISK", "Which jobs are behind, and why",
      "{{[Executive Headline Text]}}", "Page title: Which jobs are behind, and why, with the live headline for the selection.")
draw("Draw example stats", 560, 770, "".join([
    card(0, 0, 560, 770),
    txt(34, 62, "OPEN JOBS AT RISK", 17, "@Y@", 700, extra="letter-spacing='3'"),
    txt(34, 200, "{{[Projects At Risk]}}", 170, "#FF6B5E", 700, extra=HEAD),
    txt(34, 276, "{{[Risk Note Text]}}", 21, "@INK@"),
    txt(34, 300, "Open means not completed. At risk: CPI below 0.95 or SPI below 0.90.", 15, "@MUTED@"),
    txt(34, 330, "LOWEST CPI JOB", 14, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(34, 354, "{{[Weakest Job Text]}}", 17, "@Y@", 700),
    txt(34, 380, "{{[Weakest Job CPI]}}", 16, "@INK@"),
    "<line x1='34' y1='404' x2='526' y2='404' stroke='@LINE@' stroke-width='1'/>",
    txt(34, 436, "CONTRACT REVENUE", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(34, 498, "{{FORMAT ( [Revenue] / 1000000, \"$#,##0.0\" )}}M", 66, "@INK@", 700, extra=HEAD),
    txt(34, 530, "{{[Revenue Delta Text]}}", 19, "@MUTED@"),
    txt(34, 574, "GROSS MARGIN", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(34, 634, "{{FORMAT ( [Gross Margin %], \"0.0%\" )}}", 66, "@INK@", 700, extra=HEAD),
    txt(34, 666, "{{[Margin Delta Text]}}", 19, "@MUTED@"),
    "<line x1='34' y1='698' x2='526' y2='698' stroke='@LINE@' stroke-width='1'/>",
    txt(34, 724, "Backlog {{[Backlog Note Text]}}", 19, "@INK@"),
    txt(34, 752, "{{FORMAT ( [Backlog] / 1000000, \"$#,##0.0\" )}}M still to earn, at rolling 12-month pace", 15, "@MUTED@"),
]), "Left panel of the example page: open jobs at risk, contract revenue, gross margin and backlog for the selection.",
    "Open jobs at risk, contract revenue, gross margin and backlog for the current selection.")

# ---------------------------------------------------------------- Model health: three gauges and the load strip
def gauge(name, label, vars_, lines, alt, desc, colour="@Y@"):
    """A ring gauge. The filled share is the measure; a full ring is the 100% target."""
    body = "".join([
        card(0, 0, 592, 230),
        txt(28, 46, label, 15, "@Y@", 700, extra="letter-spacing='2'"),
        "<circle cx='112' cy='146' r='70' fill='none' stroke='@LINE@' stroke-width='16'/>",
        "<circle cx='112' cy='146' r='70' fill='none' stroke='" + colour + "' stroke-width='16' stroke-dasharray='{{FORMAT ( _pct * 440, \"0.0\" )}} 440' transform='rotate(-90 112 146)'/>",
        txt(112, 154, "{{FORMAT ( _pct, \"0%\" )}}", 30, "@INK@", 700, anchor="middle", extra=HEAD),
        txt(230, 112, lines[0], 24, "@INK@", 700),
        txt(230, 144, lines[1], 17, "@INK@"),
        txt(230, 172, lines[2], 15, "@MUTED@"),
        txt(230, 200, lines[3], 15, "@MUTED@"),
    ])
    draw(name, 592, 230, body, desc, alt, vars_=vars_)

gauge("Draw gauge checks", "TESTS PASSED", "VAR _pct = DIVIDE ( [Checks Passed], [Checks Run] )",
      ["{{[Checks Passed]}} of {{[Checks Run]}} figures", "match the source files.", "Target 100%. A full ring means every check passed.", "Each figure is rebuilt outside the report."],
      "Gauge: share of reconciliation tests passed, with the 100% target.",
      "Ring gauge of reconciliation tests passed, from the Evidence table. The full ring is the 100% target.")
gauge("Draw gauge docs", "DOCUMENTED", "VAR _pct = 1 - DIVIDE ( [Undescribed Objects], [Model Objects] )",
      ["{{FORMAT ( [Model Objects] - [Undescribed Objects], \"#,0\" )}} of {{FORMAT ( [Model Objects], \"#,0\" )}} objects", "have a description.", "Target 100%. Undescribed objects: {{[Undescribed Objects]}}.", "Tables, columns, measures, relationships and roles."],
      "Gauge: share of model objects with a description, with the 100% target.",
      "Ring gauge of model objects with a description, from the Data Dictionary. The full ring is the 100% target.")
gauge("Draw gauge roles", "SECURITY ROLES TESTED", "VAR _pct = DIVIDE ( [Roles Tested By Query], [Security Roles] )",
      ["{{[Roles Tested By Query]}} of {{[Security Roles]}} roles", "tested with a real query.", "Target 100%. Real sign-ins would close the gap.", "Company Manager: checked by logic only."],
      "Gauge: share of security roles tested with a real query, with the 100% target.",
      "Ring gauge of security roles tested by a real query, from the Evidence table. The full ring is the 100% target.")

def load_strip(name, w, h, alt, desc):
    """Rows in each fact table in the loaded model, with the data-through date."""
    facts = [("Progress", "fct_Progress"), ("Cost", "fct_Cost"), ("Timesheet", "fct_Timesheet"), ("Change orders", "fct_Change Order"),
             ("Safety events", "fct_Safety Event"), ("Quality tests", "fct_Quality Test"), ("Nonconformance", "fct_Nonconformance"),
             ("Equipment hours", "fct_Equipment Usage"), ("Plant production", "fct_Plant Production")]
    cw = (w - 56) / len(facts)
    cells = []
    for i, (label, table) in enumerate(facts):
        x = round(28 + i * cw)
        cells.append(txt(x, 70, label, 13, "@MUTED@", 700, extra="letter-spacing='1'"))
        cells.append(txt(x, 104, "{{FORMAT ( COUNTROWS ( '%s' ), \"#,0\" )}}" % table, 30, "@INK@", 700, extra=HEAD))
    body = "".join([card(0, 0, w, h),
                    txt(28, 38, "ROWS LOADED INTO EACH FACT TABLE", 14, "@Y@", 700, extra="letter-spacing='2'"),
                    txt(w - 28, 38, "Data through {{[Data Through Text]}}. {{[Refreshed Text]}}. {{[Build Stamp Text]}}", 14, "@MUTED@", anchor="end")] + cells)
    draw(name, w, h, body, desc, alt)

load_strip("Draw load strip", 1808, 124, "Strip: rows loaded in each of the nine fact tables.",
           "Row count of each fact table in the loaded model, with the data-through date. Counted before any page filter.")

# ---------------------------------------------------------------- job detail (drill through)
title("Draw title job", "JOB DETAIL  |  OPENED FROM RISK", "{{[Job Title Text]}}", "{{[Job Subtitle Text]}}",
      "Page title: the name of the job you drilled into, with its company, sector, state, status and manager.")
Z = lambda m, f: "{{FORMAT ( COALESCE ( [%s], 0 ), \"%s\" )}}" % (m, f)
HEALTH = "{{IF ( [Project Health Text] = \"At risk\", \"#FF6B5E\", \"#EFEAE1\" )}}"
draw("Draw job stats", 560, 770, "".join([
    card(0, 0, 560, 770),
    txt(34, 62, "COST AND SCHEDULE TO DATE", 17, "@Y@", 700, extra="letter-spacing='3'"),
    txt(32, 150, "{{[Project Health Text]}}", 78, HEALTH, 700, extra=HEAD),
    txt(34, 186, "At risk: CPI below 0.95 or SPI below 0.90.", 14, "@MUTED@"),
    txt(34, 206, "Watch: CPI below 0.98 or SPI below 0.95.", 14, "@MUTED@"),
    "<line x1='34' y1='222' x2='526' y2='222' stroke='@LINE@' stroke-width='1'/>",
    txt(34, 250, "COST (CPI)", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(32, 330, "{{FORMAT ( [CPI To Date], \"0.00\" )}}", 84, "@INK@", 700, extra=HEAD),
    txt(300, 250, "SCHEDULE (SPI)", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(298, 330, "{{FORMAT ( [SPI To Date], \"0.00\" )}}", 84, "@INK@", 700, extra=HEAD),
    "<line x1='34' y1='372' x2='526' y2='372' stroke='@LINE@' stroke-width='1'/>",
    txt(34, 410, "FORECAST MARGIN", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(32, 476, "{{FORMAT ( [Forecast Margin %], \"0.0%\" )}}", 66, "@INK@", 700, extra=HEAD),
    txt(34, 508, "Margin at award {{FORMAT ( [Original Margin %], \"0.0%\" )}}. Change since: {{FORMAT ( [Margin Fade], \"+0.0 \\p\\t\\s;-0.0 \\p\\t\\s;0.0 \\p\\t\\s\" )}}", 19, "@MUTED@"),
    "<line x1='34' y1='544' x2='526' y2='544' stroke='@LINE@' stroke-width='1'/>",
    txt(34, 582, "FORECAST CONTRACT VALUE", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
    txt(32, 648, "{{FORMAT ( [Forecast Revenue At Completion] / 1000000, \"$#,##0.0\" )}}M", 66, "@INK@", 700, extra=HEAD),
    txt(34, 680, "Revenue earned to date {{FORMAT ( [Revenue To Date] / 1000000, \"$#,##0.0\" )}}M", 19, "@MUTED@"),
    txt(34, 730, "Pending change orders {{FORMAT ( COALESCE ( [Pending Change Orders], 0 ) / 1000, \"$#,0\" )}}K", 19, "@INK@"),
]), "Left panel of the job detail page: health, CPI, SPI, forecast margin and forecast contract value for the chosen job.",
    "Health, cost performance, schedule performance, forecast margin and forecast contract value of the job.")


def col(x, head, big, big_label, rows_):
    out = [txt(x, 62, head, 17, "@Y@", 700, extra="letter-spacing='3'"), txt(x - 2, 168, big, 96, "@INK@", 700, extra=HEAD), txt(x, 212, big_label, 17, "@MUTED@")]
    for i, (num, lab) in enumerate(rows_):
        y = 262 + i * 30
        out += [txt(x, y, num, 26, "@Y@", 700, extra=HEAD), txt(x + 120, y, lab, 17, "@INK@")]
    return out


draw("Draw job counts", 1214, 372, "".join([
    card(0, 0, 1214, 372),
    *col(34, "CHANGE ORDERS", Z("Change Order Count", "#,0"), "submitted in the selection",
         [("{{FORMAT ( COALESCE ( [Approved Change Orders], 0 ) / 1000, \"$#,0\" )}}K", "approved"), ("{{FORMAT ( COALESCE ( [Pending Change Orders], 0 ) / 1000, \"$#,0\" )}}K", "pending")]),
    "<line x1='414' y1='40' x2='414' y2='332' stroke='@LINE@' stroke-width='1'/>",
    *col(448, "SAFETY, ALL YEARS", Z("Safety Events", "#,0"), "events in the selection",
         [(Z("Recordable Incidents", "#,0"), "recordable"), (Z("Near Misses", "#,0"), "near misses"), (Z("Other Safety Events", "#,0"), "other, not recordable")]),
    "<line x1='830' y1='40' x2='830' y2='332' stroke='@LINE@' stroke-width='1'/>",
    *col(864, "QUALITY", Z("Tests Taken", "#,0"), "tests in the selection",
         [("{{FORMAT ( [Pass Rate], \"0.0%\" )}}", "passed"), (Z("NCRs Opened", "#,0"), "NCRs opened")]),
    txt(34, 352, "Counts for this job. Filters from Risk: {{[Selection Text]}}", 14, "@MUTED@"),
]), "Counts for the chosen job from three other fact tables: change orders, safety events and quality tests.",
    "Change orders, safety events and quality tests for the job, taken from three separate fact tables.")

# ---------------------------------------------------------------- model
draw("Draw model title", 1500, 132, "".join([
    txt(-2, 84, "Every number comes from one model.", 62, "@INK@", 700, extra=HEAD),
    txt(2, 122, "Every number on the other pages comes from this one model. {{[Fact Tables]}} fact tables, {{[Dimension Tables]}} dimensions.", 22, "@MUTED@"),
]), "Page title drawing: Every number comes from one model.", "Page title: Every number comes from one model.")

TOP = [("fct_Progress", None), ("fct_Cost", "dim_Cost Code"), ("fct_Timesheet", "dim_Craft"), ("fct_Change Order", None), ("fct_Safety Event", "dim_Event Type")]
BOT = [("fct_Quality Test", ["dim_Test Type"]), ("fct_Nonconformance", []), ("fct_Equipment Usage", ["dim_Equipment"]), ("fct_Plant Production", ["dim_Plant", "dim_Material"])]
parts = [card(0, 0, 1124, 770),
         txt(32, 50, "Star schema", 26, "@INK@", 700), txt(262, 50, "Row counts are read live from the model.", 17, "@MUTED@")]
FW, FH, GAP = 196, 80, 20


def rows(t):
    return "{{FORMAT ( [Rows %s], \"#,0\" )}} rows" % t


def fact(x, y, name, extra=""):
    return (card(x, y, FW, FH, "@SURF2@", "@LINE@", 12) + f"<rect x='{x}' y='{y + 14}' width='5' height='{FH - 28}' fill='@Y@'/>"
            + txt(x + 20, y + 34, {"Equipment Usage": "Equipment use", "Plant Production": "Plant output"}.get(name.replace("fct_", ""), name.replace("fct_", "")), 19, "@INK@", 700) + txt(x + 20, y + 60, rows(name), 15, "@MUTED@") + extra)


def dim(x, y, w, name):
    return card(x, y, w, 40, "none", "@DIM@", 20) + txt(x + w // 2, y + 26, name.replace("dim_", ""), 16, "@INK@", 400, "middle")


for i, (f, d) in enumerate(TOP):
    x = 32 + i * (FW + GAP)
    parts += [f"<line x1='{x + FW // 2}' y1='256' x2='{x + FW // 2}' y2='314' stroke='@DIM@' stroke-width='2'/>", fact(x, 176, f)]
    if d:
        parts += [f"<line x1='{x + FW // 2}' y1='136' x2='{x + FW // 2}' y2='176' stroke='@DIM@' stroke-width='2'/>", dim(x, 96, FW, d)]
x0 = 32 + (1060 - (4 * FW + 3 * GAP)) // 2
for i, (f, ds) in enumerate(BOT):
    x = x0 + i * (FW + GAP)
    parts += [f"<line x1='{x + FW // 2}' y1='410' x2='{x + FW // 2}' y2='466' stroke='@DIM@' stroke-width='2'/>"]
    extra = (f"<rect x='{x + FW // 2 - 42}' y='{466 + FH + 10}' width='84' height='20' rx='10' fill='none' stroke='@BLUE@' stroke-dasharray='4 3'/>"
             + txt(x + FW // 2, 466 + FH + 25, "2nd date", 13, "@BLUE@", 400, "middle")) if f == "fct_Nonconformance" else ""
    parts.append(fact(x, 466, f, extra))
    if len(ds) == 1:
        parts += [f"<line x1='{x + FW // 2}' y1='546' x2='{x + FW // 2}' y2='586' stroke='@DIM@' stroke-width='2'/>", dim(x, 586, FW, ds[0])]
    elif len(ds) == 2:
        for j, dn in enumerate(ds):
            dx = x + 3 + j * 101
            parts += [f"<line x1='{dx + 45}' y1='546' x2='{dx + 47}' y2='586' stroke='@DIM@' stroke-width='2'/>", dim(dx, 586, 90, dn)]
bx = 32
parts.append(card(32, 314, 1060, 96, "@SURF@", "@Y@", 20, "stroke-opacity='0.55'"))
for i, (dn, w) in enumerate([("dim_Date", 330), ("dim_Company", 330), ("dim_Project", 330)]):
    cx = 52 + i * 346
    parts += [card(cx, 326, w - 20, 52, "@Y@", "@Y@", 26), txt(cx + 26, 358, dn.replace("dim_", ""), 22, "@BG@", 700),
              txt(cx + w - 46, 358, "{{FORMAT ( [Rows %s], \"#,0\" )}}" % dn, 16, "@BG@", 400, "end")]
parts.append(txt(562, 398, "Date and Company filter all nine facts. Project filters seven.", 15, "@MUTED@", 400, "middle"))
parts += [
    "<line x1='32' y1='652' x2='1092' y2='652' stroke='@LINE@' stroke-width='1'/>",
    txt(32, 690, "No calculated columns", 18, "@Y@", 700), L(32, 716, ["Derived values live in the source", "or in a measure."], 15, "@MUTED@", 20),
    txt(402, 690, "One relationship is off by default", 18, "@Y@", 700), L(402, 716, ["Reports closed on a second date, used", "only where USERELATIONSHIP asks."], 15, "@MUTED@", 20),
    txt(772, 690, "One rule decides what is open", 18, "@Y@", 700), L(772, 716, ["A single measure sets what is open,", "so every card agrees."], 15, "@MUTED@", 20),
]
draw("Draw model diagram", 1124, 770, "".join(parts),
     "Star schema drawn from the model: nine fact tables, ten dimensions, with live row counts.",
     "Star schema diagram: nine fact tables connected to Date, Company and Project, and to their own dimensions, with the row count of each table.")

draw("Draw time view code", 660, 300, "".join([
    card(0, 0, 660, 300),
    txt(30, 52, "Every measure has one formula", 24, "@INK@", 700),
    txt(30, 80, "The shared time rule, item Prior Year", 16, "@MUTED@"),
    "<rect x='30' y='98' width='600' height='168' rx='10' fill='@BG@' stroke='@LINE@'/>",
    mono(48, 130, "<tspan fill='@Y@'>VAR</tspan> _dates =", 17), mono(48, 154, "    CALCULATETABLE ( VALUES ( dim_Date[Date] ),", 17),
    mono(48, 178, "        KEEPFILTERS ( dim_Date[Date] &lt;= [As Of Date] ) )", 17),
    mono(48, 210, "<tspan fill='@Y@'>RETURN</tspan>", 17), mono(48, 234, "    CALCULATE ( SELECTEDMEASURE (),", 17),
    mono(48, 258, "        DATEADD ( _dates, -1, YEAR ) )", 17),
    txt(30, 288, "Pass-through list for text and color measures is repeated in each item.", 14, "@MUTED@"),
]), "The prior-year calculation item, shown as code.", "Code card: the Prior Year calculation item, which applies a one-year shift to any measure.")

# ---------------------------------------------------------------- security
title("Draw title security", "", "Who sees what", "Each region sees only its own jobs, and field staff cannot see pay rates. Two roles tested by query, one checked by logic.",
      "Page title: Who sees what. Three roles: two tested by query, one checked by logic against the loaded model.")
ROLES = [
    ("Southeast Region", "ROW-LEVEL SECURITY (RLS)  |  STATIC", ["dim_Company[Region] = \"Southeast\"", "dim_Project[Company Key] in Southeast", "(plus equipment and plants)"],
     "Revenue this role sees, all years"),
    ("Field Operations", "OBJECT-LEVEL SECURITY (OLS)", ["dim_Craft[Burdened Hourly Rate]", "column hidden from this role"], "Querying the hidden column"),
    ("Company Manager", "ROW-LEVEL SECURITY (RLS)  |  DYNAMIC", ["User Access[User Email]", "    = USERPRINCIPALNAME ()", "mapping table decides the companies"], "Rule logic, tested with a sample sign-in"),
]
for i, (role, kind, rule, what) in enumerate(ROLES, 1):
    body = [card(0, 0, 592, 520),
            txt(34, 58, kind, 15, "@Y@", 700, extra="letter-spacing='3'"),
            txt(32, 118, role, 50, "@INK@", 700, extra=HEAD),
            "<rect x='34' y='146' width='524' height='%d' rx='10' fill='@BG@' stroke='@LINE@'/>" % (30 + 24 * len(rule))]
    for j, r in enumerate(rule):
        body.append(mono(52, 178 + j * 24, esc(r), 16))
    y = 176 + 24 * 3 + 52
    body += [txt(34, y, what.upper(), 14, "@MUTED@", 700, extra="letter-spacing='2'"),
             txt(32, y + 62, ("Logic only" if role == "Company Manager" else "{{SUBSTITUTE ( " + EVID("Security", role, "Actual")[2:-2] + ", \"Query refused\", \"Correctly hidden\" )}}"), 40, ("@GREEN@" if role == "Field Operations" else ("@MUTED@" if role == "Company Manager" else "@Y@")), 700, extra=HEAD),
             txt(34, y + 100, "Expected: " + EVID("Security", role, "Expected"), 17, "@INK@"),
             txt(34, y + 128, EVID("Security", role, "Detail"), 15, "@MUTED@"),
             chip(34, 462, 200, 36, "{{IF ( " + EVID("Security", role, "Result")[2:-2] + " = \"Pass\", \"%s\", \"Not tested here\" )}}" % ("Logic checked only" if role == "Company Manager" else "Tested: pass"),
                  "@MUTED@" if role == "Company Manager" else "{{IF ( " + EVID("Security", role, "Result")[2:-2] + " = \"Pass\", \"@GREEN@\", \"@MUTED@\" )}}")]
    draw(f"Draw role {i}", 592, 520, "".join(body), f"Security role {role}: rule and tested result.", f"Security role card: {role}. {kind.title()}.")

draw("Draw governance", 1808, 236, "".join([
    card(0, 0, 1200, 236), card(1216, 0, 592, 236),
    txt(34, 52, "Governance I would add with your team", 24, "@INK@", 700),
    L(34, 90, ["Sensitivity labels, dataset certification and endorsement: discussed, not shown.", "Workspace roles, app audiences and a named owner for the sign-in mapping table.",
               "Row-level security checked again after every model change, as a pipeline step."], 18, "@MUTED@", 30),
    txt(1250, 52, "Try it yourself", 24, "@INK@", 700),
    L(1250, 90, ["Desktop: Modeling, View as, pick a role.", "Field Operations: labor cost visuals fail by design.", "Company Manager needs real sign-in names to demo."], 18, "@MUTED@", 30),
]), "Governance practices: what is shown and what is only discussed.", "Governance panel: practices discussed but not built, and how to try the roles in Desktop.")

# ---------------------------------------------------------------- practice
title("Draw title practice", "", "Can you trust these numbers?", "Source control, a pipeline, reconciliation tests and timed queries, with the results below.",
      "Page title: Can you trust these numbers?")
n_csv = len([f for f in os.listdir(os.path.join(ROOT, "data")) if f.endswith(".csv")]) if os.path.isdir(os.path.join(ROOT, "data")) else 0
tree = [("OwenCore/", 0, "@INK@"), ("OwenCore.pbip", 1, "@MUTED@"), ("OwenCore.SemanticModel/", 1, "@INK@"), ("definition/", 2, "@INK@"),
        ("model.tmdl, relationships.tmdl", 3, "@MUTED@"), ("tables/   one file per table", 3, "@MUTED@"), ("roles/    %d security roles" % len(md.ROLES), 3, "@MUTED@"),
        ("OwenCore.Report/", 1, "@INK@"), ("definition/pages, bookmarks", 2, "@MUTED@"), ("tests/", 1, "@Y@"), ("baseline.py, tests.json, Run-Tests.ps1", 2, "@MUTED@"),
        ("pipelines/", 1, "@Y@"), ("azure-pipelines.yml", 2, "@MUTED@"), ("data/   %d CSV files" % n_csv, 1, "@MUTED@"), ("_build/   generators", 1, "@MUTED@")]
body = [card(0, 0, 592, 396), txt(30, 50, "Source control", 24, "@INK@", 700), txt(30, 76, "Plain text files, so every change can be checked line by line.", 15, "@MUTED@")]
for i, (t_, d, col) in enumerate(tree):
    body.append(mono(34 + d * 22, 112 + i * 18.4, esc(t_), 14, col))
draw("Draw repo tree", 592, 396, "".join(body), "Folder tree of the project as source files.", "Folder tree of the project: PBIP, semantic model TMDL, report pages, tests, pipeline file, data and generators.")

STAGES = ["Validate report files", "Reconcile to source", "Test security roles", "Best-practice rules", "Time the queries", "Frozen versions unchanged", "Deploy to a workspace"]
body = [card(0, 0, 592, 396), txt(30, 50, "Pipeline stages", 24, "@INK@", 700), txt(30, 76, "Last run on {{[Pipeline Run Text]}}.", 15, "@MUTED@")]
for i, st in enumerate(STAGES):
    y = 104 + i * 40
    res = EVID("Pipeline", st, "Result")[2:-2]
    ring = "#E8B04A" if st == "Test security roles" else "@MUTED@"
    body += [f"<circle cx='44' cy='{y + 14}' r='12' fill=\"{{{{IF ( {res} = \"Fail\", \"@RED@\", \"@BG@\" )}}}}\" stroke=\"{{{{IF ( {res} = \"Pass\", \"{ring}\", IF ( {res} = \"Fail\", \"@RED@\", \"@MUTED@\" ) )}}}}\" stroke-width=\"2\"/>",
             txt(44, y + 20, "{{IF ( %s = \"Pass\", \"%s\", IF ( %s = \"Fail\", \"✕\", \"–\" ) )}}" % (res, "M" if st in ("Validate report files", "Best-practice rules", "Time the queries") else "✓", res), 16, "{{IF ( %s = \"Fail\", \"@BG@\", \"%s\" )}}" % (res, ring), 700, "middle"),
             txt(72, y + 20, {"Test security roles": "Test security roles, 2 of 3 by query"}.get(st, st), 19, "@INK@"),
             txt(562, y + 20, "{{IF ( %s = \"Pass\", \"%s\", IF ( %s = \"Fail\", \"failed\", \"not run\" ) )}}" % (res, "2 of 3 passed" if st == "Test security roles" else ("scripted in Python" if st == "Reconcile to source" else "manual check"), res), 16, "@MUTED@", 400, "end")]
draw("Draw pipeline", 592, 396, "".join(body), "Pipeline stages and their last result, read from the Evidence table.",
     "Pipeline stages with pass, fail or not run status: validate report files, reconcile to source, test security, best-practice rules, time queries, frozen versions, deploy.")


title("Draw title terms", "", "What the words mean", "Plain-English definitions of every KPI and term used in the model.", "Page title: What the words mean.")
title("Draw title dictionary", "", "Data dictionary", "Read live from the model: every table, column, measure, calculation item, relationship and role.", "Page title: Data dictionary.")


# ---------------------------------------------------------------- SVG charts (replace the native line and bar charts)
# Scatter, tables, slicers and the drill-through stay native: they need sorting, hover and cross-filtering.
def curve(name, w, h, alt, title_text):
    """Planned, earned and actual cost by month as three SVG lines. Live: every point is a measure in the page's filter context."""
    base, top, left, right = h - 46, 62, 62, w - 40
    vars_ = f"""VAR _mo = FILTER ( VALUES ( 'dim_Date'[Month Year Number] ), NOT ISBLANK ( [Planned Value] ) )
VAR _n = COUNTROWS ( _mo )
VAR _max = MAX ( 1, MAXX ( _mo, MAX ( COALESCE ( [Planned Value], 0 ), MAX ( COALESCE ( [Earned Value], 0 ), COALESCE ( [Actual Cost], 0 ) ) ) ) )
VAR _first = MINX ( _mo, 'dim_Date'[Month Year Number] )
VAR _last = MAXX ( _mo, 'dim_Date'[Month Year Number] )"""

    def line(meas, stroke, dash, width):
        x = f"{left} + ( RANKX ( _mo, 'dim_Date'[Month Year Number], , ASC ) - 1 ) * ( {right} - {left} ) / MAX ( 1, _n - 1 )"
        y = f"{base} - COALESCE ( [{meas}], 0 ) / _max * ( {base} - {top} )"
        pts = (f"{{{{ CONCATENATEX ( _mo, FORMAT ( {x}, \"0.0\" ) & \",\" & FORMAT ( {y}, \"0.0\" ), \" \", 'dim_Date'[Month Year Number], ASC ) }}}}")
        return f"<polyline fill='none' stroke='{stroke}' stroke-width='{width}' stroke-linejoin='round' stroke-dasharray='{dash}' points='{pts}'/>"

    legend = []
    lx = 62
    for label, colour in (("Planned value", "@MUTED@"), ("Earned value", "@INK@"), ("Actual cost", "@BLUE@")):
        swatch = (f"<line x1='{lx}' y1='42' x2='{lx + 22}' y2='42' stroke='{colour}' stroke-width='3' stroke-dasharray='8 6'/>" if label == "Planned value"
                  else f"<rect x='{lx}' y='40' width='22' height='4' rx='2' fill='{colour}'/>")
        legend += [swatch, txt(lx + 30, 48, label, 14, "@INK@")]
        lx += 150
    grid = [f"<line x1='{left}' y1='{base - f * (base - top):.1f}' x2='{right}' y2='{base - f * (base - top):.1f}' stroke='@LINE@' stroke-width='1'/>" for f in (0.25, 0.5, 0.75, 1.0)]
    body = "".join([
        card(0, 0, w, h),
        *legend,
        txt(left, 18, "Planned, earned and actual cost by month", 14, "@INK@", 700),
        *grid,
        f"<line x1='{left}' y1='{base}' x2='{right}' y2='{base}' stroke='@MUTED@' stroke-width='1'/>",
        txt(left - 10, top + 4, "{{FORMAT ( _max / 1000000, \"$0.0\" )}}M", 13, "@MUTED@", 400, "end"),
        txt(left, base + 26, "{{FORMAT ( DATE ( INT ( _first / 100 ), MOD ( _first, 100 ), 1 ), \"mmm yyyy\" )}}", 13, "@MUTED@"),
        txt(right, base + 26, "{{FORMAT ( DATE ( INT ( _last / 100 ), MOD ( _last, 100 ), 1 ), \"mmm yyyy\" )}}", 13, "@MUTED@", 400, "end"),
        line("Planned Value", "@MUTED@", "8 6", 3),
        line("Earned Value", "@INK@", "", 3.5),
        line("Actual Cost", "@BLUE@", "", 3),
    ])
    draw(name, w, h, body, f"Cost curve by month: planned, earned and actual, {title_text}.", alt, vars_=vars_)


curve("Draw example curve", 596, 384, "Planned, earned and actual cost by month for the open jobs in the selection.",
      "Planned, earned and actual cost by month")
curve("Draw job curve", 1214, 400, "Planned, earned and actual cost by month for the job chosen on the drill through.",
      "This job: planned, earned and actual cost by month")


def speed_bars():
    """Timed queries from the Evidence table: one bar per query, in milliseconds, longest first."""
    w, h, top, step, bar_x, bar_max = 576, 396, 50, 17, 300, 190
    vars_ = """VAR _sp = FILTER ( ALL ( 'Evidence' ), 'Evidence'[Check Group] = "Speed" )
VAR _max = MAX ( 1, MAXX ( _sp, 'Evidence'[Milliseconds] ) )"""
    rank = "RANKX ( _sp, 'Evidence'[Milliseconds] + 'Evidence'[Row Order] / 1000, , DESC )"
    yb = f"( {top} + ( {rank} - 1 ) * {step} )"
    rows_ = (
        f"\"<text x='18' y='\" & FORMAT ( {yb} + 12, \"0\" ) & \"' font-size='13' fill='@INK@'>\" & 'Evidence'[Item] & \"</text>\""
        f" & \"<rect x='{bar_x}' y='\" & FORMAT ( {yb} + 2, \"0\" ) & \"' width='\" & FORMAT ( 'Evidence'[Milliseconds] / _max * {bar_max}, \"0.0\" ) & \"' height='12' rx='3' fill='@Y@'/>\""
        f" & \"<text x='\" & FORMAT ( {bar_x} + 'Evidence'[Milliseconds] / _max * {bar_max} + 8, \"0\" ) & \"' y='\" & FORMAT ( {yb} + 12, \"0\" ) & \"' font-size='12' fill='@MUTED@'>\" & FORMAT ( 'Evidence'[Milliseconds], \"0\" ) & \" ms</text>\""
    )
    body = "".join([
        card(0, 0, w, h),
        txt(28, 36, "Timed queries, empty cache, median of three runs", 16, "@INK@", 700),
        f"{{{{ CONCATENATEX ( _sp, {rows_}, \"\", 'Evidence'[Row Order], ASC ) }}}}",
        txt(28, h - 18, "Longest first. Each bar is one timed query. The target is under 500 ms.", 12, "@MUTED@"),
    ])
    draw("Draw speed bars", w, h, body, "Timed queries from the Evidence table, one bar per query in milliseconds, longest first.",
         "Bar chart of the timed queries in milliseconds, longest first. Every query is under the 500 ms target.", vars_=vars_)


speed_bars()


# ---------------------------------------------------------------- Cover: app-style KPI cards and trend (live)
def _months(key, meas):
    """VAR lines: the months that have a value for a measure, their count and the largest value."""
    return (f"VAR _mo_{key} = FILTER ( VALUES ( 'dim_Date'[Month Year Number] ), NOT ISBLANK ( [{meas}] ) )\n"
            f"VAR _n_{key} = COUNTROWS ( _mo_{key} )\n"
            f"VAR _max_{key} = MAX ( 1, MAXX ( _mo_{key}, COALESCE ( [{meas}], 0 ) ) )")


def _rank(key):
    return f"( RANKX ( _mo_{key}, 'dim_Date'[Month Year Number], , ASC ) - 1 )"


def spark(key, meas, x0, x1, top, base, stroke, width):
    """A polyline of one measure by month, scaled to its own largest value."""
    x = f"{x0} + {_rank(key)} * ( {x1} - {x0} ) / MAX ( 1, _n_{key} - 1 )"
    y = f"{base} - COALESCE ( [{meas}], 0 ) / _max_{key} * ( {base} - {top} )"
    return (f"<polyline fill='none' stroke='{stroke}' stroke-width='{width}' stroke-linejoin='round' stroke-linecap='round' points='"
            f"{{{{ CONCATENATEX ( _mo_{key}, FORMAT ( {x}, \"0.0\" ) & \",\" & FORMAT ( {y}, \"0.0\" ), \" \", 'dim_Date'[Month Year Number], ASC ) }}}}'/>")


def kpi(name, kicker, big, delta, key, meas, alt, bar_expr=None, show_spark=True):
    """One KPI card: label, live figure, change text and a sparkline (or a share bar)."""
    w, h = 348, 180
    vars_ = _months(key, meas)
    body = [card(0, 0, w, h),
            txt(30, 52, kicker, 15, "@MUTED@", 700, extra="letter-spacing='2'"),
            txt(28, 128, big, 60, "@INK@", 700, extra=HEAD),
            txt(30, 164, delta, 16, "@MUTED@")]
    if bar_expr:
        body += [f"<rect x='30' y='190' width='376' height='10' rx='5' fill='@LINE@'/>",
                 f"<rect x='30' y='190' width='{bar_expr}' height='10' rx='5' fill='@Y@'/>"]
    elif show_spark:
        body += [spark(key, meas, 30, 406, 196, 236, "@Y@", 3)]
    draw(name, w, h, "".join(body), f"KPI card: {kicker.lower()}, with its live figure and trend.", alt, vars_=vars_)


kpi("Draw kpi revenue", "REVENUE, JAN TO NOV", "{{FORMAT ( [Revenue] / 1000000, \"$#,##0.0\" )}}M", "{{[Revenue Delta Text]}}",
    "rev", "Revenue", "Contract revenue card: live total and change against prior year.", show_spark=False)
kpi("Draw kpi margin", "GROSS MARGIN, JAN TO NOV", "{{FORMAT ( [Gross Margin %], \"0.0%\" )}}", "{{[Margin Delta Text]}}",
    "mar", "Gross Margin %", "Gross margin card: live share of revenue and change against prior year.", show_spark=False)
kpi("Draw kpi cpi", "COST PERFORMANCE (CPI)", "{{FORMAT ( [CPI], \"0.00\" )}}", "1.00 is on budget. Below 1.00 is over.",
    "cpi", "CPI", "Cost performance card: live CPI. Below 1.00 means over budget.", show_spark=False)
kpi("Draw kpi risk", "JOBS AT RISK", "{{FORMAT ( [Projects At Risk], \"0\" )}}", "{{[Risk Note Text]}}",
    "risk", "Projects At Risk", "Jobs at risk card: live count and the risk note.", show_spark=False)
kpi("Draw kpi safety", "RECORDABLE, JAN TO NOV", "{{FORMAT ( [Recordable Incidents], \"0\" )}}", "{{[Safety PY Text]}}",
    "safety", "Recordable Incidents", "Safety card: recordable incidents in the selection, with near misses.", show_spark=False)





def actions(name, w, h, alt):
    """Next steps on the cover: the buttons sit on top of this panel."""
    body = "".join([card(0, 0, w, h), txt(30, 52, "NEXT STEPS", 15, "@MUTED@", 700, extra="letter-spacing='2'")])
    draw(name, w, h, body, "Panel of next steps on the cover. Buttons sit on top of it.", alt)


actions("Draw cover actions", 588, 296, "Panel of next steps. Each button below it opens the page it describes.")

def hero_text(name, w, h, alt):
    """Headline layer over the cover photo: the year, the period and a live stamp."""
    body = "".join([
        txt(26, 130, "Revenue up 5.3%, margin down 1.1 points", 84, "@INK@", 700, extra=HEAD),
        txt(30, 176, "January to November 2026 actual, December estimated. Data through {{[Data Through Text]}}.", 21, "@INK@"),
    ])
    draw(name, w, h, body, "Headline layer over the cover photo: the year to date heading and the data-through date.", alt)


hero_text("Draw cover hero", 1808, 300, "Year to date heading over the cover photo.")

title("Draw title model health", "", "How the model is checked", "{{[Fact Tables]}} fact tables and {{[Dimension Tables]}} dimensions, each figure checked against the source files.",
      "Page title: How the model is checked.")
title("Draw title cover", "OWENCORE CIVIL GROUP  |  PORTFOLIO", "Portfolio performance", "{{[Executive Headline Text]}}",
      "Page title: Portfolio performance, with the live headline for the selection.")


# ---------------------------------------------------------------- Cover: revenue year to date, with the year end estimate
def forecast_chart(name, w, h, alt):
    """Cumulative contract revenue: this year to date (copper), the December estimate (grey dashed) and last year (thin grey).
    The estimate is last December scaled by this year's pace, so it follows the season. Every value is live."""
    left, right, top, base = 40, w - 250, 140, h - 44
    vars_ = """VAR _y = YEAR ( [As Of Date] )
VAR _mon = MONTH ( [As Of Date] )
VAR _ytd = CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y, 1, 1 ), [As Of Date] ) )
VAR _pytd = CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y - 1, 1, 1 ), EDATE ( [As Of Date], -12 ) ) )
VAR _pdec = CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y - 1, 12, 1 ), DATE ( _y - 1, 12, 31 ) ) )
VAR _pfy = CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y - 1, 1, 1 ), DATE ( _y - 1, 12, 31 ) ) )
VAR _fy = _ytd + DIVIDE ( _pdec * _ytd, _pytd )
VAR _tgt = [Revenue Target 2026]
VAR _scale = MAX ( MAX ( MAX ( 1, _fy ), _pfy ), _tgt )"""
    def X(k):
        return f"{left} + ( {k} - 1 ) * ( {right} - {left} ) / 11"
    def Y(v):
        return f"{base} - ( {v} ) / _scale * ( {base} - {top} )"
    def cum_act(k):
        return f"CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y, 1, 1 ), EOMONTH ( DATE ( _y, {k}, 1 ), 0 ) ) )"
    def cum_prior(k):
        return f"CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESBETWEEN ( 'dim_Date'[Date], DATE ( _y - 1, 1, 1 ), EOMONTH ( DATE ( _y - 1, {k}, 1 ), 0 ) ) )"
    act_pts = f"{{{{ CONCATENATEX ( FILTER ( GENERATESERIES ( 1, 12 ), [Value] <= _mon ), FORMAT ( {X('[Value]')}, \"0.0\" ) & \",\" & FORMAT ( {Y(cum_act('[Value]'))}, \"0.0\" ), \" \", [Value], ASC ) }}}}"
    pri_pts = f"{{{{ CONCATENATEX ( GENERATESERIES ( 1, 12 ), FORMAT ( {X('[Value]')}, \"0.0\" ) & \",\" & FORMAT ( {Y(cum_prior('[Value]'))}, \"0.0\" ), \" \", [Value], ASC ) }}}}"
    x_now = f"{{{{ FORMAT ( {X('_mon')}, \"0.0\" ) }}}}"
    y_now = f"{{{{ FORMAT ( {Y('_ytd')}, \"0.0\" ) }}}}"
    x_end = f"{{{{ FORMAT ( {X(12)}, \"0.0\" ) }}}}"
    y_end = f"{{{{ FORMAT ( {Y('_fy')}, \"0.0\" ) }}}}"
    lab_fy_y = f"{{{{ FORMAT ( IF ( _fy >= _pfy, {Y('_fy')} - 14, {Y('_fy')} + 22 ), \"0.0\" ) }}}}"
    lab_py_y = f"{{{{ FORMAT ( IF ( _fy >= _pfy, {Y('_pfy')} + 22, {Y('_pfy')} - 14 ), \"0.0\" ) }}}}"
    month_labels = (f"{{{{ CONCATENATEX ( GENERATESERIES ( 1, 12 ), \"<text x='\" & FORMAT ( {X('[Value]')}, \"0.0\" ) & \"' y='\" & FORMAT ( {base} + 22, \"0\" ) "
                    f"& \"' font-size='13' fill='@MUTED@' text-anchor='middle'>\" & FORMAT ( DATE ( _y, [Value], 1 ), \"mmm\" ) & \"</text>\", \"\", [Value], ASC ) }}}}")
    body = "".join([
        card(0, 0, w, h),
        txt(30, 42, "CONTRACT REVENUE, YEAR TO DATE AND THE YEAR END ESTIMATE", 15, "@MUTED@", 700, extra="letter-spacing='2'"),
        txt(30, 78, "{{FORMAT ( _fy / 1000000, \"$#,##0.0\" )}}M estimated for {{_y}}, {{FORMAT ( DIVIDE ( _fy, _pfy ) - 1, \"+0.0%;-0.0%\" )}} on full {{_y - 1}}", 24, "@INK@", 700),
        txt(30, 104, "Actual to {{FORMAT ( [As Of Date], \"mmm d, yyyy\" )}}. December is an estimate: last December, scaled to this year's pace.", 14, "@MUTED@"),
        f"<line x1='{left}' y1='{base}' x2='{right}' y2='{base}' stroke='@MUTED@' stroke-width='1'/>",
        f"<line x1='{left}' y1='{top}' x2='{right}' y2='{top}' stroke='@LINE@' stroke-width='1'/>",
        f"<line x1='{left}' y1='{{{{ FORMAT ( {Y('_tgt')}, \"0.0\" ) }}}}' x2='{right}' y2='{{{{ FORMAT ( {Y('_tgt')}, \"0.0\" ) }}}}' stroke='@BLUE@' stroke-width='2' stroke-dasharray='2 5'/>",
        f"<text x='{left + 6}' y='{{{{ FORMAT ( {Y('_tgt')} - 8, \"0.0\" ) }}}}' font-size='14' fill='@BLUE@' font-weight='700'>{{{{ FORMAT ( _y, \"0\" ) & \" target (assumed): $\" & FORMAT ( _tgt / 1000000, \"#,##0\" ) & \"M\" }}}}</text>",
        f"<polyline fill='none' stroke='@MUTED@' stroke-width='2' stroke-linejoin='round' stroke-opacity='0.6' points='{pri_pts}'/>",
        f"<polyline fill='none' stroke='@Y@' stroke-width='4' stroke-linejoin='round' stroke-linecap='round' points='{act_pts}'/>",
        f"<line x1='{x_now}' y1='{y_now}' x2='{x_end}' y2='{y_end}' stroke='@MUTED@' stroke-width='3' stroke-dasharray='8 6' stroke-linecap='round'/>",
        f"<circle cx='{x_end}' cy='{y_end}' r='5' fill='@MUTED@'/>",
        f"<text x='{right + 16}' y='{lab_fy_y}' font-size='16' fill='@INK@' font-weight='700'>{{{{ FORMAT ( _y, \"0\" ) }}}} estimate: {{{{ FORMAT ( _fy / 1000000, \"$#,##0.0\" ) }}}}M</text>",
        f"<text x='{right + 16}' y='{lab_py_y}' font-size='14' fill='@MUTED@'>{{{{ FORMAT ( _y - 1, \"0\" ) }}}} full year: {{{{ FORMAT ( _pfy / 1000000, \"$#,##0.0\" ) }}}}M</text>",
        month_labels,
        f"<rect x='{w - 400}' y='34' width='28' height='5' rx='2' fill='@Y@'/><text x='{w - 364}' y='42' font-size='15' fill='@INK@'>Actual</text>",
        f"<rect x='{w - 280}' y='34' width='28' height='5' rx='2' fill='@MUTED@'/><text x='{w - 244}' y='42' font-size='15' fill='@INK@'>Estimate</text>",
        f"<line x1='{w - 160}' y1='36' x2='{w - 132}' y2='36' stroke='@BLUE@' stroke-width='3' stroke-dasharray='2 5'/><text x='{w - 124}' y='42' font-size='15' fill='@INK@'>Target</text>",
    ])
    draw(name, w, h, body, "Cumulative contract revenue this year, the December estimate, and last year's total, live from the model.", alt, vars_=vars_)


forecast_chart("Draw cover trend", 1200, 306, "Line chart of cumulative contract revenue this year with the year end estimate, against last year's total.")


draw("Draw logo wordmark", 184, 48, "<text x='4' y='28' font-family='Segoe UI, Arial, sans-serif' font-weight='600' font-size='34' fill='@INK@' textLength='164' lengthAdjust='spacingAndGlyphs'>Owen<tspan fill='@Y@'>Core</tspan></text><line x1='4' y1='34' x2='168' y2='34' stroke='@Y@' stroke-width='1.5'/><line x1='4' y1='34' x2='4' y2='42' stroke='@MUTED@' stroke-width='1'/><line x1='18' y1='34' x2='18' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='32' y1='34' x2='32' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='46' y1='34' x2='46' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='60' y1='34' x2='60' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='74' y1='34' x2='74' y2='42' stroke='@MUTED@' stroke-width='1'/><line x1='88' y1='34' x2='88' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='102' y1='34' x2='102' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='116' y1='34' x2='116' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='130' y1='34' x2='130' y2='38' stroke='@MUTED@' stroke-width='1'/><line x1='144' y1='34' x2='144' y2='42' stroke='@MUTED@' stroke-width='1'/><line x1='158' y1='34' x2='158' y2='38' stroke='@MUTED@' stroke-width='1'/><polygon points='1,34 11,34 6,43' fill='@Y@'/>",
     "OwenCore wordmark with a survey line under the name, in the header.", "Logo: OwenCore wordmark with survey line")

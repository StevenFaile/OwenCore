"""Single source of truth for the semantic model: tables, columns, measures, calculation groups, relationships, roles.
build.py turns this into TMDL (and into the Data Dictionary rows)."""

# ---------------- tables ----------------
# column: (name, type, description, options)   options: h=hidden, f=format, s=sort-by column, k=key
T = []


def table(name, csv, desc, cols, hidden=False, kind="Dimension"):
    T.append(dict(name=name, csv=csv, desc=desc, cols=cols, hidden=hidden, kind=kind))


H = {"h": True}
table("Load Log", "refresh time, no file", "One row: the time the model was last refreshed. Power Query reads the clock at each refresh.", [
    ("Loaded At", "datetime", "Date and time of the last refresh, to the minute.", {}),
], kind="Dimension")
T[-1]["m_source"] = 'let\n    Source = #table(type table [Loaded At = datetime], {{DateTime.LocalNow()}})\nin\n    Source'
USD = r"\$#,##0;(\$#,##0);\$0"

table("dim_Date", "date.csv", "One row per calendar day, 2022 through 2026. Marked as the date table. 2022 is the ramp-up year of the synthetic history.", [
    ("Date", "date", "Calendar day. Key of the date table.", {"k": True, "f": "mmm d, yyyy"}),
    ("Year", "int", "Calendar year.", {"f": "0"}),
    ("Quarter Number", "int", "Quarter 1 to 4. Sort key for Quarter.", H),
    ("Quarter", "text", "Quarter label, Q1 to Q4.", {"s": "Quarter Number"}),
    ("Month Number", "int", "Month 1 to 12. Sort key for Month.", H),
    ("Month", "text", "Short month name.", {"s": "Month Number"}),
    ("Month Year", "text", "Month and year, for example Mar 2026.", {"s": "Month Year Number"}),
    ("Month Year Number", "int", "Sort key for Month Year.", H),
    ("Month Start", "date", "First day of the month.", {"f": "mmm yyyy"}),
    ("Day Name", "text", "Short weekday name.", {"s": "Day Of Week"}),
    ("Day Of Week", "int", "Weekday number, Monday is 1. Sort key for Day Name.", H),
    ("Construction Season", "text", "Peak season (May to Oct), shoulder season (Apr, Nov) or winter.", {}),
])
table("dim_Company", "company.csv", "Operating companies in the concept portfolio. Filters every fact table.", [
    ("Company Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Company", "text", "Operating company name.", {}),
    ("Region", "text", "Region used for reporting.", {}),
])
table("dim_Project", "project.csv", "One row per project. All projects are fictional.", [
    ("Project Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Company Key", "int", "Owning company. Used by row-level security; not related, to keep a star schema.", H),
    ("Project Number", "text", "Project number.", {}),
    ("Project Name", "text", "Project name.", {}),
    ("Market Sector", "text", "Highway, Municipal, Airport, Site Development or Rail & Transit.", {}),
    ("Owner Type", "text", "Type of client.", {}),
    ("Contract Type", "text", "Unit Price, Lump Sum, Design-Build or CM/GC.", {}),
    ("Project Manager", "text", "Project manager (fictional).", {}),
    ("State", "text", "State where the work is performed.", {}),
    ("Project Status", "text", "Active, Completed or On Hold at the data-through date.", {}),
    ("Start Date", "date", "Planned start.", {"f": "mmm d, yyyy"}),
    ("Planned Finish", "date", "Contract completion date.", {"f": "mmm d, yyyy"}),
    ("Original Contract Value", "dec", "Contract value at award.", {"f": USD}),
    ("Original Margin Pct", "dec", "Margin expected at award, as a fraction.", {"f": "0.0%"}),
])
table("dim_Cost Code", "cost_code.csv", "Cost types used to split earned value and actual cost.", [
    ("Cost Code Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Cost Type", "text", "Labor, Materials, Equipment, Subcontract or Field Overhead.", {"s": "Cost Code Key"}),
    ("Cost Category", "text", "Self-performed, materials, subcontracted or indirect.", {}),
])
table("dim_Craft", "craft.csv", "Labor crafts and their burdened rates.", [
    ("Craft Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Craft", "text", "Craft name.", {}),
    ("Craft Group", "text", "Grouping of crafts.", {}),
    ("Burdened Hourly Rate", "dec", "Loaded hourly cost. Hidden from the Field Operations role by object-level security.", {"f": r"\$#,##0.00"}),
])
table("dim_Event Type", "event_type.csv", "Safety event types and OSHA-style classification flags.", [
    ("Event Type Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Event Type", "text", "Type of safety event.", {"s": "Event Type Key"}),
    ("Event Class", "text", "Leading Indicator, Non-Recordable or Recordable.", {}),
    ("Is Recordable", "int", "1 when the event counts toward the total recordable incident rate.", H),
    ("Is DART", "int", "1 when the event involves days away, restriction or transfer.", H),
    ("Is Lost Time", "int", "1 when the event caused days away from work.", H),
])
table("dim_Test Type", "test_type.csv", "Materials tests and their target pass rates.", [
    ("Test Type Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Test Type", "text", "Name of the test.", {}),
    ("Material Family", "text", "Asphalt, Aggregate, Soils or Concrete.", {}),
    ("Target Pass Rate", "dec", "Internal target (synthetic).", {"f": "0.0%"}),
])
table("dim_Equipment", "equipment.csv", "Fleet register. One row per asset.", [
    ("Equipment Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Company Key", "int", "Owning company, used by row-level security.", H),
    ("Asset Number", "text", "Fleet asset number.", {}),
    ("Equipment Class", "text", "Paver, roller, mill, excavator, loader, truck or grader.", {}),
    ("Ownership", "text", "Owned, Leased or Rented.", {}),
    ("Model Year", "int", "Model year of the asset.", {"f": "0"}),
])
table("dim_Plant", "plant.csv", "Asphalt plants, aggregate sites and emulsion terminals.", [
    ("Plant Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Company Key", "int", "Owning company, used by row-level security.", H),
    ("Plant", "text", "Plant name (fictional).", {}),
    ("Plant Type", "text", "Asphalt Plant, Aggregate Site or Emulsion Terminal.", {}),
    ("State", "text", "State where the plant is located.", {}),
])
table("dim_Material", "material.csv", "Products made by the plants.", [
    ("Material Key", "int", "Surrogate key.", {"h": True, "k": True}),
    ("Material", "text", "Product name.", {}),
    ("Material Group", "text", "Asphalt Mix, Liquid Asphalt or Aggregate.", {}),
])


def fk(name, what):
    return (name, "int", f"Key to the {what} table.", H)


def fd(name, what):
    return (name, "date", what, {"h": True, "f": "mmm yyyy" if name == "Month Date" else "mmm d, yyyy"})


def fm(name, what, typ="dec"):
    return (name, typ, what, H)


table("fct_Progress", "fact_progress.csv", "Monthly project snapshot. Grain: project and month.", [
    fd("Month Date", "First day of the reporting month."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"),
    fm("Planned Value", "Budgeted cost of work scheduled in the month."), fm("Revenue Earned", "Revenue earned in the month by percent complete."),
    fm("Billed Amount", "Amount billed in the month."), fm("Forecast Cost At Completion", "Cost forecast as of the month. A snapshot: do not add across months."),
    fm("Forecast Revenue At Completion", "Contract plus approved change orders as of the month. A snapshot."),
], kind="Fact")
table("fct_Cost", "fact_cost.csv", "Monthly earned value and actual cost. Grain: project, month and cost type.", [
    fd("Month Date", "First day of the reporting month."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"), fk("Cost Code Key", "dim_Cost Code"),
    fm("Earned Value", "Budgeted cost of work performed in the month."), fm("Actual Cost", "Cost incurred in the month."),
], kind="Fact")
table("fct_Timesheet", "fact_hours.csv", "Monthly labor hours. Grain: project, month and craft.", [
    fd("Month Date", "First day of the reporting month."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"), fk("Craft Key", "dim_Craft"),
    fm("Hours Worked", "Total hours worked."), fm("Overtime Hours", "Hours paid as overtime."),
    fm("Headcount", "People on the job in the month. A snapshot.", "int"),
], kind="Fact")
table("fct_Change Order", "fact_change_order.csv", "One row per change order.", [
    ("Change Order Number", "text", "Change order number.", {}), fd("Submitted Date", "Date submitted to the owner."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"),
    ("Change Order Status", "text", "Approved, Pending or Rejected.", {}), ("Change Reason", "text", "Why the change was raised.", {}),
    fm("Revenue Amount", "Contract value change requested."), fm("Cost Amount", "Estimated cost of the change."),
], kind="Fact")
table("fct_Safety Event", "fact_safety_event.csv", "One row per safety observation, near miss or injury.", [
    fd("Event Date", "Date of the event."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"), fk("Event Type Key", "dim_Event Type"),
    ("Incident Cause", "text", "Primary hazard category.", {}),
    fm("Days Away", "Days away from work.", "int"),
], kind="Fact")
table("fct_Quality Test", "fact_quality_test.csv", "Test counts by project, test type and date.", [
    fd("Test Date", "Date of testing."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"), fk("Test Type Key", "dim_Test Type"),
    fm("Tests Taken", "Number of tests.", "int"), fm("Tests Passed", "Number of tests that passed.", "int"),
], kind="Fact")
table("fct_Nonconformance", "fact_ncr.csv", "One row per nonconformance report (NCR).", [
    ("NCR Number", "text", "NCR number.", {}), fd("Opened Date", "Date opened. Active relationship to dim_Date."),
    fd("Closed Date", "Date closed, blank while open. Inactive relationship to dim_Date."), fk("Company Key", "dim_Company"), fk("Project Key", "dim_Project"),
    ("NCR Category", "text", "Type of nonconformance.", {}), ("Severity", "text", "Minor, Major or Critical.", {}),
    fm("Rework Cost", "Cost to correct the work."),
], kind="Fact")
table("fct_Equipment Usage", "fact_equipment.csv", "Monthly hours per asset. Grain: asset and month.", [
    fd("Month Date", "First day of the reporting month."), fk("Company Key", "dim_Company"), fk("Equipment Key", "dim_Equipment"),
    fm("Available Hours", "Hours the asset could have worked."), fm("Operating Hours", "Hours working."), fm("Idle Hours", "Available but not working."),
    fm("Downtime Hours", "Hours down for repair."), fm("Maintenance Cost", "Repair and maintenance cost."),
], kind="Fact")
table("fct_Plant Production", "fact_production.csv", "Weekly production per plant and material.", [
    fd("Production Date", "Week of production (dated Wednesday)."), fk("Company Key", "dim_Company"), fk("Plant Key", "dim_Plant"), fk("Material Key", "dim_Material"),
    fm("Planned Tons", "Planned output."), fm("Produced Tons", "Actual output."), fm("RAP Tons", "Reclaimed asphalt pavement used."), fm("Rejected Tons", "Output rejected."),
    fm("Scheduled Hours", "Hours the plant was scheduled."), fm("Run Hours", "Hours the plant ran."), fm("Material Sales", "Value of output."), fm("Material Cost", "Cost of output."),
], kind="Fact")
table("User Access", "user_access.csv", "Maps a signed-in user to companies for dynamic row-level security. Addresses are invented.", [
    ("User Email", "text", "Sign-in name.", H), ("Company Key", "int", "Company the user may see.", H),
], hidden=True, kind="Security")

# ---------------- relationships: (from table, column, to table, column, active) ----------------
R = []
for t_, dcol in [("fct_Progress", "Month Date"), ("fct_Cost", "Month Date"), ("fct_Timesheet", "Month Date"), ("fct_Change Order", "Submitted Date"),
                 ("fct_Safety Event", "Event Date"), ("fct_Quality Test", "Test Date"), ("fct_Nonconformance", "Opened Date"),
                 ("fct_Equipment Usage", "Month Date"), ("fct_Plant Production", "Production Date")]:
    R.append((t_, dcol, "dim_Date", "Date", True))
    R.append((t_, "Company Key", "dim_Company", "Company Key", True))
R.append(("fct_Nonconformance", "Closed Date", "dim_Date", "Date", False))
for t_ in ["fct_Progress", "fct_Cost", "fct_Timesheet", "fct_Change Order", "fct_Safety Event", "fct_Quality Test", "fct_Nonconformance"]:
    R.append((t_, "Project Key", "dim_Project", "Project Key", True))
R += [("fct_Cost", "Cost Code Key", "dim_Cost Code", "Cost Code Key", True), ("fct_Timesheet", "Craft Key", "dim_Craft", "Craft Key", True),
      ("fct_Safety Event", "Event Type Key", "dim_Event Type", "Event Type Key", True), ("fct_Quality Test", "Test Type Key", "dim_Test Type", "Test Type Key", True),
      ("fct_Equipment Usage", "Equipment Key", "dim_Equipment", "Equipment Key", True), ("fct_Plant Production", "Plant Key", "dim_Plant", "Plant Key", True),
      ("fct_Plant Production", "Material Key", "dim_Material", "Material Key", True)]

# ---------------- measures ----------------
M = []


def m(folder, name, dax, fmt, desc, hidden=False):
    M.append(dict(folder=folder, name=name, dax=dax.strip("\n"), fmt=fmt, desc=desc, hidden=hidden))


MONEY = "$dyn"
INT = "#,##0"
PCT = "0.0%"
SPCT = "+0.0%;-0.0%;0.0%"
IDX = "0.00"
RATE = "0.00"
TEXT = None

m("Time", "As Of Date", "EOMONTH ( CALCULATE ( MAX ( 'fct_Progress'[Month Date] ), REMOVEFILTERS () ), 0 )", "mmm d, yyyy", "Last day of the latest month with project data. Every period is cut at this date.")
m("Time", "Period End", "MIN ( MAX ( 'dim_Date'[Date] ), [As Of Date] )", "mmm d, yyyy", "Last date of the current selection, never later than the data-through date.")

# financial
m("Financial", "Revenue", "SUM ( 'fct_Progress'[Revenue Earned] )", MONEY, "Contract revenue earned by percent complete. Excludes plant material sales.")
m("Financial", "Actual Cost", "SUM ( 'fct_Cost'[Actual Cost] )", MONEY, "Cost incurred.")
m("Financial", "Gross Margin", "[Revenue] - [Actual Cost]", MONEY, "Revenue less actual cost.")
m("Financial", "Gross Margin %", "DIVIDE ( [Gross Margin], [Revenue] )", PCT, "Gross margin as a share of revenue.")
m("Financial", "Billed Amount", "SUM ( 'fct_Progress'[Billed Amount] )", MONEY, "Amount billed.")

m("Time Intelligence", "Revenue PY", """
VAR _asOf = [As Of Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) )
RETURN
    CALCULATE ( [Revenue], DATEADD ( _dates, -1, YEAR ) )""", MONEY, "Revenue for the same dates one year earlier, cut at the data-through date so partial years compare like for like.")
m("Time Intelligence", "Revenue YoY %", "DIVIDE ( [Revenue] - [Revenue PY], [Revenue PY] )", SPCT, "Change in revenue against the same dates one year earlier.")
m("Time Intelligence", "Revenue YTD", """
VAR _end = [Period End]
RETURN
    CALCULATE ( [Revenue], DATESYTD ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _end ) )""", MONEY, "Revenue from 1 January to the end of the selection.")
m("Time Intelligence", "Revenue Rolling 12M", """
VAR _end = [Period End]
RETURN
    CALCULATE ( [Revenue], REMOVEFILTERS ( 'dim_Date' ), DATESINPERIOD ( 'dim_Date'[Date], _end, -12, MONTH ) )""", MONEY, "Revenue in the 12 months ending at the end of the selection.")
m("Time Intelligence", "Gross Margin % PY", """
VAR _asOf = [As Of Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) )
RETURN
    CALCULATE ( [Gross Margin %], DATEADD ( _dates, -1, YEAR ) )""", PCT, "Gross margin percent for the same dates one year earlier.")

# earned value
m("Earned Value", "Planned Value", "SUM ( 'fct_Progress'[Planned Value] )", MONEY, "Budgeted cost of the work scheduled.")
m("Earned Value", "Earned Value", "SUM ( 'fct_Cost'[Earned Value] )", MONEY, "Budgeted cost of the work performed.")
m("Earned Value", "Cost Variance", "[Earned Value] - [Actual Cost]", MONEY, "Earned value less actual cost. Positive is under budget.")
m("Earned Value", "CPI", "DIVIDE ( [Earned Value], [Actual Cost] )", IDX, "Cost performance index for the selected period. Below 1.00 is over budget.")
m("Earned Value", "SPI", "DIVIDE ( CALCULATE ( [Earned Value], REMOVEFILTERS ( 'dim_Cost Code' ) ), [Planned Value] )", IDX, "Schedule performance index for the selected period. Below 1.00 is behind plan.")
for nm, base, d_ in [("Earned Value To Date", "[Earned Value]", "Cumulative earned value through the end of the selection."),
                     ("Actual Cost To Date", "[Actual Cost]", "Cumulative actual cost through the end of the selection."),
                     ("Planned Value To Date", "[Planned Value]", "Cumulative planned value through the end of the selection."),
                     ("Revenue To Date", "[Revenue]", "Cumulative revenue through the end of the selection."),
                     ("Billed To Date", "[Billed Amount]", "Cumulative billing through the end of the selection.")]:
    m("Earned Value\\To Date", nm, f"""
VAR _end = [Period End]
RETURN
    CALCULATE ( {base}, REMOVEFILTERS ( 'dim_Date' ), 'dim_Date'[Date] <= _end )""", MONEY, d_)
m("Earned Value\\To Date", "CPI To Date", "DIVIDE ( [Earned Value To Date], [Actual Cost To Date] )", "0.000", "Cumulative cost performance index.")
m("Earned Value\\To Date", "SPI To Date", "DIVIDE ( CALCULATE ( [Earned Value To Date], REMOVEFILTERS ( 'dim_Cost Code' ) ), [Planned Value To Date] )", "0.000", "Cumulative schedule performance index.")
m("Forecast", "Forecast Cost At Completion", """
VAR _end = [Period End]
RETURN
    SUMX (
        VALUES ( 'dim_Project'[Project Key] ),
        CALCULATE (
            LASTNONBLANKVALUE ( 'dim_Date'[Date], SUM ( 'fct_Progress'[Forecast Cost At Completion] ) ),
            REMOVEFILTERS ( 'dim_Date' ),
            'dim_Date'[Date] <= _end
        )
    )""", MONEY, "Semi-additive: takes each project's latest forecast on or before the end of the selection, then adds across projects.")
m("Forecast", "Forecast Revenue At Completion", """
VAR _end = [Period End]
RETURN
    SUMX (
        VALUES ( 'dim_Project'[Project Key] ),
        CALCULATE (
            LASTNONBLANKVALUE ( 'dim_Date'[Date], SUM ( 'fct_Progress'[Forecast Revenue At Completion] ) ),
            REMOVEFILTERS ( 'dim_Date' ),
            'dim_Date'[Date] <= _end
        )
    )""", MONEY, "Semi-additive: each project's latest contract value including approved change orders.")
m("Forecast", "Forecast Margin %", "DIVIDE ( [Forecast Revenue At Completion] - [Forecast Cost At Completion], [Forecast Revenue At Completion] )", PCT, "Margin expected at completion.")
m("Forecast", "Original Margin %", """
VAR _started =
    FILTER ( VALUES ( 'dim_Project'[Project Key] ), NOT ISBLANK ( [Revenue To Date] ) )
VAR _rows =
    CALCULATETABLE ( 'dim_Project', _started )
RETURN
    DIVIDE (
        SUMX ( _rows, 'dim_Project'[Original Contract Value] * 'dim_Project'[Original Margin Pct] ),
        SUMX ( _rows, 'dim_Project'[Original Contract Value] )
    )""", PCT, "Value-weighted margin expected at award, for projects that have started.")
m("Forecast", "Margin Fade", "IF ( NOT ISBLANK ( [Forecast Margin %] ), ( [Forecast Margin %] - [Original Margin %] ) * 100 )", "+0.0 \\p\\t\\s;-0.0 \\p\\t\\s;0.0 \\p\\t\\s", "Forecast margin less margin at award, in percentage points. Negative means margin is fading.")
m("Forecast", "Backlog", """
VAR _forecast = [Forecast Revenue At Completion]
RETURN
    IF ( NOT ISBLANK ( _forecast ), MAX ( _forecast - [Revenue To Date], 0 ) )""", MONEY, "Contracted revenue not yet earned.")
m("Forecast", "Revenue Target 2026", "970000000", MONEY, "2026 contract revenue target set by the owner: $970M. Typed in, not from the data. Change it here to move the target line on the cover.")
m("Forecast", "Backlog Months", "DIVIDE ( [Backlog], DIVIDE ( [Revenue Rolling 12M], 12 ) )", "0.0", "Backlog divided by average monthly revenue over the last 12 months.")
m("Forecast", "Billing Position", "[Billed To Date] - [Revenue To Date]", MONEY, "Billed less earned. Positive is over-billed, negative is under-billed.")
m("Forecast", "Under Billed Amount", """
VAR _open = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 1 )
RETURN
    - SUMX ( _open, MIN ( [Billing Position], 0 ) )""", MONEY, "Earned revenue not yet billed, summed over open jobs that are behind on billing.")
m("Forecast", "Completed Jobs Under Billed", """
VAR _done = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 0 )
RETURN
    - SUMX ( _done, MIN ( [Billing Position], 0 ) )""", MONEY, "Earned revenue not yet billed on jobs already completed. Shown beside the open-job figure.")
m("Forecast", "Budget At Completion", """
VAR _end = [Period End]
VAR _started =
    FILTER ( VALUES ( 'dim_Project'[Project Key] ), NOT ISBLANK ( [Revenue To Date] ) )
VAR _original =
    SUMX ( CALCULATETABLE ( 'dim_Project', _started ), 'dim_Project'[Original Contract Value] * ( 1 - 'dim_Project'[Original Margin Pct] ) )
VAR _changes =
    CALCULATE (
        SUM ( 'fct_Change Order'[Cost Amount] ),
        'fct_Change Order'[Change Order Status] = "Approved",
        REMOVEFILTERS ( 'dim_Date' ),
        'dim_Date'[Date] <= _end,
        _started
    )
RETURN
    _original + _changes""", MONEY, "Original cost budget plus the cost of approved change orders, for projects that have started.")
m("Forecast", "TCPI", """
VAR _open = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 1 )
RETURN
    CALCULATE (
        DIVIDE ( [Budget At Completion] - [Earned Value To Date], [Budget At Completion] - [Actual Cost To Date] ),
        KEEPFILTERS ( _open ),
        REMOVEFILTERS ( 'dim_Cost Code' )
    )""", IDX, "To-complete performance index on open jobs: efficiency needed on remaining work to finish on budget.")
m("Forecast", "Open Jobs Forecast Margin %", """
VAR _open = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 1 )
RETURN
    CALCULATE ( [Forecast Margin %], KEEPFILTERS ( _open ) )""", PCT, "Forecast margin at completion for jobs still open at the end of the selection.")
m("Forecast", "Open Jobs Margin Fade", """
VAR _open = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 1 )
RETURN
    CALCULATE ( [Margin Fade], KEEPFILTERS ( _open ) )""", "+0.0 \\p\\t\\s;-0.0 \\p\\t\\s;0.0 \\p\\t\\s", "Margin fade, in points, for jobs still open at the end of the selection.")
m("Forecast", "Variance At Completion", "[Budget At Completion] - [Forecast Cost At Completion]", MONEY, "Budget less forecast cost. Negative is a forecast overrun.")

m("Change Orders", "Approved Change Orders", "CALCULATE ( SUM ( 'fct_Change Order'[Revenue Amount] ), 'fct_Change Order'[Change Order Status] = \"Approved\" )", MONEY, "Value of approved change orders submitted in the selection.")
m("Change Orders", "Pending Change Orders", """
VAR _end = [Period End]
VAR _jobs = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 1 )
RETURN
    CALCULATE (
        SUM ( 'fct_Change Order'[Revenue Amount] ),
        'fct_Change Order'[Change Order Status] = "Pending",
        KEEPFILTERS ( _jobs ),
        REMOVEFILTERS ( 'dim_Date' ),
        'dim_Date'[Date] <= _end
    )""", MONEY, "Value of change orders awaiting approval on open jobs.")
m("Change Orders", "Completed Jobs Pending Change Orders", """
VAR _end = [Period End]
VAR _jobs = FILTER ( VALUES ( 'dim_Project'[Project Key] ), [Open Job Flag] = 0 )
RETURN
    CALCULATE (
        SUM ( 'fct_Change Order'[Revenue Amount] ),
        'fct_Change Order'[Change Order Status] = "Pending",
        KEEPFILTERS ( _jobs ),
        REMOVEFILTERS ( 'dim_Date' ),
        'dim_Date'[Date] <= _end
    )""", MONEY, "Value of change orders still pending on jobs already completed.")
m("Change Orders", "Change Order Count", "COUNTROWS ( 'fct_Change Order' )", INT, "Number of change orders submitted.")
m("Change Orders", "Change Order Value", "SUM ( 'fct_Change Order'[Revenue Amount] )", MONEY, "Value of change orders submitted, all statuses.")

m("Portfolio", "Open Job Flag", """
VAR _end = [Period End]
VAR _lastMonth = CALCULATE ( MAX ( 'fct_Progress'[Month Date] ), REMOVEFILTERS ( 'dim_Date' ) )
RETURN
    IF (
        HASONEVALUE ( 'dim_Project'[Project Key] ),
        IF ( SELECTEDVALUE ( 'dim_Project'[Project Status] ) <> "Completed" || EOMONTH ( _lastMonth, 0 ) > _end, 1, 0 )
    )""", "0", "1 when the project was not yet completed at the end of the selection: its status is not Completed, or its last progress month falls later.", True)
m("Portfolio", "Open Projects With Activity", "COUNTROWS ( FILTER ( VALUES ( 'dim_Project'[Project Key] ), NOT ISBLANK ( [Revenue] ) && [Open Job Flag] = 1 ) ) + 0", INT, "Open projects that earned revenue in the selection.")
m("Portfolio", "Projects With Activity", "COUNTROWS ( FILTER ( VALUES ( 'dim_Project'[Project Key] ), NOT ISBLANK ( [Revenue] ) ) )", INT, "Projects that earned revenue in the selection.")
m("Portfolio", "Projects At Risk", """
COUNTROWS (
    FILTER (
        VALUES ( 'dim_Project'[Project Key] ),
        NOT ISBLANK ( [Revenue] )
            && [Open Job Flag] = 1
            && ( [CPI To Date] < 0.95 || [SPI To Date] < 0.90 )
    )
) + 0""", INT, "Open projects with revenue in the selection and cumulative CPI under 0.95 or SPI under 0.90.")
m("Portfolio", "Project Health Text", """
IF (
    HASONEVALUE ( 'dim_Project'[Project Key] ) && NOT ISBLANK ( [Revenue] ),
    VAR _c = [CPI To Date]
    VAR _s = [SPI To Date]
    RETURN
        SWITCH (
            TRUE (),
            [Open Job Flag] = 0, "Completed",
            _c < 0.95 || _s < 0.90, "At risk",
            _c < 0.98 || _s < 0.95, "Watch",
            "On track"
        )
)""", TEXT, "Completed, or for open jobs At risk, Watch or On track from cumulative CPI and SPI.")
m("Portfolio", "Revenue Rank", "IF ( HASONEVALUE ( 'dim_Company'[Company] ) && NOT ISBLANK ( [Revenue] ), RANKX ( ALLSELECTED ( 'dim_Company'[Company] ), [Revenue] ) )", INT, "Rank of the company by revenue within the selection.")

# safety
m("Safety", "Labor Hours", "SUM ( 'fct_Timesheet'[Hours Worked] )", INT, "Hours worked.")
m("Safety", "Safety Events", "COUNTROWS ( 'fct_Safety Event' )", INT, "All recorded safety events.")
m("Safety", "Recordable Incidents", "CALCULATE ( COUNTROWS ( 'fct_Safety Event' ), KEEPFILTERS ( 'dim_Event Type'[Is Recordable] = 1 ) ) + 0", INT, "OSHA-style recordable cases.")
m("Safety", "DART Cases", "CALCULATE ( COUNTROWS ( 'fct_Safety Event' ), KEEPFILTERS ( 'dim_Event Type'[Is DART] = 1 ) ) + 0", INT, "Cases with days away, restriction or transfer.")
m("Safety", "Lost Time Cases", "CALCULATE ( COUNTROWS ( 'fct_Safety Event' ), KEEPFILTERS ( 'dim_Event Type'[Is Lost Time] = 1 ) ) + 0", INT, "Cases with days away from work.")
m("Safety", "Other Safety Events", "[Safety Events] - [Recordable Incidents] - [Near Misses]", INT, "Safety events that are neither recordable nor near misses: observations, first aid and property damage.")
m("Safety", "Near Misses", "CALCULATE ( COUNTROWS ( 'fct_Safety Event' ), KEEPFILTERS ( 'dim_Event Type'[Event Type] = \"Near Miss\" ) ) + 0", INT, "Near misses reported.")
m("Safety", "Safety Observations", "CALCULATE ( COUNTROWS ( 'fct_Safety Event' ), KEEPFILTERS ( 'dim_Event Type'[Event Type] = \"Safety Observation\" ) ) + 0", INT, "Proactive safety observations.")
m("Safety", "Days Away", "SUM ( 'fct_Safety Event'[Days Away] )", INT, "Days away from work.")
m("Safety", "TRIR", "DIVIDE ( [Recordable Incidents] * 200000, [Labor Hours] )", RATE, "Total recordable incident rate per 200,000 hours.")
m("Safety", "DART Rate", "DIVIDE ( [DART Cases] * 200000, [Labor Hours] )", RATE, "DART cases per 200,000 hours.")
m("Safety", "LTIR", "DIVIDE ( [Lost Time Cases] * 200000, [Labor Hours] )", RATE, "Lost time incident rate per 200,000 hours.")
m("Safety", "TRIR Rolling 12M", """
VAR _end = [Period End]
RETURN
    IF (
        MIN ( 'dim_Date'[Date] ) <= [As Of Date],
        CALCULATE ( [TRIR], REMOVEFILTERS ( 'dim_Date' ), DATESINPERIOD ( 'dim_Date'[Date], _end, -12, MONTH ) )
    )""", RATE, "TRIR over the 12 months ending at the end of the selection.")
m("Safety", "TRIR PY", """
VAR _asOf = [As Of Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) )
RETURN
    CALCULATE ( [TRIR], DATEADD ( _dates, -1, YEAR ) )""", RATE, "TRIR for the same dates one year earlier.")
m("Safety", "TRIR Target", "IF ( NOT ISBLANK ( [Labor Hours] ), 1.50 )", RATE, "Internal target (synthetic).")
m("Safety", "Near Miss Frequency", "DIVIDE ( [Near Misses] * 200000, [Labor Hours] )", "0.0", "Near misses per 200,000 hours. Higher means more reporting.")
m("Safety", "Leading Indicator Ratio", "DIVIDE ( [Near Misses] + [Safety Observations], [Recordable Incidents] )", "#,##0", "Near misses and observations for every recordable case.")
m("Safety", "Days Since Lost Time", """
VAR _end = [Period End]
VAR _last =
    CALCULATE (
        MAX ( 'fct_Safety Event'[Event Date] ),
        REMOVEFILTERS ( 'dim_Date' ),
        'dim_Date'[Date] <= _end,
        'dim_Event Type'[Is Lost Time] = 1
    )
RETURN
    IF ( NOT ISBLANK ( _last ), DATEDIFF ( _last, _end, DAY ) )""", INT, "Days from the latest lost time case to the end of the selection.")

# quality
m("Quality", "Tests Taken", "SUM ( 'fct_Quality Test'[Tests Taken] )", INT, "Materials tests performed.")
m("Quality", "Tests Passed", "SUM ( 'fct_Quality Test'[Tests Passed] )", INT, "Tests that passed.")
m("Quality", "Pass Rate", "DIVIDE ( [Tests Passed], [Tests Taken] )", PCT, "Share of tests passed.")
m("Quality", "Pass Rate Target", "DIVIDE ( SUMX ( 'dim_Test Type', 'dim_Test Type'[Target Pass Rate] * [Tests Taken] ), [Tests Taken] )", PCT, "Target pass rate weighted by the mix of tests taken.")
m("Quality", "Pass Rate vs Target", "IF ( NOT ISBLANK ( [Pass Rate] ), ( [Pass Rate] - [Pass Rate Target] ) * 100 )", "+0.0 \\p\\t\\s;-0.0 \\p\\t\\s;0.0 \\p\\t\\s", "Test pass rate less the weighted target, in percentage points.")
m("Quality", "NCRs Opened", "COUNTROWS ( 'fct_Nonconformance' )", INT, "Nonconformance reports opened in the selection.")
m("Quality", "NCRs Closed", """
CALCULATE (
    COUNTROWS ( 'fct_Nonconformance' ),
    USERELATIONSHIP ( 'fct_Nonconformance'[Closed Date], 'dim_Date'[Date] ),
    NOT ISBLANK ( 'fct_Nonconformance'[Closed Date] )
)""", INT, "Reports closed in the selection, using the inactive relationship on Closed Date.")
m("Quality", "Open NCRs", """
VAR _end = [Period End]
RETURN
    CALCULATE (
        COUNTROWS ( 'fct_Nonconformance' ),
        REMOVEFILTERS ( 'dim_Date' ),
        'fct_Nonconformance'[Opened Date] <= _end,
        FILTER ( ALL ( 'fct_Nonconformance'[Closed Date] ), ISBLANK ( 'fct_Nonconformance'[Closed Date] ) || 'fct_Nonconformance'[Closed Date] > _end )
    ) + 0""", INT, "Reports still open at the end of the selection.")
m("Quality", "Avg Days To Close NCR", """
CALCULATE (
    AVERAGEX ( 'fct_Nonconformance', DATEDIFF ( 'fct_Nonconformance'[Opened Date], 'fct_Nonconformance'[Closed Date], DAY ) ),
    USERELATIONSHIP ( 'fct_Nonconformance'[Closed Date], 'dim_Date'[Date] ),
    NOT ISBLANK ( 'fct_Nonconformance'[Closed Date] )
)""", "0.0", "Average days from open to close for reports closed in the selection.")
m("Quality", "Rework Cost", "SUM ( 'fct_Nonconformance'[Rework Cost] )", MONEY, "Cost to correct nonconforming work.")
m("Quality", "Rework % of Cost", "DIVIDE ( [Rework Cost], [Actual Cost] )", "0.00%", "Rework cost as a share of actual cost.")

# equipment
m("Equipment", "Available Hours", "SUM ( 'fct_Equipment Usage'[Available Hours] )", INT, "Hours assets could have worked.")
m("Equipment", "Operating Hours", "SUM ( 'fct_Equipment Usage'[Operating Hours] )", INT, "Hours assets worked.")
m("Equipment", "Idle Hours", "SUM ( 'fct_Equipment Usage'[Idle Hours] )", INT, "Available hours without work.")
m("Equipment", "Downtime Hours", "SUM ( 'fct_Equipment Usage'[Downtime Hours] )", INT, "Hours down for repair.")
m("Equipment", "Utilization %", "DIVIDE ( [Operating Hours], [Available Hours] )", PCT, "Operating hours as a share of available hours.")
m("Equipment", "Idle %", "DIVIDE ( [Idle Hours], [Available Hours] )", PCT, "Idle share of available hours.")
m("Equipment", "Downtime %", "DIVIDE ( [Downtime Hours], [Available Hours] )", PCT, "Down share of available hours.")
m("Equipment", "Utilization Target", "0.62", PCT, "Internal target (synthetic).")
m("Equipment", "Maintenance Cost", "SUM ( 'fct_Equipment Usage'[Maintenance Cost] )", MONEY, "Repair and maintenance cost.")
m("Equipment", "Maintenance Cost per Operating Hour", "DIVIDE ( [Maintenance Cost], [Operating Hours] )", r"\$#,##0.00", "Maintenance cost divided by operating hours.")
m("Equipment", "Fleet Count", "DISTINCTCOUNT ( 'fct_Equipment Usage'[Equipment Key] )", INT, "Assets with activity in the selection.")

# plants
m("Materials", "Tons Produced", "SUM ( 'fct_Plant Production'[Produced Tons] )", INT, "Plant output in tons.")
m("Materials", "Tons Planned", "SUM ( 'fct_Plant Production'[Planned Tons] )", INT, "Planned output in tons.")
m("Materials", "Plan Attainment %", "DIVIDE ( [Tons Produced], [Tons Planned] )", PCT, "Actual output against plan.")
m("Materials", "Tons Produced PY", """
VAR _asOf = [As Of Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) )
RETURN
    CALCULATE ( [Tons Produced], DATEADD ( _dates, -1, YEAR ) )""", INT, "Output for the same dates one year earlier.")
m("Materials", "Tons YoY %", "DIVIDE ( [Tons Produced] - [Tons Produced PY], [Tons Produced PY] )", SPCT, "Change in output against the prior year.")
m("Materials", "RAP Content %", """
CALCULATE (
    DIVIDE ( SUM ( 'fct_Plant Production'[RAP Tons] ), [Tons Produced] ),
    KEEPFILTERS ( 'dim_Material'[Material Group] = "Asphalt Mix" )
)""", PCT, "Reclaimed asphalt pavement as a share of asphalt mix produced.")
m("Materials", "Reject Rate", "DIVIDE ( SUM ( 'fct_Plant Production'[Rejected Tons] ), [Tons Produced] )", "0.00%", "Rejected tons as a share of output.")
m("Materials", "Tons per Run Hour", "DIVIDE ( [Tons Produced], SUM ( 'fct_Plant Production'[Run Hours] ) )", "#,##0.0", "Production rate while running.")
m("Materials", "Plant Uptime %", "DIVIDE ( SUM ( 'fct_Plant Production'[Run Hours] ), SUM ( 'fct_Plant Production'[Scheduled Hours] ) )", PCT, "Run hours as a share of scheduled hours.")
m("Materials", "Material Sales", "SUM ( 'fct_Plant Production'[Material Sales] )", MONEY, "Value of plant output. Not included in contract revenue.")
m("Materials", "Material Margin %", "DIVIDE ( [Material Sales] - SUM ( 'fct_Plant Production'[Material Cost] ), [Material Sales] )", PCT, "Margin on plant output.")

# workforce
m("Workforce", "Overtime Hours", "SUM ( 'fct_Timesheet'[Overtime Hours] )", INT, "Overtime hours.")
m("Workforce", "Overtime %", "DIVIDE ( [Overtime Hours], [Labor Hours] )", PCT, "Overtime share of hours.")
m("Workforce", "Headcount", """
VAR _end = [Period End]
RETURN
    CALCULATE (
        LASTNONBLANKVALUE ( 'dim_Date'[Date], SUM ( 'fct_Timesheet'[Headcount] ) ),
        KEEPFILTERS ( 'dim_Date'[Date] <= _end )
    )""", INT, "Semi-additive: headcount in the latest month of the selection.")
m("Workforce", "Average Headcount", "AVERAGEX ( VALUES ( 'dim_Date'[Month Start] ), CALCULATE ( SUM ( 'fct_Timesheet'[Headcount] ) ) )", INT, "Average monthly headcount over the selection.")
m("Workforce", "Burdened Labor Cost", "SUMX ( 'dim_Craft', 'dim_Craft'[Burdened Hourly Rate] * [Labor Hours] )", MONEY, "Hours times burdened rate. Not available to the Field Operations role.")
m("Workforce", "Revenue per Labor Hour", "DIVIDE ( [Revenue], [Labor Hours] )", r"\$#,##0", "Revenue earned for each hour worked.")

# ---------------- presentation helpers ----------------
GOOD, BAD, WARN, MUTED = "#1B7F4B", "#C0392B", "#9A6B00", "#5B7274"
m("Display", "Data Through Text", 'FORMAT ( [As Of Date], "mmm d, yyyy" )', TEXT, "Data-through date as text.")
m("Display", "Selection Text", """
VAR _year = IF ( ISFILTERED ( 'dim_Date'[Year] ), CONCATENATEX ( VALUES ( 'dim_Date'[Year] ), 'dim_Date'[Year], ", ", 'dim_Date'[Year] ), "All years" )
VAR _month =
    IF ( ISFILTERED ( 'dim_Date'[Month] ), " (" & CONCATENATEX ( VALUES ( 'dim_Date'[Month] ), 'dim_Date'[Month], ", ", CALCULATE ( MIN ( 'dim_Date'[Month Number] ) ) ) & ")" )
VAR _co =
    SWITCH (
        TRUE (),
        NOT ISFILTERED ( 'dim_Company' ), "All companies",
        COUNTROWS ( VALUES ( 'dim_Company'[Company] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Company'[Company] ), 'dim_Company'[Company], ", " ),
        COUNTROWS ( VALUES ( 'dim_Company'[Company] ) ) & " companies"
    )
VAR _f0 =
    IF ( ISFILTERED ( 'dim_Project'[Market Sector] ), "   |   Sector: " & IF ( COUNTROWS ( VALUES ( 'dim_Project'[Market Sector] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Project'[Market Sector] ), 'dim_Project'[Market Sector], ", ", 'dim_Project'[Market Sector] ), COUNTROWS ( VALUES ( 'dim_Project'[Market Sector] ) ) & " selected" ) )
VAR _f1 =
    IF ( ISFILTERED ( 'dim_Project'[Project Status] ), "   |   Status: " & IF ( COUNTROWS ( VALUES ( 'dim_Project'[Project Status] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Project'[Project Status] ), 'dim_Project'[Project Status], ", ", 'dim_Project'[Project Status] ), COUNTROWS ( VALUES ( 'dim_Project'[Project Status] ) ) & " selected" ) )
VAR _f2 =
    IF ( ISFILTERED ( 'dim_Project'[Contract Type] ), "   |   Contract: " & IF ( COUNTROWS ( VALUES ( 'dim_Project'[Contract Type] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Project'[Contract Type] ), 'dim_Project'[Contract Type], ", ", 'dim_Project'[Contract Type] ), COUNTROWS ( VALUES ( 'dim_Project'[Contract Type] ) ) & " selected" ) )
VAR _f3 =
    IF ( ISFILTERED ( 'dim_Project'[Project Manager] ), "   |   Manager: " & IF ( COUNTROWS ( VALUES ( 'dim_Project'[Project Manager] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Project'[Project Manager] ), 'dim_Project'[Project Manager], ", ", 'dim_Project'[Project Manager] ), COUNTROWS ( VALUES ( 'dim_Project'[Project Manager] ) ) & " selected" ) )
VAR _f4 =
    IF ( ISFILTERED ( 'dim_Test Type'[Material Family] ), "   |   Material family: " & IF ( COUNTROWS ( VALUES ( 'dim_Test Type'[Material Family] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Test Type'[Material Family] ), 'dim_Test Type'[Material Family], ", ", 'dim_Test Type'[Material Family] ), COUNTROWS ( VALUES ( 'dim_Test Type'[Material Family] ) ) & " selected" ) )
VAR _f5 =
    IF ( ISFILTERED ( 'fct_Nonconformance'[Severity] ), "   |   Severity: " & IF ( COUNTROWS ( VALUES ( 'fct_Nonconformance'[Severity] ) ) <= 2, CONCATENATEX ( VALUES ( 'fct_Nonconformance'[Severity] ), 'fct_Nonconformance'[Severity], ", ", 'fct_Nonconformance'[Severity] ), COUNTROWS ( VALUES ( 'fct_Nonconformance'[Severity] ) ) & " selected" ) )
VAR _f6 =
    IF ( ISFILTERED ( 'dim_Equipment'[Equipment Class] ), "   |   Class: " & IF ( COUNTROWS ( VALUES ( 'dim_Equipment'[Equipment Class] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Equipment'[Equipment Class] ), 'dim_Equipment'[Equipment Class], ", ", 'dim_Equipment'[Equipment Class] ), COUNTROWS ( VALUES ( 'dim_Equipment'[Equipment Class] ) ) & " selected" ) )
VAR _f7 =
    IF ( ISFILTERED ( 'dim_Equipment'[Ownership] ), "   |   Ownership: " & IF ( COUNTROWS ( VALUES ( 'dim_Equipment'[Ownership] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Equipment'[Ownership] ), 'dim_Equipment'[Ownership], ", ", 'dim_Equipment'[Ownership] ), COUNTROWS ( VALUES ( 'dim_Equipment'[Ownership] ) ) & " selected" ) )
VAR _f8 =
    IF ( ISFILTERED ( 'dim_Plant'[Plant Type] ), "   |   Plant type: " & IF ( COUNTROWS ( VALUES ( 'dim_Plant'[Plant Type] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Plant'[Plant Type] ), 'dim_Plant'[Plant Type], ", ", 'dim_Plant'[Plant Type] ), COUNTROWS ( VALUES ( 'dim_Plant'[Plant Type] ) ) & " selected" ) )
VAR _f9 =
    IF ( ISFILTERED ( 'dim_Material'[Material Group] ), "   |   Material group: " & IF ( COUNTROWS ( VALUES ( 'dim_Material'[Material Group] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Material'[Material Group] ), 'dim_Material'[Material Group], ", ", 'dim_Material'[Material Group] ), COUNTROWS ( VALUES ( 'dim_Material'[Material Group] ) ) & " selected" ) )
VAR _f10 =
    IF ( ISFILTERED ( 'dim_Craft'[Craft Group] ), "   |   Craft group: " & IF ( COUNTROWS ( VALUES ( 'dim_Craft'[Craft Group] ) ) <= 2, CONCATENATEX ( VALUES ( 'dim_Craft'[Craft Group] ), 'dim_Craft'[Craft Group], ", ", 'dim_Craft'[Craft Group] ), COUNTROWS ( VALUES ( 'dim_Craft'[Craft Group] ) ) & " selected" ) )
VAR _f11 =
    IF ( ISFILTERED ( 'fct_Safety Event'[Incident Cause] ), "   |   Cause: " & IF ( COUNTROWS ( VALUES ( 'fct_Safety Event'[Incident Cause] ) ) <= 2, CONCATENATEX ( VALUES ( 'fct_Safety Event'[Incident Cause] ), 'fct_Safety Event'[Incident Cause], ", ", 'fct_Safety Event'[Incident Cause] ), COUNTROWS ( VALUES ( 'fct_Safety Event'[Incident Cause] ) ) & " selected" ) )
VAR _view = SELECTEDVALUE ( 'Time View'[Time View], "Current" )
RETURN
    _year & _month & "   |   " & _co & _f0 & _f1 & _f2 & _f3 & _f4 & _f5 & _f6 & _f7 & _f8 & _f9 & _f10 & _f11 & "   |   Time view: " & _view""", TEXT, "Describes the active slicer selections, shown under each page title.")


def delta(name, expr, kind, desc, invert=False, suffix="vs prior year"):
    gate = "HASONEVALUE ( 'dim_Date'[Year] ) && " if suffix == "vs prior year" else ""
    up, dn = ("▲", "▼")
    if kind == "pct":
        body = f'FORMAT ( ABS ( _v ), "0.0%" )'
    elif kind == "points":      # the value is already in percentage points
        body = f'FORMAT ( ABS ( _v ), "0.0" ) & " pts"'
    elif kind == "pts":
        body = f'FORMAT ( ABS ( _v ) * 100, "0.0" ) & " pts"'
    else:
        body = f'FORMAT ( ABS ( _v ), "0.00" )'
    m("Display\\KPI Text", f"{name} Delta Text", f"""
VAR _v = {expr}
RETURN
    IF ( {gate}NOT ISBLANK ( _v ), IF ( _v >= 0, "{up} ", "{dn} " ) & {body} & " {suffix}" )""", TEXT, desc)
    good = "_v <= 0" if invert else "_v >= 0"
    m("Display\\KPI Color", f"{name} Delta Color", f"""
VAR _v = {expr}
RETURN
    IF ( ISBLANK ( _v ), "{MUTED}", IF ( {good}, "{GOOD}", "{BAD}" ) )""", TEXT, f"Font color for the {name} comparison: green when favorable, red when not, gray when there is nothing to compare.")


delta("Revenue", "[Revenue YoY %]", "pct", "Revenue change against the prior year, as a short sentence.")
delta("Margin", "IF ( NOT ISBLANK ( [Gross Margin % PY] ), [Gross Margin %] - [Gross Margin % PY] )", "pts", "Gross margin change in points.")
delta("CPI", "IF ( NOT ISBLANK ( [CPI] ), [CPI] - 1 )", "num", "CPI against the 1.00 baseline.", suffix="vs 1.00")
delta("SPI", "IF ( NOT ISBLANK ( [SPI] ), [SPI] - 1 )", "num", "SPI against the 1.00 baseline.", suffix="vs 1.00")
delta("TRIR", "IF ( NOT ISBLANK ( [TRIR PY] ), [TRIR] - [TRIR PY] )", "num", "TRIR change against the prior year. Lower is better.", invert=True)
delta("Pass Rate", "[Pass Rate vs Target]", "points", "Pass rate against target in points.", suffix="vs target")
delta("Utilization", "IF ( NOT ISBLANK ( [Utilization %] ), [Utilization %] - [Utilization Target] )", "pts", "Utilization against target in points.", suffix="vs target")
delta("Tons", "[Tons YoY %]", "pct", "Output change against the prior year.")
delta("Plan Attainment", "IF ( NOT ISBLANK ( [Plan Attainment %] ), [Plan Attainment %] - 1 )", "pct", "Output against plan.", suffix="vs plan")
delta("Margin Fade", "[Margin Fade]", "points", "Forecast margin against margin at award.", suffix="vs award")
delta("Open Jobs Margin Fade", "[Open Jobs Margin Fade]", "points", "Forecast margin against margin at award, open jobs.", suffix="vs award")


def note(name, dax, desc):
    m("Display\\KPI Text", name, dax, TEXT, desc)


note("Backlog Note Text", 'IF ( NOT ISBLANK ( [Backlog Months] ), FORMAT ( [Backlog Months], "0.0" ) & " months of revenue" )', "Backlog expressed in months.")
note("Risk Note Text", '"of " & FORMAT ( [Open Projects With Activity], "#,##0" ) & " open. CPI under 0.95, SPI under 0.90."', "Number of open jobs the at-risk count is drawn from.")
note("DART Note Text", 'FORMAT ( [DART Cases], "#,##0" ) & " DART cases, " & FORMAT ( [Labor Hours] / 1000000, "0.00" ) & "M hrs"', "Case count and hours behind the DART rate.")
note("Lost Time Note Text", 'FORMAT ( [Lost Time Cases], "#,##0" ) & " cases, " & FORMAT ( [Days Away] + 0, "#,##0" ) & " days away"', "Lost time cases and days away behind the lost time rate.")
note("Leading Note Text", 'FORMAT ( [Near Misses], "#,##0" ) & " near misses reported"', "Near miss count shown under the near miss frequency.")
note("Tests Note Text", 'FORMAT ( [Tests Passed], "#,##0" ) & " of " & FORMAT ( [Tests Taken], "#,##0" ) & " passed"', "Tests passed out of tests taken.")
note("NCR Note Text", 'FORMAT ( [NCRs Opened], "#,##0" ) & " opened, " & FORMAT ( [NCRs Closed], "#,##0" ) & " closed"', "Nonconformance reports opened and closed in the selection.")
note("Rework Note Text", 'FORMAT ( [Rework % of Cost], "0.00%" ) & " of actual cost"', "Rework cost as a share of actual cost, as a sentence.")
note("Close Note Text", '"reports closed in period"', "Says which reports the average days to close covers.")
note("Fleet Note Text", 'FORMAT ( [Fleet Count], "#,##0" ) & " assets active"', "Number of assets with activity.")
note("Downtime Note Text", 'FORMAT ( [Downtime Hours], "#,##0" ) & " hours down"', "Hours lost to repair.")
note("RAP Note Text", '"asphalt mix only"', "Says that recycled content covers asphalt mix only.")
note("Uptime Note Text", 'FORMAT ( [Tons per Run Hour], "#,##0" ) & " tons per run hour"', "Production rate, in tons per run hour.")
note("Overtime Note Text", 'FORMAT ( [Overtime Hours], "#,##0" ) & " overtime hours"', "Overtime hours shown under total labor hours.")
note("Headcount Note Text", '"latest month in period"', "Says that headcount is taken from the latest month.")
note("Average Headcount Note Text", '"monthly average in period"', "Says that average headcount is a monthly mean.")
note("Productivity Note Text", 'FORMAT ( [Earned Value] / [Labor Hours], "$#,##0" ) & " earned value per hour"', "Earned value for each labor hour.")
note("Pending CO Note Text", 'VAR _v = [Completed Jobs Pending Change Orders] RETURN IF ( _v > 0, "+" & FORMAT ( _v / 1000000, "$#,##0.0" ) & "M on completed jobs", "awaiting owner approval" )', "Pending value left out of the card because the job is completed.")
note("Earned Value Note Text", '"CPI " & FORMAT ( [CPI], "0.00" ) & ", SPI " & FORMAT ( [SPI], "0.00" )', "CPI and SPI shown under earned value.")
note("Project Title Text", "SELECTEDVALUE ( 'dim_Project'[Project Name], \"All projects (drill through from Cost & Schedule)\" )", "Name of the project on the drill-through page.")
note("TCPI Note Text", '"needed on open work"', "Explains what the TCPI value asks of open jobs.")
note("Underbilled Note Text", 'VAR _v = [Completed Jobs Under Billed] RETURN IF ( _v > 0, "+" & FORMAT ( _v / 1000000, "$#,##0.0" ) & "M on completed jobs", "earned but not yet billed" )', "Under-billing left out of the card because the job is completed.")

for nm, expr, good, warn in [("CPI", "[CPI To Date]", 0.98, 0.95), ("SPI", "[SPI To Date]", 0.95, 0.90)]:
    m("Display\\KPI Color", f"{nm} Status Color", f"""
VAR _v = {expr}
RETURN
    SWITCH ( TRUE (), ISBLANK ( _v ), BLANK (), _v >= {good}, "#E3F3E9", _v >= {warn}, "#F6E3D6", "#FBE0DC" )""", TEXT, {"CPI": "Cell shading for cost performance to date: green from 0.98, yellow from 0.95, red below.", "SPI": "Cell shading for schedule performance to date: green from 0.95, yellow from 0.90, red below."}[nm])
m("Display\\KPI Color", "Health Status Color", """
SWITCH ( [Project Health Text], "At risk", "#FBE0DC", "Watch", "#F6E3D6", "On track", "#E3F3E9" )""", TEXT, "Cell shading that matches the health label. Completed jobs are not shaded.")
m("Display\\KPI Color", "Utilization Bar Color", 'IF ( [Utilization %] >= [Utilization Target], "#0B4A6A", "#B8743A" )', TEXT, "Navy at or above target utilization, amber below.")
m("Display\\KPI Color", "Pass Rate Bar Color", 'IF ( [Pass Rate vs Target] >= 0, "#0B4A6A", "#B8743A" )', TEXT, "Navy at or above target pass rate, amber below.")
m("Display\\KPI Color", "Margin Fade Bar Color", f'IF ( [Margin Fade] >= 0, "{GOOD}", "{BAD}" )', TEXT, "Green for margin gain, red for fade.")

m("Display\\Headlines", "Pass Rate Chart Title", """
VAR _below = COUNTROWS ( FILTER ( VALUES ( 'dim_Test Type'[Test Type] ), [Pass Rate vs Target] < 0 ) ) + 0
RETURN
    "Pass rate vs target by test, in points" & IF ( _below = 0, " (none below)", " (" & _below & " below, in amber)" )""", TEXT, "Title of the pass rate chart, saying how many tests are below target.")
m("Display\\Headlines", "Executive Headline Text", """
VAR _revenue = [Revenue]
VAR _yoy = IF ( HASONEVALUE ( 'dim_Date'[Year] ), [Revenue YoY %] )
VAR _margin = IF ( NOT ISBLANK ( _yoy ), [Gross Margin %] - [Gross Margin % PY] )
VAR _risk = [Projects At Risk]
VAR _byCompany = ADDCOLUMNS ( VALUES ( 'dim_Company'[Company] ), "@risk", [Projects At Risk] )
VAR _most = MAXX ( _byCompany, [@risk] )
VAR _leaders = FILTER ( _byCompany, [@risk] = _most )
VAR _where =
    IF (
        _risk > 1 && COUNTROWS ( _byCompany ) > 1 && COUNTROWS ( _leaders ) <= 2,
        ", most at " & CONCATENATEX ( _leaders, 'dim_Company'[Company], " and ", 'dim_Company'[Company] ) & " (" & _most & IF ( COUNTROWS ( _leaders ) > 1, " each)", ")" )
    )
VAR _change =
    IF (
        NOT ISBLANK ( _yoy ),
        "Contract revenue " & IF ( _yoy >= 0, "up ", "down " ) & FORMAT ( ABS ( _yoy ), "0.0%" )
            & IF ( ( _yoy >= 0 ) = ( _margin >= 0 ), " and", " but" )
            & " margin " & IF ( _margin >= 0, "up ", "down " ) & FORMAT ( ABS ( _margin ) * 100, "0.0" ) & " pts",
        "Contract revenue " & FORMAT ( _revenue / 1000000, "$#,##0.0" ) & "M"
    )
RETURN
    IF (
        NOT ISBLANK ( _revenue ),
        _change & ". " & IF ( _risk = 0, "No open jobs at risk", _risk & IF ( _risk = 1, " open job", " open jobs" ) & " at risk" & _where ) & "."
    )""", TEXT, "Says how revenue and margin moved and where the open at-risk jobs are.")

# ---------------- calculation groups ----------------
PASS = """VAR _name = SELECTEDMEASURENAME ()
VAR _passThrough =
    RIGHT ( _name, 4 ) = "Text" || RIGHT ( _name, 5 ) = "Color" || _name IN { "As Of Date", "Period End", "Dictionary Check", "Open Job Flag", "Pass Rate Chart Title" }
VAR _asOf = [As Of Date]
VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) )
RETURN
    IF (
        _passThrough,
        SELECTEDMEASURE (),
"""


def item(expr):
    return PASS + "        " + expr + "\n    )"


PYX = "CALCULATE ( SELECTEDMEASURE (), DATEADD ( _dates, -1, YEAR ) )"
CG = [
    dict(name="Time View", precedence=20, desc="Calculation group: applies a time view to any measure on the page. Text and color measures pass through unchanged.", items=[
        ("Current", "SELECTEDMEASURE ()", None, "The measure as filtered."),
        ("MTD", item("CALCULATE ( SELECTEDMEASURE (), DATESMTD ( _dates ) )"), None, "Month to date."),
        ("QTD", item("CALCULATE ( SELECTEDMEASURE (), DATESQTD ( _dates ) )"), None, "Quarter to date."),
        ("YTD", item("CALCULATE ( SELECTEDMEASURE (), DATESYTD ( _dates ) )"), None, "Year to date."),
        ("Prior Year (Jan to Nov 2025)", item(PYX), None, "Same dates one year earlier."),
        ("YoY Change", item(f"VAR _cur = SELECTEDMEASURE ()\n        VAR _py = {PYX}\n        RETURN IF ( NOT ISBLANK ( _py ), _cur - _py )"), None, "Current less prior year."),
        ("YoY %", item(f"VAR _py = {PYX}\n        RETURN DIVIDE ( SELECTEDMEASURE () - _py, _py )"), 'IF ( RIGHT ( SELECTEDMEASURENAME (), 4 ) = "Text" || RIGHT ( SELECTEDMEASURENAME (), 5 ) = "Color", SELECTEDMEASUREFORMATSTRING (), "+0.0%;-0.0%;0.0%" )', "Percent change against the prior year."),
        ("Rolling 12M", item("CALCULATE ( SELECTEDMEASURE (), DATESINPERIOD ( 'dim_Date'[Date], MAXX ( _dates, 'dim_Date'[Date] ), -12, MONTH ) )"), None, "Twelve months ending at the end of the selection."),
    ]),
    dict(name="Trend Mode", precedence=10, desc="Calculation group: switches trend charts between monthly values, cumulative year to date and a three-month rolling average.", items=[
        ("Monthly", "SELECTEDMEASURE ()", None, "Value for each month."),
        ("Cumulative YTD", item("CALCULATE ( SELECTEDMEASURE (), DATESYTD ( _dates ) )"), None, "Running total from January."),
        ("Rolling 3M Avg", item("IF (\n            NOT ISEMPTY ( _dates ),\n            CALCULATE (\n                AVERAGEX ( VALUES ( 'dim_Date'[Month Start] ), SELECTEDMEASURE () ),\n                DATESINPERIOD ( 'dim_Date'[Date], MAXX ( _dates, 'dim_Date'[Date] ), -3, MONTH )\n            )\n        )"), None, "Average of the last three months."),
    ]),
]

# ---------------- security roles ----------------
COMPANY_FILTER = "'{t}'[Company Key] IN CALCULATETABLE ( VALUES ( 'User Access'[Company Key] ), 'User Access'[User Email] = USERPRINCIPALNAME () )"
ROLES = [
    dict(name="Company Manager", desc="Dynamic row-level security. A user sees only the companies listed for their sign-in name in User Access.",
         rows={t_: COMPANY_FILTER.format(t=t_) for t_ in ["dim_Company", "dim_Project", "dim_Equipment", "dim_Plant"]}, ols={}),
    dict(name="Southeast Region", desc="Static row-level security for the Southeast region.",
         rows={"dim_Company": "'dim_Company'[Region] = \"Southeast\"", "dim_Project": "'dim_Project'[Company Key] IN CALCULATETABLE ( VALUES ( 'dim_Company'[Company Key] ), 'dim_Company'[Region] = \"Southeast\" )", "dim_Equipment": "'dim_Equipment'[Company Key] IN CALCULATETABLE ( VALUES ( 'dim_Company'[Company Key] ), 'dim_Company'[Region] = \"Southeast\" )", "dim_Plant": "'dim_Plant'[Company Key] IN CALCULATETABLE ( VALUES ( 'dim_Company'[Company Key] ), 'dim_Company'[Region] = \"Southeast\" )"}, ols={}),
    dict(name="Field Operations", desc="Object-level security: hides burdened pay rates, and with them any measure that depends on them.",
         rows={}, ols={"dim_Craft": ["Burdened Hourly Rate"]}),
]


# ---------------- OwenCore additions ----------------
import story  # noqa: E402,F401
import drawings  # noqa: E402,F401

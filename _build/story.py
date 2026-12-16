"""OwenCore additions to the model: the Evidence table, proof measures and the drawing measures.

Every drawing measure returns an SVG picture as a data URI, shown in a native image visual.
Markup is plain SVG with single-quoted attributes. {{ DAX }} inside the markup is live: the text is
evaluated by the model, so numbers on the drawings come from measures and follow filters.
Colour tokens look like @Y@ and are replaced here. Avoid & and < in live text.
"""
import re
import model as md

C = {"BG": "#0E1A1C", "SURF": "#14262A", "SURF2": "#1B3035", "LINE": "#24393D", "INK": "#EFEAE1", "MUTED": "#9FB0AE",
     "Y": "#E08A4B", "BLUE": "#6CB4EE", "RED": "#FF6B5E", "GREEN": "#4ADE9A", "DIM": "#6E7480"}
FONT = "Georgia,Segoe UI,sans-serif"
MONO = "Cascadia Mono,Consolas,monospace"
IMAGE = set()      # measure names that return an image (dataCategory ImageUrl)
DRAW = []          # (measure name, width, height, alt) for the report builder
DRAW_ALT = {}      # measure name -> alt text


def tok(s):
    for k, v in C.items():
        s = s.replace(f"@{k}@", v)
    return s


def literal(text):
    return ['"' + text[i:i + 2500].replace('"', '""') + '"' for i in range(0, len(text), 2500)] or ['""']


def compile_markup(body):
    body = tok(re.sub(r">\s+<", "><", body.strip()))
    parts = re.split(r"\{\{(.*?)\}\}", body, flags=re.S)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            if p:
                out += literal(p)
        else:
            out.append("(" + p.strip() + ")")
    return "\n        & ".join(out)


def draw(name, w, h, body, desc, alt, vars_="", font=FONT):
    """A drawing measure. alt is the picture's alt text."""
    dax = f"""{vars_.strip()}
VAR _svg =
    "<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' font-family='{font}'>"
        & {compile_markup(body)}
        & "</svg>"
RETURN
    "data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( _svg, "%", "%25" ), "#", "%23" )""".lstrip("\n")
    md.m("Drawings", name, dax, None, desc)
    IMAGE.add(name)
    DRAW.append((name, w, h, alt))
    DRAW_ALT[name] = alt


# ---------------------------------------------------------------- Evidence table
md.table("Evidence", "evidence.csv",
         "Results of the checks run against this model: reconciliation tests, security tests, pipeline stages and timed queries. Written by the project's test scripts, one row per check.", [
             ("Row Order", "int", "Sort order of the rows.", {"f": "0"}),
             ("Check Group", "text", "Test, Security, Pipeline or Speed.", {}),
             ("Item", "text", "Name of the check, role, stage or timed query.", {}),
             ("Detail", "text", "What was checked and how.", {}),
             ("Expected", "text", "The value worked out from the source files, or the rule.", {}),
             ("Actual", "text", "The value the model returned.", {}),
             ("Result", "text", "Pass, Fail or Not run.", {}),
             ("Milliseconds", "dec", "Time taken by a timed query, in milliseconds. Blank for other checks.", {"f": "#,0", "h": True}),
             ("Run Date", "text", "Date the check was run.", {}),
         ], kind="Documentation")

EV = "'Evidence'"
md.m("Proof", "Checks Run", f"CALCULATE ( COUNTROWS ( {EV} ), REMOVEFILTERS ( {EV} ), {EV}[Check Group] = \"Test\" )", "#,##0",
     "Number of reconciliation checks recorded in the Evidence table.")
md.m("Proof", "Pipeline Run Text", "CALCULATE ( CONCATENATEX ( VALUES ( 'Evidence'[Run Date] ), 'Evidence'[Run Date], \", \" ), REMOVEFILTERS ( 'Evidence' ), 'Evidence'[Check Group] = \"Pipeline\" )", None, "Dates the pipeline stages were run by hand, from the Evidence table. More than one date means some stages were run on a later day.")
md.m("Proof", "Build Stamp Text", '"Built " & "' + __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M") + '"', None,
     "Time the report was last built from the project files, written into the model by the build script.")
md.m("Proof", "Recordable Incidents PY", "VAR _asOf = [As Of Date] VAR _dates = CALCULATETABLE ( VALUES ( 'dim_Date'[Date] ), KEEPFILTERS ( 'dim_Date'[Date] <= _asOf ) ) RETURN CALCULATE ( [Recordable Incidents], DATEADD ( _dates, -1, YEAR ) )", "#,##0",
     "Recordable incidents for the same dates one year earlier, up to the data-through date.")
md.m("Proof", "Safety PY Text", 'IF ( [Recordable Incidents] >= [Recordable Incidents PY], "▲ ", "▼ " ) & FORMAT ( ABS ( [Recordable Incidents] - [Recordable Incidents PY] ), "0" ) & " vs Jan to Nov 2025 (" & FORMAT ( [Recordable Incidents PY], "0" ) & " recordable)"', None,
     "Recordable incidents against the same period last year, with an arrow for direction, as a short line for the safety card.")
md.m("Proof", "Safety Note Text", 'FORMAT ( [Recordable Incidents], "0" ) & " recordable, " & FORMAT ( [Near Misses], "#,##0" ) & " near misses"', None,
     "Recordable incidents and near misses in the selection, as a short line for the safety card.")
md.m("Proof", "Refreshed Text", "IF ( ISBLANK ( SELECTEDVALUE ( 'Load Log'[Loaded At] ) ), \"Refreshed not recorded\", \"Refreshed \" & FORMAT ( SELECTEDVALUE ( 'Load Log'[Loaded At] ), \"yyyy-mm-dd hh:nn\" ) )", None,
     "Time the model was last refreshed, read from the Load Log table.")
md.m("Proof", "Checks Passed", f"CALCULATE ( COUNTROWS ( {EV} ), REMOVEFILTERS ( {EV} ), {EV}[Check Group] = \"Test\", {EV}[Result] = \"Pass\" )", "#,##0",
     "Reconciliation checks whose model value matched the value worked out from the source files.")
md.m("Proof", "Roles Tested By Query", f"CALCULATE ( COUNTROWS ( {EV} ), REMOVEFILTERS ( {EV} ), {EV}[Check Group] = \"Security\", {EV}[Result] = \"Pass\", {EV}[Item] <> \"Company Manager\" )", "#,##0",
     "Security roles tested with a real query that passed. The Company Manager role is left out: it was checked by logic only, with a stand-in sign-in.")
md.m("Proof", "Median Query ms", f"CALCULATE ( MEDIANX ( FILTER ( {EV}, {EV}[Check Group] = \"Speed\" ), {EV}[Milliseconds] ), REMOVEFILTERS ( {EV} ) )", "#,##0",
     "Median time of the timed queries in the Evidence table, in milliseconds.")
md.m("Proof", "Slowest Query ms", f"CALCULATE ( MAXX ( FILTER ( {EV}, {EV}[Check Group] = \"Speed\" ), {EV}[Milliseconds] ), REMOVEFILTERS ( {EV} ) )", "#,##0",
     "Slowest timed query in the Evidence table, in milliseconds.")
md.m("Proof", "Queries Timed", f"CALCULATE ( COUNTROWS ( {EV} ), REMOVEFILTERS ( {EV} ), {EV}[Check Group] = \"Speed\" )", "#,##0",
     "Number of timed queries in the Evidence table.")
md.m("Story", "Weakest Job Text", """
VAR _risk =
    ADDCOLUMNS ( FILTER ( VALUES ( 'dim_Project'[Project Name] ), [Projects At Risk] = 1 ), "@cpi", [CPI To Date], "@spi", [SPI To Date] )
VAR _w = TOPN ( 1, _risk, [@cpi], ASC )
RETURN
    IF (
        COUNTROWS ( _risk ) > 0,
        MAXX ( _w, 'dim_Project'[Project Name] )
    )""", None, "Names the open at-risk job with the lowest cost performance in the selection. Blank when no open job is at risk.")
md.m("Story", "Weakest Job CPI", """
VAR _risk =
    ADDCOLUMNS ( FILTER ( VALUES ( 'dim_Project'[Project Name] ), [Projects At Risk] = 1 ), "@cpi", [CPI To Date] )
VAR _w = TOPN ( 1, _risk, [@cpi], ASC )
RETURN
    IF (
        COUNTROWS ( _risk ) > 0,
        "CPI " & FORMAT ( MAXX ( _w, [@cpi] ), "0.00" )
    )""", None, "The CPI of the open at-risk job with the lowest cost performance in the selection. Blank when no open job is at risk.")
md.m("Proof", "Tests Title", "\"Reconciliation tests: \" & [Checks Passed] & \" of \" & [Checks Run] & \" figures match the source CSV files (scroll for all)\"", None,
     "Title of the tests table on the Quality page. Built from the pass count so it cannot claim more than the Evidence table shows.")
md.m("Story", "Focus Company Flag", """VAR _rank = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( 'dim_Company'[Company Key] ), "@risk", [Projects At Risk] ), REMOVEFILTERS ( 'dim_Company' ), REMOVEFILTERS ( 'dim_Project' ) )
VAR _most = MAXX ( _rank, [@risk] )
VAR _key = SELECTEDVALUE ( 'dim_Project'[Company Key] )
RETURN
    IF ( COUNTROWS ( FILTER ( _rank, 'dim_Company'[Company Key] = _key && [@risk] = _most && [@risk] > 0 ) ) > 0, 1, 0 )""", "0",
     "1 when the job's company has the most open jobs at risk across the portfolio (ties included), otherwise 0. The company set ignores the company slicer, so the focus stays fixed.")
md.m("Story", "Risk Focus", "IF ( [Focus Company Flag] = 1, \"Major\", \"Other\" )", None,
     "Label for an at-risk job: Major when its company has the most at-risk jobs, otherwise Other. Used in the at-risk table so major risks sort first.")
md.m("Story", "Risk Bubble Color", "IF ( [Projects At Risk] = 1, \"#FF6B5E\", \"#6CB4EE\" )", None,
     "Bubble color on the example scatter: purple for an at-risk job in a major-risk company, copper for other at-risk jobs, blue for any other job.")
md.m("Story", "At Risk Table Title", "IF ( [Projects At Risk] = 0, \"No open job is at risk in this selection\", FORMAT ( [Projects At Risk], \"0\" ) & \" jobs at risk, major first. Scroll for all. Right-click for job detail.\" )", None,
     "Title of the at-risk table. Says so when the selection has no open job at risk, so the empty table is explained. Otherwise tells the viewer to right-click a job to drill through.")
md.m("Story", "Job Title Text", "IF ( HASONEVALUE ( 'dim_Project'[Project Name] ), SUBSTITUTE ( SELECTEDVALUE ( 'dim_Project'[Project Name] ), \"&\", \"and\" ), \"No job chosen\" )", None,
     "Name of the job on the Job detail page. Safe to draw: an ampersand is spelled out.")
md.m("Story", "Job Subtitle Text", """
VAR _co = LOOKUPVALUE ( 'dim_Company'[Company], 'dim_Company'[Company Key], SELECTEDVALUE ( 'dim_Project'[Company Key] ) )
RETURN
    IF (
        HASONEVALUE ( 'dim_Project'[Project Key] ),
        SUBSTITUTE (
            _co & "   |   " & SELECTEDVALUE ( 'dim_Project'[Market Sector] ) & "   |   " & SELECTEDVALUE ( 'dim_Project'[State] ) & "   |   "
                & SELECTEDVALUE ( 'dim_Project'[Project Status] ) & "   |   Manager " & SELECTEDVALUE ( 'dim_Project'[Project Manager] ),
            "&", "and"
        ),
        "Open this page from Risk: right-click a job, then Drill through"
    )""", None, "Company, market sector, state, status and project manager of the job on the Job detail page, or a hint when no job is chosen.")
md.m("Proof", "Query ms", f"SUM ( {EV}[Milliseconds] )", "#,##0", "Total milliseconds of the evidence rows in context. Charts the timed queries.")
md.m("Proof", "Evidence Actual", f"MAXX ( {EV}, {EV}[Actual] )", None,
     "Actual value text of the single evidence row in context. Used by the security cards.")
md.m("Proof", "Model Objects", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ) )", "#,##0",
     "Number of rows in the Data Dictionary table: tables, columns, measures, calculation items, relationships and roles.")
md.m("Proof", "Undescribed Objects", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ), 'Data Dictionary'[Description] = \"\" ) + 0", "#,##0",
     "Rows in the Data Dictionary table with no description.")
md.m("Proof", "Fact Tables", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ), 'Data Dictionary'[Kind] = \"Table\", 'Data Dictionary'[Section] = \"Fact\" )", "#,##0",
     "Number of fact tables, counted from the Data Dictionary.")
md.m("Proof", "Dimension Tables", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ), 'Data Dictionary'[Kind] = \"Table\", 'Data Dictionary'[Section] = \"Dimension\", 'Data Dictionary'[Field] <> \"Load Log\" )", "#,##0",
     "Number of dimension tables, counted from the Data Dictionary.")
md.m("Proof", "Measure Count", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ), 'Data Dictionary'[Kind] = \"Measure\" )", "#,##0",
     "Number of measures, counted from the Data Dictionary.")
md.m("Proof", "Security Roles", "CALCULATE ( COUNTROWS ( 'Data Dictionary' ), REMOVEFILTERS ( 'Data Dictionary' ), 'Data Dictionary'[Kind] = \"Role\" )", "#,##0",
     "Number of security roles, counted from the Data Dictionary.")
md.m("Proof", "Time Views", "COUNTROWS ( ALL ( 'Time View' ) )", "#,##0",
     "Number of items in the Time View calculation group.")

for _t in ["fct_Progress", "fct_Cost", "fct_Timesheet", "fct_Change Order", "fct_Safety Event", "fct_Quality Test", "fct_Nonconformance",
           "fct_Equipment Usage", "fct_Plant Production", "dim_Date", "dim_Company", "dim_Project", "dim_Cost Code", "dim_Craft", "dim_Event Type",
           "dim_Test Type", "dim_Equipment", "dim_Plant", "dim_Material"][:0] + ["fct_Progress", "fct_Cost", "fct_Timesheet", "fct_Change Order", "fct_Safety Event", "fct_Quality Test", "fct_Nonconformance",
           "fct_Equipment Usage", "fct_Plant Production", "dim_Date", "dim_Company", "dim_Project"]:
    md.m("Proof", f"Rows {_t}", f"CALCULATE ( COUNTROWS ( '{_t}' ), REMOVEFILTERS () )", "#,##0", f"Number of rows in {_t}, ignoring every filter. Shown on the model drawing.", hidden=True)

# ---------------------------------------------------------------- shared svg pieces
def card(x, y, w, h, fill="@SURF@", stroke="@LINE@", rx=18, extra=""):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' stroke-width='1' {extra}/>"


def txt(x, y, content, size=20, fill="@INK@", weight=400, anchor="start", extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' font-weight='{weight}' text-anchor='{anchor}' {extra}>{content}</text>"


def mono(x, y, content, size=17, fill="@INK@"):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' font-family='{MONO}' xml:space='preserve'>{content}</text>"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


HEAD = "font-stretch='condensed' letter-spacing='-1'"
M = lambda name, fmt: "{{FORMAT ( [%s], \"%s\" )}}" % (name, fmt)


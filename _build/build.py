"""Builds the semantic model (TMDL), the report (PBIR), the page backgrounds and the data dictionary.
Usage:  python build.py            build everything
        python build.py --report   report, backgrounds and dictionary only (leaves TMDL untouched)
Close or save Power BI Desktop first, then reload it from disk."""
import csv, hashlib, io, json, os, re, shutil, sys, uuid
import model as md
import story
import report as rp
import terms as tm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SM = os.path.join(ROOT, "OwenCore.SemanticModel", "definition")
DATA = os.path.join(ROOT, "data")
NS = uuid.UUID("6f1b2c1e-3a54-4d1b-9a55-34067c01a500")


def tag(*k):
    return str(uuid.uuid5(NS, "|".join(k)))


def q(n):
    return "'" + n.replace("'", "''") + "'"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(text)


TYPES = {"int": ("int64", "Int64.Type"), "text": ("string", "type text"), "dec": ("decimal", "Currency.Type"),
         "num": ("double", "type number"), "date": ("dateTime", "type date"), "datetime": ("dateTime", "type datetime")}

md.table("Terminology", "terminology.csv", "Plain-English definitions of the business and model terms used in the report. One row per term.", [
    ("Row Order", "int", "Sort order of the terms.", {"f": "0"}),
    ("Category", "text", "Subject area of the term.", {"s": "Category Order"}),
    ("Category Order", "int", "Sort key for Category.", {"h": True}),
    ("Term", "text", "Term or abbreviation as it appears in the report.", {}),
    ("Stands For", "text", "Long form of an abbreviation.", {}),
    ("Meaning", "text", "What the term means.", {}),
    ("How Calculated", "text", "Formula or rule behind the term.", {}),
    ("How To Read", "text", "What a higher or lower value indicates.", {}),
], kind="Documentation")

# the dictionary count measure and table are added here so they document themselves
md.m("Display", "Dictionary Check", """
VAR _rows = COUNTROWS ( ALL ( 'Data Dictionary' ) )
VAR _blank = COUNTROWS ( FILTER ( ALL ( 'Data Dictionary' ), 'Data Dictionary'[Description] = "" ) ) + 0
RETURN
    FORMAT ( _rows, "#,##0" ) & " model objects listed, " & _blank & " without a description."
""", None, "Counts the dictionary rows and any missing a description. Shown at the foot of the Data Dictionary page.")
md.table("Data Dictionary", "dictionary.csv", "One row per table, column, measure, calculation item, relationship and role. Rebuilt by the project's build script whenever the model changes.", [
    ("Row Order", "int", "Sort order of the dictionary.", {"f": "0"}),
    ("Table", "text", "Table the object belongs to.", {"s": "Table Order"}),
    ("Section", "text", "Display folder for measures, or the object group.", {}),
    ("Kind", "text", "Table, Column, Measure, Calculation item, Relationship or Role.", {"s": "Kind Order"}),
    ("Field", "text", "Object name.", {}),
    ("Data Type", "text", "Data type of a column.", {}),
    ("Description", "text", "What the object means.", {}),
    ("Visibility", "text", "Visible or Hidden in the field list.", {}),
    ("Format", "text", "Format string.", {}),
    ("Definition", "text", "DAX, source column or rule.", {}),
    ("Lineage", "text", "Where it is used and what feeds it, down to the source file.", {}),
    ("Table Order", "int", "Sort key for Table.", {"h": True}),
    ("Kind Order", "int", "Sort key for Kind.", {"h": True}),
], kind="Documentation")

MONEY_FMT = r'''VAR _v = ABS ( SELECTEDMEASURE () )
RETURN
    SWITCH (
        TRUE (),
        _v >= 1000000000, "\$#,0,,,.00\B;-\$#,0,,,.00\B",
        _v >= 1000000, "\$#,0,,.0\M;-\$#,0,,.0\M",
        _v >= 1000, "\$#,0,.0\K;-\$#,0,.0\K",
        "\$#,0;-\$#,0"
    )'''
MONEY_TEXT = "Dynamic: $B, $M, $K or $ by size"


def block(expr, tabs):
    return "\n".join("\t" * tabs + ln if ln.strip() else "" for ln in expr.strip("\n").split("\n"))


def desc(text, tabs):
    return "\t" * tabs + "/// " + text + "\n"


def col_tmdl(t, c, sortkeys=(), hidden_table=False):
    name, typ, d, o = c
    s = desc(d, 1) + f"\tcolumn {q(name)}\n\t\tdataType: {TYPES[typ][0]}\n"
    if o.get("h"):
        s += "\t\tisHidden\n"
    if o.get("k"):
        s += "\t\tisKey\n"
    if o.get("f"):
        s += f"\t\tformatString: {o['f']}\n"
    if (o.get("h") or hidden_table) and name not in sortkeys:
        s += "\t\tisAvailableInMdx: false\n"
    s += f"\t\tlineageTag: {tag(t, name)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {name}\n"
    if o.get("s"):
        s += f"\t\tsortByColumn: {q(o['s'])}\n"
    if typ == "date":
        s += "\n\t\tannotation UnderlyingDateTimeDataType = Date\n"
    return s + "\n"


def m_query(t):
    if t.get("m_source"):
        return t["m_source"]
    types = ", ".join('{"%s", %s}' % (c[0], TYPES[c[1]][1]) for c in t["cols"])
    nulls = [c[0] for c in t["cols"] if c[0] == "Closed Date"]
    steps = [f'Source = Csv.Document(File.Contents(DataFolder & "\\{t["csv"]}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv])',
             "Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])"]
    prev = "Headers"
    if nulls:
        steps.append('Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Closed Date"})')
        prev = "Blanks"
    names = ", ".join('"%s"' % c[0] for c in t["cols"])
    steps.append(f'Typed = Table.TransformColumnTypes({prev}, {{{types}}}, "en-US")')
    steps.append(f"Selected = Table.SelectColumns(Typed, {{{names}}})")
    return "let\n    " + ",\n    ".join(steps) + "\nin\n    Typed"


def table_tmdl(t):
    s = desc(t["desc"], 0) + f"table {q(t['name'])}\n"
    if t["hidden"]:
        s += "\tisHidden\n"
    s += f"\tlineageTag: {tag(t['name'])}\n"
    if t["name"] == "dim_Date":
        s += "\tdataCategory: Time\n"
    sortkeys = {c[3]["s"] for c in t["cols"] if c[3].get("s")}
    s += "\n" + "".join(col_tmdl(t["name"], c, sortkeys, t["hidden"]) for c in t["cols"])
    s += f"\tpartition {q(t['name'])} = m\n\t\tmode: import\n\t\tsource =\n{block(m_query(t), 4)}\n\n\tannotation PBI_ResultType = Table\n"
    return s


def measures_tmdl():
    s = desc("Holds every measure. No data.", 0) + f"table _Measures\n\tlineageTag: {tag('_Measures')}\n\n"
    for x in md.M:
        s += desc(x["desc"], 1) + f"\tmeasure {q(x['name'])} = ```\n{block(x['dax'], 3)}\n\t\t\t```\n"
        if x["fmt"] and x["fmt"] != "$dyn":
            s += f"\t\tformatString: {x['fmt']}\n"
        elif not x["fmt"]:
            s += "\t\tformatString: General\n"
        s += f"\t\tdisplayFolder: {x['folder']}\n"
        if x["name"] in story.IMAGE:
            s += "\t\tdataCategory: ImageUrl\n"
        s += f"\t\tlineageTag: {tag('measure', x['name'])}\n"
        if x["hidden"]:
            s += "\t\tisHidden\n"
        if x["fmt"] == "$dyn":
            s += f"\n\t\tformatStringDefinition = ```\n{block(MONEY_FMT, 4)}\n\t\t\t\t```\n"
        s += "\n"
    s += "\t/// Placeholder so the measure table has a column.\n\tcolumn Placeholder\n\t\tisHidden\n\t\tsummarizeBy: none\n\t\tisNameInferred\n\t\tsourceColumn: [Placeholder]\n\n"
    s += "\tpartition _Measures = calculated\n\t\tmode: import\n\t\tsource = ROW ( \"Placeholder\", BLANK () )\n"
    return s


def cg_tmdl(g):
    n = g["name"]
    s = desc(g["desc"], 0) + f"table {q(n)}\n\tlineageTag: {tag(n)}\n\n\tcalculationGroup\n\t\tprecedence: {g['precedence']}\n\n"
    for name, expr, fmt, d in g["items"]:
        s += desc(d, 2) + f"\t\tcalculationItem {q(name)} = ```\n{block(expr, 4)}\n\t\t\t\t```\n"
        if fmt:
            s += f"\t\t\tformatStringDefinition = {fmt}\n"
        s += "\n"
    s += desc(f"Select a {n.lower()}.", 1) + f"\tcolumn {q(n)}\n\t\tdataType: string\n\t\tlineageTag: {tag(n, n)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: Name\n\t\tsortByColumn: Ordinal\n\n"
    s += desc("Sort order of the items.", 1) + f"\tcolumn Ordinal\n\t\tdataType: int64\n\t\tisHidden\n\t\tformatString: 0\n\t\tlineageTag: {tag(n, 'Ordinal')}\n\t\tsummarizeBy: none\n\t\tsourceColumn: Ordinal\n"
    return s


def build_model():
    tdir = os.path.join(SM, "tables")
    if os.path.isdir(tdir):
        shutil.rmtree(tdir)
    for t in md.T:
        write(os.path.join(tdir, t["name"] + ".tmdl"), table_tmdl(t))
    write(os.path.join(tdir, "_Measures.tmdl"), measures_tmdl())
    for g in md.CG:
        write(os.path.join(tdir, g["name"] + ".tmdl"), cg_tmdl(g))
    rel = ""
    for ft, fc, tt, tc, active in md.R:
        rel += f"relationship {q(ft + ' ' + fc + ' to ' + tt)}\n" + ("" if active else "\tisActive: false\n") + f"\tfromColumn: {q(ft)}.{q(fc)}\n\ttoColumn: {q(tt)}.{q(tc)}\n\n"
    write(os.path.join(SM, "relationships.tmdl"), rel)
    folder = os.path.abspath(DATA)
    write(os.path.join(SM, "expressions.tmdl"),
          "/// Folder that holds the CSV files. Change this if the project is moved, then refresh.\n"
          f'expression DataFolder = "{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\tlineageTag: {tag("DataFolder")}\n\n\tannotation PBI_ResultType = Text\n')
    rdir = os.path.join(SM, "roles")
    if os.path.isdir(rdir):
        shutil.rmtree(rdir)
    for r in md.ROLES:
        s = desc(r["desc"], 0) + f"role {q(r['name'])}\n\tmodelPermission: read\n\n"
        for t_, f in r["rows"].items():
            s += f"\ttablePermission {q(t_)} = {f}\n\n"
        for t_, cols in r["ols"].items():
            s += f"\ttablePermission {q(t_)}\n\n" + "".join(f"\t\tcolumnPermission {q(c)}\n\t\t\tmetadataPermission: none\n\n" for c in cols)
        write(os.path.join(rdir, r["name"] + ".tmdl"), s)
    names = [t["name"] for t in md.T] + ["_Measures"] + [g["name"] for g in md.CG]
    mdl = ("model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tsourceQueryCulture: en-US\n\tvalueFilterBehavior: independent\n"
           "\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
           "annotation __PBI_TimeIntelligenceEnabled = 0\n\nannotation PBI_ProTooling = [\"DevMode\"]\n\n"
           + "".join(f"ref table {q(n)}\n" for n in names) + "\n" + "".join(f"ref role {q(r['name'])}\n" for r in md.ROLES) + "\nref cultureInfo en-US\n")
    write(os.path.join(SM, "model.tmdl"), mdl)
    print(f"model: {len(names)} tables, {len(md.M)} measures, {len(md.R)} relationships, {len(md.ROLES)} roles")


# ---------------- data dictionary ----------------
def refs(dax):
    cols = sorted(set(re.findall(r"'([^']+)'\[([^\]]+)\]", dax)))
    meas = [n for n in dict.fromkeys(re.findall(r"(?<![\w'\]])\[([^\]]+)\]", dax)) if any(x["name"] == n for x in md.M)]
    return cols, meas


def trace(name, seen=None):
    seen = seen if seen is not None else set()
    if name in seen:
        return set()
    seen.add(name)
    x = next(v for v in md.M if v["name"] == name)
    cols, meas = refs(x["dax"])
    out = set(cols)
    for n in meas:
        out |= trace(n, seen)
    return out


def build_terms():
    with open(os.path.join(DATA, "terminology.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=tm.COLUMNS)
        w.writeheader()
        w.writerows(tm.rows())
    print(f"terminology: {len(tm.TERMS)} terms in {len(tm.CATEGORIES)} categories")


def build_dictionary(used):
    csvof = {t["name"]: t["csv"] for t in md.T}
    rows = []
    order = [t["name"] for t in md.T if t["name"] != "Data Dictionary"] + ["_Measures"] + [g["name"] for g in md.CG] + ["Data Dictionary"]
    kinds = {"Table": 1, "Column": 2, "Measure": 3, "Calculation item": 4, "Relationship": 5, "Role": 6}

    def add(table, kind, section, field, dtype="", d="", vis="Visible", fmt="", definition="", lineage=""):
        rows.append({"Table": table, "Section": section, "Kind": kind, "Field": field, "Data Type": dtype, "Description": d, "Visibility": vis,
                     "Format": fmt, "Definition": definition, "Lineage": lineage,
                     "Table Order": order.index(table) + 1 if table in order else len(order) + 1, "Kind Order": kinds[kind]})
    for t in md.T:
        src = f"CSV {t['csv']} through Power Query (DataFolder parameter)"
        add(t["name"], "Table", t["kind"], t["name"], d=t["desc"], vis="Hidden" if t["hidden"] else "Visible", definition="Import partition read with Power Query", lineage=src)
        for name, typ, d, o in t["cols"]:
            add(t["name"], "Column", "Columns", name, TYPES[typ][0], d, "Hidden" if o.get("h") or t["hidden"] else "Visible",
                o.get("f", "").replace("\\", ""), "Source column: " + name, f"{t['csv']} → {t['name']}[{name}]")
    add("_Measures", "Table", "Measures", "_Measures", d="Holds every measure. No data.", definition="Calculated placeholder table")
    for x in md.M:
        cols, meas = refs(x["dax"])
        allc = trace(x["name"])
        files = sorted({csvof[t_] for t_, _ in allc if t_ in csvof})
        pages = ", ".join(used.get(x["name"], [])) or "Used inside other measures or available to report authors"
        lin = f"Used on: {pages}. "
        if meas:
            lin += "Built from measures: " + ", ".join(meas) + ". "
        if allc:
            lin += "Columns: " + ", ".join(f"{a}[{b}]" for a, b in sorted(allc)) + ". "
        lin += "Source: " + (", ".join(files) if files else "constant or model metadata") + "."
        add("_Measures", "Measure", x["folder"].replace("\\", " / "), x["name"], d=x["desc"],
            vis="Hidden" if x["hidden"] else "Visible", fmt=MONEY_TEXT if x["fmt"] == "$dyn" else (x["fmt"] or "Text").replace("\\", ""),
            definition=x["dax"].strip(), lineage=lin)
    for g in md.CG:
        add(g["name"], "Table", "Calculation group", g["name"], d=g["desc"], definition=f"Calculation group, precedence {g['precedence']}")
        for name, expr, fmt, d in g["items"]:
            add(g["name"], "Calculation item", "Calculation items", name, d=d, fmt=(fmt or "Inherits the measure format"), definition=expr,
                lineage="Applies to the measure in context through SELECTEDMEASURE(). Text and color measures pass through.")
    for ft, fc, tt, tc, active in md.R:
        add(ft, "Relationship", "Relationships", f"{ft}[{fc}] → {tt}[{tc}]", d=("Active" if active else "Inactive, used by USERELATIONSHIP") + " many-to-one relationship, single direction.",
            definition=f"{ft}[{fc}] many to one {tt}[{tc}]", lineage=f"{tt} filters {ft}")
    for r in md.ROLES:
        rules = [f"{t_}: {f}" for t_, f in r["rows"].items()] + [f"{t_}: hide column {c}" for t_, cs in r["ols"].items() for c in cs]
        add("User Access", "Role", "Security roles", r["name"], d=r["desc"], definition="\n".join(rules), lineage="Test with Modeling > View as")
    add("Data Dictionary", "Table", "Documentation", "Data Dictionary", d=next(t for t in md.T if t["name"] == "Data Dictionary")["desc"]) if False else None
    rows.sort(key=lambda r: (r["Table Order"], r["Kind Order"], r["Section"] if r["Kind"] == "Measure" else "", r["Field"] if r["Kind"] in ("Measure",) else ""))
    for i, r in enumerate(rows, 1):
        r["Row Order"] = i
    cols = [c[0] for c in next(t for t in md.T if t["name"] == "Data Dictionary")["cols"]]
    with open(os.path.join(DATA, "dictionary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    blank = [r["Field"] for r in rows if not r["Description"]]
    print(f"dictionary: {len(rows)} rows, {len(blank)} without a description")
    lines = ["# Measure lineage", "", "Generated by `_build/build.py`. Source system for every file: synthetic CSV extract.", "",
             "| Measure | Folder | Description | Lineage |", "|---|---|---|---|"]
    for r in rows:
        if r["Kind"] == "Measure":
            lines.append(f"| [{r['Field']}] | {r['Section']} | {r['Description']} | {r['Lineage']} |")
    write(os.path.join(ROOT, "docs", "measure-lineage.md"), "\n".join(lines) + "\n")


def add_comments():
    """Puts the plain-English comments back after the model is regenerated."""
    import glob, os, code_comments
    here = os.path.dirname(os.path.abspath(__file__))
    for model in glob.glob(os.path.join(glob.escape(os.path.dirname(here)), "*.SemanticModel")):
        code_comments.apply(os.path.join(here, "comments.txt"), model)
        code_comments.check(model)


if __name__ == "__main__":
    used = rp.build(ROOT)
    build_terms()
    build_dictionary(used)
    if "--report" not in sys.argv:
        build_model()
        add_comments()

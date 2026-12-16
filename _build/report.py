"""Deterministic PBIR generator for the OwenCore concept report (1920x1080)."""
import hashlib, json, os, shutil
from PIL import Image, ImageDraw, ImageFilter
import model as md
import hero

S_VIS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json"
S_PAGE = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
S_PAGES = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json"
S_BM = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json"
S_BMS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json"

YELLOW, INK, NAVY, GRAY, MUTED, GRID, WHITE = "#E08A4B", "#EFEAE1", "#E08A4B", "#9FB0AE", "#9FB0AE", "#24393D", "#14262A"
AMBER, SKY, SILVER, GOOD, BAD = "#6CB4EE", "#4ADE9A", "#6E7480", "#4ADE9A", "#FF6B5E"
BG, SURF, SURF2, LINE, DARK = "#0E1A1C", "#14262A", "#1B3035", "#24393D", "#0E1A1C"
HEADF = "Georgia"
FONT = "Segoe UI"
FS = "Segoe UI Semibold"
HIDE = os.environ.get("SHOW_PANEL") != "1"   # SHOW_PANEL=1 builds with the filter panel open, for review only
# money measures carry a dynamic format string, so the visual must not apply its own display units on top
MONEY = {x["name"] for x in md.M if x["fmt"] == "$dyn"}
WHOLE = {x["name"] for x in md.M if x["fmt"] == "#,##0"}


def units(measures):
    return {"labelDisplayUnits": D(1)} if measures and measures[0] in MONEY else {}


def exact(measures):
    """full values on cards and bar labels, never 15K or 0.0K."""
    return {"labelDisplayUnits": D(1)} if measures and measures[0] in MONEY | WHOLE else {}




def hid(k, n=20):
    return hashlib.sha1(k.encode()).hexdigest()[:n]


# ---------------- encoding helpers ----------------
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def S(s): return lit("'" + str(s).replace("'", "''") + "'")
def D(n): return lit(f"{n}D")
def L(n): return lit(f"{n}L")
def B(b): return lit("true" if b else "false")
def COL(h): return {"solid": {"color": lit(f"'{h}'")}}
def colref(t, c): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
def mearef(m): return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": m}}
def mcolor(m): return {"solid": {"color": {"expr": mearef(m)}}}
def plain(o): return [{"properties": o}]
def sel(o): return [{"properties": o, "selector": {"id": "default"}}]


def P(spec, name=None):
    """'Revenue' -> measure; ('dim_Company','dim_Company') -> column."""
    if isinstance(spec, str):
        p = {"field": mearef(spec), "queryRef": f"_Measures.{spec}", "nativeQueryRef": spec}
    else:
        t, c = spec
        p = {"field": colref(t, c), "queryRef": f"{t}.{c}", "nativeQueryRef": c}
    if name:
        p["displayName"] = name
    return p


def vco(title=None, pad=(0, 0, 0, 0), name=None, tsize=13):
    o = {"background": plain({"show": B(False)}), "border": plain({"show": B(False)}), "dropShadow": plain({"show": B(False)}),
         "padding": plain({"top": D(pad[0]), "bottom": D(pad[1]), "left": D(pad[2]), "right": D(pad[3])}),
         "visualHeader": plain({"show": B(False)}), "subTitle": plain({"show": B(False)})}
    if title:
        o["title"] = plain({"show": B(True), "text": S(title), "fontSize": D(tsize), "fontFamily": S(FS), "fontColor": COL(INK), "alignment": S("left")})
    else:
        o["title"] = plain({"show": B(False), "text": S(name or "Visual")})
    return o


def page_id(key):
    # the overview keeps the id of the page Desktop created, so a live reload never loses the active page
    return "83308fd280a671f1d67d" if key == "exec" else hid("page-" + key)


class Page:
    def __init__(self, key, title, w=1920, h=1080):
        self.key, self.title, self.id = key, title, page_id(key)
        self.items, self.cards, self.interactions, self.extra, self.panel_ids, self.n = [], [], [], {}, [], 0
        self.overlays = []

    def add(self, key, path, x, y, w, h, visual, filters=None, hidden=False):
        self.n += 1
        vid = hid(self.key + "-" + key)
        vc = visual.get("visualContainerObjects")
        if vc is not None and "general" not in vc and visual.get("visualType") in ("cardVisual", "slicer", "tableEx", "scatterChart", "lineChart", "clusteredBarChart", "clusteredColumnChart", "lineClusteredColumnComboChart"):
            try:
                label = vc["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"].strip("'")
            except (KeyError, IndexError):
                label = key
            vc["general"] = plain({"altText": S(label.replace("Card: ", "").capitalize() + (" (" + visual["visualType"].replace("Visual", "").replace("Ex", "") + ")"))})
        v = {"$schema": S_VIS, "name": vid, "position": {"x": x, "y": y, "z": self.n * 10, "height": h, "width": w, "tabOrder": self.n * 10}, "visual": visual}
        if "howCreated" in visual:
            v["howCreated"] = visual.pop("howCreated")
        if filters:
            v["filterConfig"] = {"filters": filters}
        if hidden:
            v["isHidden"] = True
        self.items.append(dict(key=key, path=path, x=x, y=y, w=w, h=h, z=self.n * 10, v=v, id=vid))
        return vid

    def card_bg(self, x, y, w, h, accent=False):
        self.cards.append((x, y, w, h, accent))


# ---------------- visual factories ----------------
def textbox(runs, align="left", name="Text"):
    paras = [{"textRuns": [{"value": r[0], "textStyle": {"fontFamily": r[3] if len(r) > 3 else FONT, "fontSize": f"{r[1]}px", "color": r[2]}}], "horizontalTextAlignment": align} for r in runs]
    return {"visualType": "textbox", "objects": {"general": plain({"paragraphs": paras})}, "visualContainerObjects": vco(name=f"Text: {name}")}


def card(measure, size=32, color=INK, color_measure=None, align="left", font=FS, name=None):
    value = {"fontSize": D(size), "fontFamily": S(font), "fontColor": mcolor(color_measure) if color_measure else COL(color),
             "horizontalAlignment": S(align), "showBlankAs": S("–" if size > 20 else " "), **exact([measure])}
    objects = {"value": sel(value), "label": sel({"show": B(False)}), "padding": sel({"paddingUniform": D(0)}),
               "layout": sel({"paddingUniform": D(0), "backgroundShow": B(False)}), "outline": sel({"show": B(False)}),
               "fillCustom": sel({"show": B(False)}), "accentBar": sel({"show": B(False)})}
    return {"visualType": "cardVisual", "query": {"queryState": {"Data": {"projections": [P(measure)]}}}, "objects": objects,
            "visualContainerObjects": vco(name=name or f"Card: {measure}")}


def button(text, bookmark=None, target=None, action=None, fill=None, color=INK, size=13, align="left", bold=False, hover="#24393D", outline=None, hover_color=None, font=None, radius=18, hover_tr=0, show_text=True):
    action = action or ("Bookmark" if bookmark else "PageNavigation")
    link = {"show": B(True), "type": S(action)}
    if bookmark:
        link["bookmark"] = S(bookmark)
    if target:
        link["navigationSection"] = S(target)
    textp = {"text": S(text), "fontSize": D(size), "fontFamily": S(font or (FS if bold else FONT)), "fontColor": COL(color), "horizontalAlignment": S(align), "leftMargin": L(12)}
    fl = lambda c, tr: {"fillColor": COL(c), "transparency": D(tr)}
    objects = {
        "text": [{"properties": {"show": B(show_text)}}, {"properties": textp, "selector": {"id": "default"}}] + [{"properties": {"fontColor": COL(hover_color or color)}, "selector": {"id": s}} for s in ("hover", "selected")],
        "icon": [{"properties": {"show": B(False)}}],
        "fill": [{"properties": {"show": B(True)}}, {"properties": fl(fill or WHITE, 0 if fill else 100), "selector": {"id": "default"}},
                 {"properties": fl(hover, hover_tr), "selector": {"id": "hover"}}, {"properties": fl(fill or WHITE, 0 if fill else 100), "selector": {"id": "selected"}}],
        "outline": ([{"properties": {"show": B(True)}}, {"properties": {"lineColor": COL(outline), "weight": D(1)}, "selector": {"id": "default"}}] if outline else [{"properties": {"show": B(False)}}]),
        "shape": [{"properties": {"tileShape": S("rectangleRoundedByPixel"), "roundEdge": L(radius)}}],
    }
    return {"visualType": "actionButton", "objects": objects,
            "visualContainerObjects": {"background": plain({"show": B(False)}), "border": plain({"show": B(False)}), "visualLink": plain(link),
                                       "title": plain({"show": B(False), "text": S("Button: " + text)})},
            "drillFilterOtherVisuals": True, "howCreated": "InsertVisualButton"}


def image(item, name, fit="Fit"):
    return {"visualType": "image", "objects": {"general": plain({"imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": item}}}}),
                                                "imageScaling": plain({"imageScalingType": S("Fit")})},
            "visualContainerObjects": {**vco(name=name), "general": plain({"altText": S(name)})}, "drillFilterOtherVisuals": True}


AXIS = {"fontSize": D(11), "labelColor": COL(MUTED), "showAxisTitle": B(False)}
GRIDON = {"gridlineShow": B(True), "gridlineColor": COL(GRID)}


def legend(show=True):
    return plain({"show": B(show), "position": S("TopRight"), "fontSize": D(11), "labelColor": COL(GRAY), "showTitle": B(False)})


def series_fill(pairs):
    return [{"properties": {"fill": COL(c)}, "selector": {"metadata": f"_Measures.{m}"}} for m, c in pairs]


def renamed(visual, labels):
    """reader-facing names for measures in legends, axes and tooltips"""
    for role in visual["query"]["queryState"].values():
        for p in role["projections"]:
            if p["nativeQueryRef"] in labels:
                p["displayName"] = labels[p["nativeQueryRef"]]
    return visual


def titled(visual, measure):
    """chart title taken from a measure, so it cannot claim something the data does not show"""
    props = visual["visualContainerObjects"]["title"][0]["properties"]
    props["text"] = {"expr": mearef(measure)}
    return visual


def sort_by(spec, direction="Descending"):
    f = mearef(spec) if isinstance(spec, str) else colref(*spec)
    return {"sort": [{"field": f, "direction": direction}], "isDefaultSort": True}


def chart(vtype, roles, title, objects, sort=None):
    qs = {k: {"projections": [P(*x) if isinstance(x, list) else P(x) for x in v]} for k, v in roles.items()}
    q = {"queryState": qs}
    if sort:
        q["sortDefinition"] = sort
    return {"visualType": vtype, "query": q, "objects": objects, "visualContainerObjects": vco(title=title, pad=(6, 6, 8, 8)), "drillFilterOtherVisuals": True}


def bar(cat, measures, title, colors=(NAVY,), color_measure=None, labels=True, sort=None, kind="clusteredBarChart", gap=30, fs=11):
    horizontal = "Bar" in kind
    if color_measure:
        dp = [{"properties": {"fill": mcolor(color_measure)}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
    elif len(measures) == 1:
        dp = plain({"defaultColor": COL(colors[0]), "fill": COL(colors[0])})
    else:
        dp = series_fill(zip(measures, colors))
    objects = {"dataPoint": dp,
               "categoryAxis": plain({"show": B(True), "fontSize": D(fs), "labelColor": COL(INK), "showAxisTitle": B(False), **({"maxMarginFactor": L(50)} if horizontal else {})}),
               "valueAxis": plain({"show": B(True), **AXIS, **GRIDON, **units(measures)} if not labels else {"show": B(False), "gridlineShow": B(False)}),
               "legend": legend(len(measures) > 1),
               "labels": plain({"show": B(labels), "fontSize": D(fs), "color": COL(GRAY), **exact(measures)}),
               "layout": plain({"clusteredGapSize": D(gap)})}
    return chart(kind, {"Category": [cat], "Y": measures}, title, objects, sort or (sort_by(measures[0]) if horizontal else sort_by(cat, "Ascending")))


def combo(cat, cols, lines, title, colcolors=(NAVY,), linecolors=(AMBER,), secondary=False):
    objects = {"dataPoint": series_fill(list(zip(cols, colcolors)) + list(zip(lines, linecolors))),
               "categoryAxis": plain({"show": B(True), **AXIS}),
               "valueAxis": plain({"show": B(True), **AXIS, **GRIDON, **units(cols), **({"secShow": B(True), "secFontSize": D(11), "secLabelColor": COL(MUTED), "secShowAxisTitle": B(False)} if secondary else {"secShow": B(False)})}),
               "legend": legend(), "labels": plain({"show": B(False)}),
               "lineStyles": plain({"strokeWidth": D(3), "showMarker": B(True)})}
    return chart("lineClusteredColumnComboChart", {"Category": [cat], "Y": cols, "Y2": lines}, title, objects, sort_by(cat, "Ascending"))


def line(cat, measures, title, colors, dashed=()):
    styles = plain({"strokeWidth": D(3), "showMarker": B(False)}) + [{"properties": {"lineStyle": S("dashed"), "strokeWidth": D(2)}, "selector": {"metadata": f"_Measures.{m}"}} for m in dashed]
    objects = {"dataPoint": series_fill(zip(measures, colors)), "categoryAxis": plain({"show": B(True), **AXIS}), "valueAxis": plain({"show": B(True), **AXIS, **GRIDON, **units(measures)}),
               "legend": legend(), "labels": plain({"show": B(False)}), "lineStyles": styles}
    return chart("lineChart", {"Category": [cat], "Y": measures}, title, objects, sort_by(cat, "Ascending"))


def scatter(title):
    ref = lambda risk: [{"properties": {"show": B(True), "value": D(1.0), "lineColor": COL(SILVER), "style": S("dashed"), "width": D(1)}, "selector": {"id": "1"}},
                        {"properties": {"show": B(True), "value": D(risk), "lineColor": COL(YELLOW), "style": S("dashed"), "width": D(2)}, "selector": {"id": "2"}}]
    objects = {"categoryAxis": plain({"show": B(True), "fontSize": D(11), "labelColor": COL(MUTED), "showAxisTitle": B(True), "start": D(0.85), "end": D(1.15), **GRIDON}),
               "valueAxis": plain({"show": B(True), "fontSize": D(11), "labelColor": COL(MUTED), "showAxisTitle": B(True), "start": D(0.6), "end": D(1.5), **GRIDON}),
               "legend": legend(), "categoryLabels": plain({"show": B(False)}),
               "bubbles": plain({"bubbleSize": L(-10)}),
               "xAxisReferenceLine": ref(0.95), "y1AxisReferenceLine": ref(0.90)}
    objects["dataPoint"] = [{"properties": {"fill": mcolor("Risk Bubble Color")}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
    objects["legend"] = legend(False)
    v = chart("scatterChart", {"Category": [("dim_Project", "Project Name")], "X": ["CPI To Date"], "Y": ["SPI To Date"], "Size": ["Forecast Revenue At Completion"]}, title, objects)
    v["visualContainerObjects"]["background"] = plain({"show": B(True), "color": COL("#132428"), "transparency": D(0)})  # same teal as the cards beside it
    return renamed(v, {"CPI To Date": "Cost performance (CPI)", "SPI To Date": "Schedule performance (SPI)", "Forecast Revenue At Completion": "Forecast contract value"})


def table(cols, title, sort=None, direction="Descending", totals=True, backs=None, size=12, widths=None, pad=4):
    fields = [P(c[0], c[1]) for c in cols]
    q = {"queryState": {"Values": {"projections": fields}}}
    if sort:
        q["sortDefinition"] = sort_by(sort, direction)
    values = [{"properties": {"fontSize": D(size), "fontColorPrimary": COL(INK), "fontColorSecondary": COL(INK), "backColorPrimary": COL(WHITE), "backColorSecondary": COL("#132428"), "wordWrap": B(bool(widths))}}]
    for target, colour_measure in (backs or {}).items():
        values.append({"properties": {"backColor": mcolor(colour_measure)}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"_Measures.{target}"}})
    objects = {"columnHeaders": plain({"fontSize": D(size), "fontFamily": S(FS), "fontColor": COL(YELLOW), "backColor": COL("#1F3438"), "wordWrap": B(True),
                                       "autoSizeColumnWidth": B(not widths), "columnAdjustment": S("fixedWidth" if widths else "growToFit")}),
               "values": values,
               "grid": plain({"gridHorizontal": B(True), "gridHorizontalColor": COL(GRID), "gridVertical": B(False), "rowPadding": D(pad)}),
               "total": plain({"totals": B(totals), "backColor": COL("#1F3438"), "fontColor": COL(INK)})}
    if widths:
        objects["columnWidth"] = [{"properties": {"value": D(w)}, "selector": {"metadata": p["queryRef"]}} for p, w in zip(fields, widths)]
    return {"visualType": "tableEx", "query": q, "objects": objects,
            "visualContainerObjects": {**vco(title=title, pad=(6, 6, 8, 8)), "stylePreset": plain({"name": S("None")})}, "drillFilterOtherVisuals": True}


def year_filter(y=2026):
    return {"filter": {"Version": 2, "From": [{"Name": "d", "Entity": "dim_Date", "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Year"}}], "Values": [[{"Literal": {"Value": f"{y}L"}}]]}}}]}}


def slicer(t, c, title, mode="Dropdown", single=False, default=None, sync=True, size=12):
    objects = {"data": plain({"mode": S(mode)}), "selection": plain({"singleSelect": B(single), "strictSingleSelect": B(False), "selectAllCheckboxEnabled": B(False)}),
               "header": plain({"show": B(False)}), "items": plain({"textSize": D(size), "fontColor": COL(INK), "background": COL(WHITE), "padding": D(3)})}
    if default:
        objects["general"] = plain({"filter": default})
    v = {"visualType": "slicer", "query": {"queryState": {"Values": {"projections": [P((t, c))]}}}, "objects": objects,
         "visualContainerObjects": vco(title=title, pad=(2, 2, 4, 4), tsize=12), "drillFilterOtherVisuals": True}
    if sync:
        v["syncGroup"] = {"groupName": f"{t} {c}", "fieldChanges": True, "filterChanges": True}
    return v


# ---------------- reset view ----------------
CLICKABLE = {"tableEx", "scatterChart", "lineChart", "clusteredBarChart", "clusteredColumnChart", "lineClusteredColumnComboChart"}


def reset_id(key):
    return hid(f"bm-{key}-reset")


def reset_state(pg):
    """Opening state of everything a viewer can click: slicers back to their default, chart and table selections cleared, default sort."""
    state = {}
    for it in pg.items:
        v = it["v"]["visual"]
        vtype = v["visualType"]
        if vtype != "slicer" and vtype not in CLICKABLE:
            continue
        single = {"visualType": vtype}
        if vtype == "slicer":
            default = v["objects"].get("general", [{"properties": {}}])[0]["properties"].get("filter")
            if default:
                single["objects"] = {"merge": {"general": [{"properties": {"filter": default}}]}}
        elif "sortDefinition" in v["query"]:
            single["orderBy"] = [{"Direction": 2 if x["direction"] == "Descending" else 1, "Expression": x["field"]} for x in v["query"]["sortDefinition"]["sort"]]
        state[it["id"]] = {"singleVisual": single}
        # a data bookmark replaces a visual's filters, so the visual's own filters must be captured or reset drops them
        own = it["v"].get("filterConfig", {}).get("filters", [])
        if own:
            state[it["id"]]["filters"] = {"byExpr": [{"name": f["name"], "type": f["type"], "filter": f["filter"], "expression": f["field"], "howCreated": 1} for f in own]}
    return state




# ---------------- shared layout (OwenCore: dark editorial) ----------------
import story

MONTH = ("dim_Date", "Month Year")
NAV = [("cover", "Overview"), ("example", "Risk"), ("modelhealth", "Model checks"), ("model", "Star schema"), ("security", "Security"), ("practice", "Quality"), ("terms", "Glossary"), ("dictionary", "Data dictionary")]
PID = {k: page_id(k) for k, _ in NAV}
LOGO, HERO, PANEL, SCRIM, APANEL = "owencorelogo34067001.png", "arch-hero34067004.png", "filterpanel34067002.png", "scrim34067005.png", "aboutpanel34067006.png"
BAND = "cover-band34067007.jpg"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SL = {"year": ("dim_Date", "Year", "Year"), "company": ("dim_Company", "Company", "Operating company"), "sector": ("dim_Project", "Market Sector", "Market sector"),
      "status": ("dim_Project", "Project Status", "Project status"), "region": ("dim_Company", "Region", "Region")}
ABOUT = [("About this report", 30, YELLOW, HEADF),
         ("Concept report by Steven Faile.", 17, INK, FONT),
         (" ", 6, INK, FONT),
         ("The data is synthetic. OwenCore Civil Group is a fictional company. Every project, person, number and target is invented. Targets and health cutoffs are assumptions.", 17, INK, FONT),
         (" ", 6, INK, FONT),
         ("Photos are free Pexels images, used to set the scene. Sources are listed in the project's brand folder.", 17, INK, FONT),
         (" ", 6, INK, FONT),
         ("More work: stevenfaile.github.io", 17, INK, FONT)]


def drawing(measure, name, alt):
    return {"visualType": "image", "objects": {"image": plain({"sourceType": S("imageData"), "sourceField": {"expr": mearef(measure)}}), "imageScaling": plain({"imageScalingType": S("Fit")})},
            "visualContainerObjects": {**vco(name=name), "general": plain({"altText": S(alt)})}, "drillFilterOtherVisuals": True}


def eq_filter(key, table, column, value):
    return {"name": "Filter" + hid(key, 20), "field": colref(table, column), "type": "Categorical", "howCreated": "User",
            "filter": {"Version": 2, "From": [{"Name": "e", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "e"}}, "Property": column}}], "Values": [[{"Literal": {"Value": "'" + value + "'"}}]]}}}]}}


def measure_filter(key, measure, kind, value):
    left = {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure}}
    return {"name": "Filter" + hid(key, 20), "field": mearef(measure), "type": "Advanced", "howCreated": "User",
            "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "_Measures", "Type": 0}],
                       "Where": [{"Condition": {"Comparison": {"ComparisonKind": kind, "Left": left, "Right": {"Literal": {"Value": value}}}}}]}}


def chrome(pg, key, controls=None, panel=None):
    """Header (logo, navigation, stamp, About), footer and the About overlay. Same on every page."""
    head = ["Header"]
    pg.add("logo", head, 56, 22, 184, 48, drawing("Draw logo wordmark", "Logo: OwenCore wordmark", story.DRAW_ALT["Draw logo wordmark"]))
    x = 252
    for k, label in NAV:
        if k in ("modelhealth", "terms"):
            pg.add(f"nav-sep-{k}", ["Header", "Navigation"], x, 36, 16, 26, textbox([("|", 18, GRAY, FS)], "center", "navigation separator"))
            x += 22
        w = int(len(label) * 9.6 + 30)
        on = k == key
        pg.add(f"nav-{k}", ["Header", "Navigation"], x, 28, w, 42,
               button(label, target=PID[k], fill=YELLOW if on else None, color=BG if on else INK, bold=on, hover=YELLOW if on else "#24393D",
                      hover_color=BG if on else INK, align="center", radius=21))
        x += w + 6
    pg.add("stamp-label", head, 1320, 41, 190, 24, textbox([("DATA THROUGH", 12, GRAY, FS)], "right", "data through label"))
    pg.add("stamp", head, 1520, 30, 204, 38, card("Data Through Text", 14, INK, align="left", font=FS, name="Card: data through"))
    abm_open, abm_close = hid(f"bm-{pg.key}-about-open"), hid(f"bm-{pg.key}-about-close")
    pg.add("about", head, 1744, 28, 120, 42, button("About", bookmark=abm_open, outline="#3D5D62", align="center", color=INK, hover="#24393D", radius=21))
    pg.add("footer", ["Footer"], 56, 1046, 1808, 26, textbox([("Concept report by Steven Faile  |  Synthetic data  |  Fictional company  |  Photos: Pexels, free licence", 12, GRAY)], "left", "concept label"))
    grp = ["About panel"]
    ids = []
    add = lambda *a: ids.append(pg.add(*a))
    add("a-scrim", grp, 0, 0, 1920, 1080, image(SCRIM, "Shape: about scrim"))
    add("a-panel", grp, 410, 220, 1100, 640, image(APANEL, "Shape: about panel"))
    add("a-text", grp, 466, 262, 988, 520, textbox(ABOUT, "left", "about text"))
    add("a-close", grp, 1334, 786, 120, 44, button("Close", bookmark=abm_close, fill=YELLOW, color=BG, bold=True, align="center", hover="#EDA57A", hover_color=BG, radius=22))
    pg.overlays.append(("About panel", ids, [(abm_open, f"{pg.title}: open about", False), (abm_close, f"{pg.title}: close about", True)]))
    if panel:
        pg.add("resetview", ["Controls"], 1572, 118, 140, 44, button("Reset view", bookmark=reset_id(pg.key), outline="#3D5D62", align="center", hover="#24393D", radius=22))
        pg.resets = True
        pg.add("openfilters", ["Controls"], 1724, 118, 140, 44, button("Filters", bookmark=hid(f"bm-{pg.key}-open"), fill=YELLOW, color=BG, bold=True, align="center", hover="#EDA57A", hover_color=BG, radius=22))
        filter_panel(pg, panel)


def filter_panel(pg, keys):
    openbm, closebm = hid(f"bm-{pg.key}-open"), hid(f"bm-{pg.key}-close")
    grp = ["Filter panel"]
    ids = []
    add = lambda *a, **k: ids.append(pg.add(*a, **k))
    add("p-bg", grp, 1520, 0, 400, 1080, image(PANEL, "Shape: filter panel background"))
    add("p-title", grp, 1556, 28, 240, 42, textbox([("Filters", 26, INK, HEADF)], "left", "filter panel title"))
    add("p-close", grp, 1816, 26, 60, 44, button("✕", bookmark=closebm, align="center", size=16, hover="#24393D"))
    for i, k in enumerate(keys):
        t, c, label = SL[k]
        flt = None
        if k == "year":
            flt = [{"name": "Filter" + hid(pg.key + "yr", 20), "field": colref("dim_Date", "Year"), "type": "Advanced", "howCreated": "User",
                    "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "dim_Date", "Type": 0}],
                               "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Year"}}, "Right": {"Literal": {"Value": "2023L"}}}}}]}}]
        add(f"p-s-{k}", grp, 1556, 104 + i * 104, 328, 92, slicer(t, c, label, single=False, default=year_filter() if k == "year" else None), filters=flt)
    add("p-clear", grp, 1556, 1004, 150, 46, button("Clear filters", bookmark=reset_id(pg.key), outline="#3D5D62", align="center", hover="#24393D", radius=23))
    add("p-apply", grp, 1722, 1004, 162, 46, button("Done", bookmark=closebm, fill=YELLOW, color=BG, bold=True, align="center", hover="#EDA57A", hover_color=BG, radius=23))
    pg.overlays.append(("Filter panel", ids, [(openbm, f"{pg.title}: open filters", False), (closebm, f"{pg.title}: close filters", True)]))


def panel_visual(pg, key, group, x, y, w, h, visual, **kw):
    pg.card_bg(x, y, w, h)
    return pg.add(key, ["Body", group] if group else ["Body"], x + 8, y + 8, w - 16, h - 16, visual, **kw)


def title(pg, measure, alt):
    pg.add("title", ["Header", "Page title"], 56, 104, 1500, 132, drawing(measure, "Title: " + pg.title, alt))


def page_cover():
    """Cover landing page: photo band with links into the dashboards, live KPI cards, a trend and next steps."""
    pg = Page("cover", "Overview")
    chrome(pg, "cover")
    pg.extra = {"filterConfig": {"filters": [eq_year("cover-year", 2026)]}}   # the cover is the 2026 year end review
    pg.add("band", ["Body", "Hero"], 56, 96, 1808, 300, image(BAND, "Photo: engineers reviewing a plan on site, graded dark"))
    pg.add("hero-text", ["Body", "Hero"], 56, 96, 1808, 300, drawing("Draw cover hero", "Year to date heading", story.DRAW_ALT["Draw cover hero"]))
    pg.add("go-example", ["Body", "Hero"], 86, 306, 250, 50, button("Open the dashboards", target=PID["example"], fill=YELLOW, color=BG, bold=True, size=17, align="center", hover="#EDA57A", hover_color=BG, radius=25))
    pg.add("go-health", ["Body", "Hero"], 352, 306, 200, 50, button("Model health", target=PID["modelhealth"], outline="#EFEAE1", color=INK, size=17, align="center", hover="#24393D", radius=25))
    kpis = [("kpi-rev", "Draw kpi revenue"), ("kpi-margin", "Draw kpi margin"), ("kpi-cpi", "Draw kpi cpi"), ("kpi-risk", "Draw kpi risk"), ("kpi-safety", "Draw kpi safety")]
    for i, (key, measure) in enumerate(kpis):
        pg.add(key, ["Body", "Overview"], 56 + i * 365, 420, 348, 180, drawing(measure, measure.replace("Draw ", ""), story.DRAW_ALT[measure]))
    pg.add("trend", ["Body", "Trend"], 56, 624, 1200, 376, drawing("Draw cover trend", "Revenue by month", story.DRAW_ALT["Draw cover trend"]))
    pg.add("actions", ["Body", "Actions"], 1276, 658, 588, 296, drawing("Draw cover actions", "Next steps", story.DRAW_ALT["Draw cover actions"]))
    buttons = [("Review jobs at risk", "example"), ("Read the definitions", "terms"), ("Check model health", "modelhealth")]
    for i, (label, target) in enumerate(buttons):
        pg.add(f"action-{i + 1}", ["Body", "Actions"], 1306, 736 + i * 70, 528, 56,
               button(label, target=PID[target], **dict(fill=None, outline="#EFEAE1", color=INK), bold=True, size=17, align="center", hover="#EDA57A", hover_color=BG, radius=14))
    return pg


def page_model_health():
    """The six model-health tiles that used to sit on the cover."""
    pg = Page("modelhealth", "Model checks")
    chrome(pg, "modelhealth")
    title(pg, "Draw title model health", "Page title: How the model is checked.")
    targets = ["model", "model", "security", "practice", "dictionary", "practice"]
    for i in range(6):
        x = 58 + i * 303
        pg.add(f"pillar{i + 1}", ["Body", "Pillars"], x, 250, 289, 300, drawing(f"Draw pillar {i + 1}", f"Pillar {i + 1}", story.DRAW_ALT[f"Draw pillar {i + 1}"]))
        pg.add(f"pillar{i + 1}-link", ["Body", "Pillars"], x, 250, 289, 300, button(f"Open {dict(NAV)[targets[i]]}", target=PID[targets[i]], hover="#E08A4B", hover_tr=90, fill=None, show_text=False))
    pg.add("gauge-checks", ["Body", "Gauges"], 56, 600, 592, 230, drawing("Draw gauge checks", "Gauge: tests passed", story.DRAW_ALT["Draw gauge checks"]))
    pg.add("gauge-docs", ["Body", "Gauges"], 664, 600, 592, 230, drawing("Draw gauge docs", "Gauge: objects documented", story.DRAW_ALT["Draw gauge docs"]))
    pg.add("gauge-roles", ["Body", "Gauges"], 1272, 600, 592, 230, drawing("Draw gauge roles", "Gauge: security roles tested", story.DRAW_ALT["Draw gauge roles"]))
    pg.add("load-strip", ["Body", "Load"], 56, 850, 1808, 124, drawing("Draw load strip", "Strip: rows loaded", story.DRAW_ALT["Draw load strip"]))
    return pg


def page_example():
    pg = Page("example", "Risk")
    title(pg, "Draw title example", "Page title: One portfolio, read job by job.")
    pg.add("stats", ["Body", "Headline numbers"], 56, 250, 560, 770, drawing("Draw example stats", "Headline numbers", story.DRAW_ALT["Draw example stats"]))
    panel_visual(pg, "scatter", None, 650, 250, 1214, 370, scatter("Which open jobs are behind? Red: at risk. Blue: on track or watch. Dot size: forecast revenue at completion. Right-click a dot for job detail."),
                 filters=[measure_filter("open-scatter", "Open Job Flag", 0, "1L")])
    pg.add("scurve", ["Body"], 650, 636, 596, 384, drawing("Draw example curve", "Cost curve by month", story.DRAW_ALT["Draw example curve"]))
    pg.add("scurve-note", ["Body"], 650, 1022, 596, 22, textbox([("November is a complete month. It dips in 2025 too, so the drop is in the source data.", 12, GRAY)], "left", "cost curve note"))
    panel_visual(pg, "atrisk", None, 1262, 636, 602, 384, titled(table(
        [(("dim_Company", "Company"), "Company"), (("dim_Project", "Project Name"), "Job"), ("Risk Focus", "Severity"), ("CPI To Date", "CPI"), ("SPI To Date", "SPI"), ("Forecast Margin %", "Margin")],
        "Open jobs at risk", sort="Risk Focus", direction="Ascending", totals=False, size=11, widths=[140, 156, 66, 46, 46, 84]), "At Risk Table Title"),
        filters=[measure_filter("risk-only", "Projects At Risk", 1, "0L")])
    chrome(pg, "example", panel=["year", "company", "sector", "status", "region"])
    state = os.environ.get("STATE_COMPANY")      # review only: build with a company selection written into the page, to screenshot filtered states
    if state:
        vals = state.split(",")
        pg.extra = {"filterConfig": {"filters": [{"name": "Filter" + hid("state-company", 20), "field": colref("dim_Company", "Company"), "type": "Categorical", "howCreated": "User",
                    "filter": {"Version": 2, "From": [{"Name": "c", "Entity": "dim_Company", "Type": 0}],
                               "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "Company"}}],
                                                                 "Values": [[{"Literal": {"Value": "'" + v + "'"}}] for v in vals]}}}]}}]}}
    return pg


def page_detail():
    """Hidden drill-through page: one job, opened by right-click, Drill through on the scatter or the at-risk table."""
    pg = Page("detail", "Job detail")
    title(pg, "Draw title job", "Page title: the job you drilled into.")
    pg.add("stats", ["Body", "Headline numbers"], 56, 250, 560, 770, drawing("Draw job stats", "Job headline numbers", story.DRAW_ALT["Draw job stats"]))
    pg.add("scurve", ["Body"], 650, 250, 1214, 400, drawing("Draw job curve", "Cost curve by month, this job", story.DRAW_ALT["Draw job curve"]))
    pg.add("counts", ["Body", "Other facts"], 650, 666, 1214, 372, drawing("Draw job counts", "Change orders, safety and quality", story.DRAW_ALT["Draw job counts"]))
    chrome(pg, "detail")
    pg.add("back", ["Controls"], 1724, 118, 140, 44, button("Back", action="Back", fill=YELLOW, color=BG, bold=True, align="center", hover="#EDA57A", hover_color=BG, radius=22))
    name = "Union Grove Grade Crossing Program"       # the job the page is saved on; a drill through replaces it with the job that was clicked
    fid = "Filter" + hid("detail-job", 20)
    field = colref("dim_Project", "Project Name")
    pg.extra = {"filterConfig": {"filters": [{"name": fid, "field": field, "type": "Categorical", "howCreated": "Drillthrough",
                "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "dim_Project", "Type": 0}],
                           "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Project Name"}}],
                                                         "Values": [[{"Literal": {"Value": "'" + name + "'"}}]]}}}]}}]},
                "pageBinding": {"name": "Pod" + hid("detail-bind", 12), "type": "Drillthrough",
                                "parameters": [{"name": "Param_" + fid, "boundFilter": fid, "fieldExpr": field}]},
                "visibility": "HiddenInViewMode"}
    return pg


def page_model():
    pg = Page("model", "Star schema")
    title(pg, "Draw model title", "Page title: One model. Every question.")
    pg.add("diagram", ["Body", "Star schema"], 56, 250, 1124, 770, drawing("Draw model diagram", "Star schema", story.DRAW_ALT["Draw model diagram"]))
    t = table([(("Time View", "Time View"), "View"), ("Revenue", "Contract revenue")], "Eight views of one measure: contract revenue in 2026", totals=False, size=14, pad=5)
    t["query"].pop("sortDefinition", None)
    panel_visual(pg, "timeviews", "Calculation group", 1204, 250, 660, 440, t, filters=[eq_year("model-year", 2026)])
    pg.add("code", ["Body", "Calculation group"], 1204, 720, 660, 300, drawing("Draw time view code", "Code card", story.DRAW_ALT["Draw time view code"]))
    chrome(pg, "model")
    return pg


def eq_year(key, y):
    return {"name": "Filter" + hid(key, 20), "field": colref("dim_Date", "Year"), "type": "Categorical", "howCreated": "User",
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "dim_Date", "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Year"}}], "Values": [[{"Literal": {"Value": f"{y}L"}}]]}}}]}}


def page_security():
    pg = Page("security", "Security")
    title(pg, "Draw title security", "Page title: Who sees what.")
    for i in range(3):
        pg.add(f"role{i + 1}", ["Body", "Roles"], 56 + i * 608, 250, 592, 520, drawing(f"Draw role {i + 1}", f"Role card {i + 1}", story.DRAW_ALT[f"Draw role {i + 1}"]))
    pg.add("governance", ["Body", "Governance"], 56, 786, 1808, 236, drawing("Draw governance", "Governance", story.DRAW_ALT["Draw governance"]))
    chrome(pg, "security")
    return pg


def page_practice():
    pg = Page("practice", "Quality")
    title(pg, "Draw title practice", "Page title: Can you trust these numbers?")
    pg.add("repo", ["Body", "Top row"], 56, 250, 592, 396, drawing("Draw repo tree", "Source control", story.DRAW_ALT["Draw repo tree"]))
    pg.add("pipeline", ["Body", "Top row"], 672, 250, 592, 396, drawing("Draw pipeline", "Pipeline", story.DRAW_ALT["Draw pipeline"]))
    pg.add("speed", ["Body", "Top row"], 1288, 250, 576, 396, drawing("Draw speed bars", "Timed queries", story.DRAW_ALT["Draw speed bars"]))
    cols = [(("Evidence", "Row Order"), "#"), (("Evidence", "Item"), "Check"), (("Evidence", "Detail"), "What was compared"), (("Evidence", "Expected"), "Source files"), (("Evidence", "Actual"), "Model"), (("Evidence", "Result"), "Result")]
    t = titled(table(cols, "Reconciliation tests", totals=False, size=11, widths=[44, 300, 760, 260, 260, 140]), "Tests Title")
    t["query"]["sortDefinition"] = sort_by(("Evidence", "Row Order"), "Ascending")
    panel_visual(pg, "tests", "Tests", 56, 662, 1808, 360, t, filters=[eq_filter("tests", "Evidence", "Check Group", "Test")])
    chrome(pg, "practice")
    return pg


def page_terms():
    pg = Page("terms", "Glossary")
    T = "Terminology"
    pg.add("title", ["Header", "Page title"], 56, 104, 1500, 132, drawing("Draw title terms", "Title: Terms", "Page title: What the words mean."))
    pg.card_bg(56, 250, 300, 770)
    pg.add("s-category", ["Controls"], 62, 256, 288, 758, slicer(T, "Category", "Category", mode="Basic", sync=False, size=13))
    cols = [("Row Order", "#"), ("Category", "Category"), ("Term", "Term"), ("Stands For", "Stands for"), ("Meaning", "Meaning"), ("How Calculated", "How it is calculated"), ("How To Read", "How to read it")]
    panel_visual(pg, "terms", "Terms", 372, 250, 1492, 724, table([((T, c), n) for c, n in cols], "Terms", totals=False, size=12, widths=[40, 120, 120, 150, 300, 400, 310]))
    pg.items[-1]["v"]["visual"]["query"]["sortDefinition"] = sort_by((T, "Row Order"), "Ascending")
    pg.card_bg(372, 982, 1492, 38)
    pg.add("note", ["Footer"], 390, 988, 1450, 26, textbox([("Targets and health cutoffs are assumptions made for this concept report. They are not industry standards.", 13, INK)], "left", "assumption note"))
    chrome(pg, "terms")
    pg.add("resetview", ["Controls"], 1724, 118, 140, 44, button("Reset view", bookmark=reset_id(pg.key), outline="#3D5D62", align="center", hover="#24393D", radius=22))
    pg.resets = True
    return pg


def page_dictionary():
    pg = Page("dictionary", "Data dictionary")
    T = "Data Dictionary"
    pg.add("title", ["Header", "Page title"], 56, 104, 1500, 132, drawing("Draw title dictionary", "Title: Data dictionary", "Page title: Data dictionary."))
    for key, col, y, h in [("s-table", "Table", 250, 330), ("s-section", "Section", 594, 250), ("s-kind", "Kind", 858, 162)]:
        pg.card_bg(56, y, 300, h)
        pg.add(key, ["Controls"], 62, y + 6, 288, h - 12, slicer(T, col, col, mode="Basic", sync=False, size=12))

    def dtable(key, y, h, cols, widths, ttl):
        panel_visual(pg, key, "Dictionary tables", 372, y, 1492, h, table([((T, c), n) for c, n in cols], ttl, totals=False, size=12, widths=widths))
        v = pg.items[-1]["v"]["visual"]
        v["query"]["sortDefinition"] = sort_by((T, "Row Order"), "Ascending")
        v["objects"]["columnHeaders"][0]["properties"].update({"autoSizeColumnWidth": B(True), "columnAdjustment": S("fitToContent"), "defaultColumnWidth": D(90)})
    dtable("fields", 250, 410, [("Row Order", "#"), ("Table", "Table"), ("Kind", "Kind"), ("Field", "Field"), ("Data Type", "Data type"), ("Description", "Description"), ("Visibility", "Visibility")],
           [48, 150, 110, 270, 90, 700, 90], "Fields (click a row to see its definition and lineage below)")
    dtable("lineage", 672, 306, [("Row Order", "#"), ("Field", "Field"), ("Format", "Format"), ("Definition", "DAX, source column or rule"), ("Lineage", "Lineage")],
           [48, 210, 140, 500, 580], "Definition and lineage")
    pg.card_bg(372, 982, 1492, 38)
    check = pg.add("check", ["Footer"], 390, 988, 1450, 26, card("Dictionary Check", 13, INK, font=FONT, name="Card: dictionary coverage"))
    chrome(pg, "dictionary")
    pg.add("resetview", ["Controls"], 1724, 118, 140, 44, button("Reset view", bookmark=reset_id(pg.key), outline="#3D5D62", align="center", hover="#24393D", radius=22))
    pg.resets = True
    ids = {i["key"]: i["id"] for i in pg.items}
    for s_ in ["s-table", "s-section", "s-kind", "fields", "lineage"]:
        pg.interactions.append({"source": ids[s_], "target": check, "type": "NoFilter"})
    pg.interactions.append({"source": ids["lineage"], "target": ids["fields"], "type": "NoFilter"})
    return pg


# ---------------- artwork ----------------
def vgrad(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((w, h)).convert("RGBA")


def chevrons(img, x, y, scale, alpha, n=3):
    """bands echoing the arch in the logo"""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(n):
        ox = x + i * 34 * scale
        d.line([(ox, y), (ox + 150 * scale, y + 150 * scale), (ox, y + 300 * scale)], fill=(224, 138, 75, max(alpha - i * 6, 4)), width=max(2, int(5 * scale)), joint="curve")
    img.alpha_composite(layer)


def background(path, cards, cover=False):
    img = vgrad(1920, 1080, (19, 21, 26), (10, 11, 13))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([1100, -420, 2300, 480], fill=(224, 138, 75, 26))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
    chevrons(img, 1500 if not cover else 1560, 620, 2.2, 16)
    d = ImageDraw.Draw(img)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for x, y, w, h, _ in cards:
        sd.rounded_rectangle([x, y + 6, x + w, y + h + 6], 18, fill=(0, 0, 0, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    for x, y, w, h, _ in cards:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x, y, x + w - 1, y + h - 1], 18, fill=(20, 22, 26, 255), outline=(43, 47, 55, 255), width=1)
    img.convert("RGB").save(path, optimize=True)


def panel_art(path):
    img = Image.new("RGBA", (400, 1080), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([8, 0, 400, 1080], fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    body = Image.new("RGBA", (384, 1080), (20, 38, 42, 255))
    ImageDraw.Draw(body).rectangle([0, 0, 383, 4], fill=(224, 138, 75, 255))
    ImageDraw.Draw(body).line([(0, 0), (0, 1080)], fill=(43, 47, 55, 255), width=1)
    img.paste(body, (16, 0))
    img.save(path)


def scrim_art(path):
    Image.new("RGBA", (64, 36), (0, 0, 0, 170)).resize((1920, 1080)).save(path)


def about_art(path):
    img = Image.new("RGBA", (1100, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 1099, 639], 24, fill=(20, 38, 42, 255), outline=(224, 138, 75, 255), width=2)
    img.save(path)


def hero_art(root, path):
    """Photo cut to an arch, graded dark with copper arcs: the logo's arch echoed."""
    W, H = 860, 500
    src = os.path.join(root, "brand", "web", "04-sunset-truss.jpg")
    im = Image.open(src).convert("RGB")
    sw, sh = im.size
    ch = int(sw * H / W)
    top = max(0, min(sh - ch, 50))
    im = im.crop((0, top, sw, top + ch)).resize((W, H), Image.LANCZOS)
    g = im.convert("L").convert("RGB")
    im = Image.blend(g, im, 0.62)
    im = Image.eval(im, lambda v: int(v * 0.78))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(160):
        sd.rectangle([0, H - i, W, H - i], fill=(12, 26, 28, int(200 * (1 - i / 160))))
    im = im.convert("RGBA")
    im.alpha_composite(shade)
    mask = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, W * 2 - 1, H * 4 - 1], fill=255)   # arch: the top half of a tall ellipse, springline on the bottom edge
    mask = mask.resize((W, H), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    d = ImageDraw.Draw(out)
    for o, a in ((0, 255), (22, 170), (44, 100)):
        d.arc([o + 3, o + 3, W - 3 - o, 2 * H - 3 - o], start=180, end=360, fill=(224, 138, 75, a), width=5)
    out.save(path)


# ---------------- structure ----------------
ORDER = ["About panel", "Filter panel", "Header", "Controls", "Body", "Footer"]
HIDDEN_GROUPS = {"About panel", "Filter panel"}


def bbox(ns):
    x, y = min(n["x"] for n in ns), min(n["y"] for n in ns)
    return x, y, max(n["x"] + n["w"] for n in ns) - x, max(n["y"] + n["h"] for n in ns) - y


def group_node(pg, name, key, kids, z, tab):
    x, y, w, h = bbox(kids)
    gid = hid(f"grp-{pg.key}-{key}")
    ordered = sorted(kids, key=lambda k: (k["y"], k["x"], k["z"]))
    for i, k in enumerate(ordered):
        k["tab"] = (len(ordered) - i) * 10
    for k in kids:
        k["v"]["parentGroupName"] = gid
        k["v"]["position"] = {"x": k["x"] - x, "y": k["y"] - y, "z": k["z"], "height": k["h"], "width": k["w"], "tabOrder": k["tab"]}
    v = {"$schema": S_VIS, "name": gid, "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab}, "visualGroup": {"displayName": name, "groupMode": "ScaleMode"}}
    return dict(x=x, y=y, w=w, h=h, z=z, v=v, kids=kids, id=gid)


def structure(pg):
    tops = {}
    for it in pg.items:
        t = tops.setdefault(it["path"][0], {"direct": [], "subs": {}})
        (t["subs"].setdefault(it["path"][1], []) if len(it["path"]) > 1 else t["direct"]).append(it)
    names = [n for n in ORDER if n in tops]
    out = []

    def walk(n):
        out.append(n["v"])
        for k in n.get("kids", []):
            walk(k)
    for i, name in enumerate(names):
        t = tops[name]
        subs = sorted(t["subs"].items(), key=lambda s: (bbox(s[1])[1], bbox(s[1])[0]))
        nodes = [group_node(pg, sn, f"{name}-{sn}", items, (len(subs) - j) * 100, (len(subs) - j) * 10) for j, (sn, items) in enumerate(subs)]
        top = group_node(pg, name, name, t["direct"] + nodes, (len(names) - i) * 1000, (len(names) - i) * 10)
        if name in HIDDEN_GROUPS and ((name == "About panel" and os.environ.get("SHOW_ABOUT") != "1") or (name == "Filter panel" and HIDE)):
            top["v"]["isHidden"] = True
        walk(top)
    return out


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def cover_band(root, path):
    """Full-width photo band for the year end cover: graded dark, fading to the left where the headline sits."""
    W, H = 1808, 300
    im = Image.open(os.path.join(root, "brand", "web", "02-paving-crew.jpg")).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    top = max(0, min(im.height - H, int((im.height - H) * 0.5)))
    im = im.crop((0, top, W, top + H))
    im = Image.blend(Image.new("RGB", im.size, (12, 26, 28)), im, 0.55)
    ramp = Image.new("L", (W, 1))
    for x in range(W):
        t = x / (W - 1)
        ramp.putpixel((x, 0), int(235 * max(0.0, min(1.0, 1.0 - (t - 0.12) / 0.62))) + 20)
    solid = Image.new("RGB", (W, H), (12, 26, 28))
    im = Image.composite(solid, im, ramp.resize((W, H)))
    im.save(path, "JPEG", quality=88)


def rimg(item):
    return {"image": {"name": S(item), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": item}}}, "scaling": S("Fit")}}


def build(root):
    report = os.path.join(root, "OwenCore.Report")
    defn = os.path.join(report, "definition")
    res = os.path.join(report, "StaticResources", "RegisteredResources")
    os.makedirs(res, exist_ok=True)
    pages = [page_cover(), page_example(), page_model_health(), page_detail(), page_model(), page_security(), page_practice(), page_terms(), page_dictionary()]
    used = {}
    for pg in pages:
        blob = json.dumps([i["v"] for i in pg.items])
        for x in md.M:
            if f'"_Measures.{x["name"]}"' in blob or json.dumps(mearef(x["name"])) in blob:
                used.setdefault(x["name"], []).append(pg.title)
    shutil.rmtree(os.path.join(defn, "pages"), ignore_errors=True)
    items = []
    panel_art(os.path.join(res, PANEL))
    scrim_art(os.path.join(res, SCRIM))
    about_art(os.path.join(res, APANEL))
    hero_art(root, os.path.join(res, HERO))
    cover_band(root, os.path.join(res, BAND))
    items += [{"name": n, "path": n, "type": "Image"} for n in [PANEL, SCRIM, APANEL, HERO, BAND]]
    for pg in pages:
        art_bytes = hashlib.sha1(json.dumps(pg.cards).encode()).hexdigest()[:8]
        bg = f"bg-{pg.key}-{art_bytes}.png"
        background(os.path.join(res, bg), pg.cards, cover=pg.key == "cover")
        items.append({"name": bg, "path": bg, "type": "Image"})
        pdir = os.path.join(defn, "pages", pg.id)
        page = {"$schema": S_PAGE, "name": pg.id, "displayName": pg.title, "displayOption": "FitToPage", "height": 1080, "width": 1920,
                "objects": {"background": plain({**rimg(bg), "transparency": D(0)}), "outspace": plain({"color": COL("#000000"), "transparency": D(0)})}}
        page["objects"]["background"][0]["properties"]["image"] = rimg(bg)
        if pg.interactions:
            page["visualInteractions"] = pg.interactions
        page.update(pg.extra)
        dump(os.path.join(pdir, "page.json"), page)
        for v in structure(pg):
            dump(os.path.join(pdir, "visuals", v["name"], "visual.json"), v)
    dump(os.path.join(defn, "pages", "pages.json"), {"$schema": S_PAGES, "pageOrder": [p.id for p in pages], "activePageName": pages[0].id})
    bdir = os.path.join(defn, "bookmarks")
    shutil.rmtree(bdir, ignore_errors=True)
    names = []
    for pg in pages:
        for gname, ids, bms in pg.overlays:
            gid = hid(f"grp-{pg.key}-{gname}")
            for bid, label, hidden in bms:
                containers = {i: {"singleVisual": {}} for i in ids}
                dump(os.path.join(bdir, f"{bid}.bookmark.json"), {"$schema": S_BM, "displayName": label, "name": bid,
                     "options": {"targetVisualNames": ids + [gid], "suppressData": True, "suppressDisplay": False, "suppressActiveSection": False, "applyOnlyToTargetVisuals": True},
                     "explorationState": {"version": "1.3", "activeSection": pg.id, "sections": {pg.id: {"visualContainers": containers, "visualContainerGroups": {gid: {"isHidden": hidden}}}}}})
                names.append({"name": bid})
        if getattr(pg, "resets", False):
            state = reset_state(pg)
            bid = reset_id(pg.key)
            dump(os.path.join(bdir, f"{bid}.bookmark.json"), {"$schema": S_BM, "displayName": f"{pg.title}: reset view", "name": bid,
                 "options": {"targetVisualNames": list(state), "applyOnlyToTargetVisuals": True, "suppressDisplay": True, "suppressActiveSection": True},
                 "explorationState": {"version": "1.3", "activeSection": pg.id, "sections": {pg.id: {"visualContainers": state}}}})
            names.append({"name": bid})
    dump(os.path.join(bdir, "bookmarks.json"), {"$schema": S_BMS, "items": names})
    theme = "OwenCoreConcept34067003.json"
    dump(os.path.join(res, theme), {"name": theme, "dataColors": [YELLOW, AMBER, SKY, "#9FB0AE", "#FF6B5E", "#C792EA", "#F0A868", "#E4E0D6"],
                                    "background": SURF, "foreground": INK, "tableAccent": YELLOW, "good": GOOD, "bad": BAD, "neutral": AMBER,
                                    "textClasses": {"label": {"fontFace": FONT, "color": INK}, "title": {"fontFace": FS, "color": INK}, "callout": {"fontFace": FS, "color": INK}}})
    items.append({"name": theme, "path": theme, "type": "CustomTheme"})
    keep = {i["name"] for i in items}
    for f in os.listdir(res):
        if f not in keep:
            os.remove(os.path.join(res, f))
    rpath = os.path.join(defn, "report.json")
    rep = json.load(open(rpath, encoding="utf-8-sig"))
    rep["themeCollection"]["customTheme"] = {"name": theme, "reportVersionAtImport": rep["themeCollection"]["baseTheme"]["reportVersionAtImport"], "type": "RegisteredResources"}
    rep["resourcePackages"] = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"] + [{"name": "RegisteredResources", "type": "RegisteredResources", "items": items}]
    rep.setdefault("objects", {})["outspacePane"] = plain({"expanded": B(False), "visible": B(False)})
    dump(rpath, rep)
    print("report:", ", ".join(f"{p.title}={len(p.items)}" for p in pages))
    return used

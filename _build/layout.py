"""Arranges the "All tables" model view: shared dimensions in the middle, facts above and
below, each fact's own dimensions outside, disconnected tables in a column on the right.
Run with Power BI Desktop closed; Desktop overwrites diagramLayout.json when it saves."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "OwenCore.SemanticModel", "diagramLayout.json")
W = 234
TOP_DIM, TOP_FACT, CENTER, LOW_FACT, LOW_DIM, SIDE = 0, 270, 650, 1030, 1420, 2300

# table: (x, y, height)
POS = {
    "dim_Craft": (190, TOP_DIM, 176), "dim_Event Type": (570, TOP_DIM, 176),
    "dim_Test Type": (950, TOP_DIM, 176), "dim_Cost Code": (1330, TOP_DIM, 176),
    "fct_Timesheet": (190, TOP_FACT, 248), "fct_Safety Event": (570, TOP_FACT, 248),
    "fct_Quality Test": (950, TOP_FACT, 248), "fct_Cost": (1330, TOP_FACT, 248),
    "dim_Date": (380, CENTER, 248), "dim_Project": (880, CENTER, 248), "dim_Company": (1380, CENTER, 248),
    "fct_Progress": (0, LOW_FACT, 248), "fct_Change Order": (380, LOW_FACT, 248),
    "fct_Nonconformance": (760, LOW_FACT, 248), "fct_Equipment Usage": (1320, LOW_FACT, 248),
    "fct_Plant Production": (1760, LOW_FACT, 248),
    "dim_Equipment": (1320, LOW_DIM, 200), "dim_Plant": (1630, LOW_DIM, 200), "dim_Material": (1900, LOW_DIM, 200),
    "_Measures": (SIDE, 0, 200), "Time View": (SIDE, 240, 128), "Trend Mode": (SIDE, 408, 128),
    "User Access": (SIDE, 576, 152), "Data Dictionary": (SIDE, 768, 248), "Terminology": (SIDE, 1056, 248),
}

with open(PATH, encoding="utf-8-sig") as f:
    doc = json.load(f)
view = doc["diagrams"][0]
missing = {n["nodeIndex"] for n in view["nodes"]} ^ set(POS)
if missing:
    raise SystemExit(f"layout.py and the diagram disagree about: {sorted(missing)}")
for node in view["nodes"]:
    x, y, h = POS[node["nodeIndex"]]
    node["location"] = {"x": x, "y": y}
    node["size"] = {"height": h, "width": W}
view["scrollPosition"] = {"x": 0, "y": 0}
view["zoomValue"] = 40
with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(json.dumps(doc, indent=2).replace("\n", "\r\n"))
print(len(view["nodes"]), "tables placed")

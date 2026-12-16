# OwenCore Civil Group: portfolio concept report (first iteration)

- **What it is:** a Power BI report for a fictional civil engineering company. It shows open jobs, cost and schedule health, safety, quality, and how the model is built and tested.
- **Company:** OwenCore Civil Group is fictional. Headquarters in Minneapolis, with a Toronto office. Its seven regional businesses are fictional too. The backstory is in `brand/backstory.md`.
- **Data:** synthetic, from a fixed seed in `_build/gen_data.py`. Every company, project, person and number is invented.
- **Photos and logo:** four free Pexels photos (sources in `brand/sources.md`) and a logo drawn for this project.
- **Status:** first iteration. Built, checked offline and tested in Power BI Desktop (owner confirmed 2026-12-16; screenshots are in `outputs/2026-12-14_gate-*`). See `progress.md` for the latest round.
- **Timing figures:** the timed-query numbers come from an earlier run on fabricated data. They show the method, not production performance.

## Pages
| Page | Message |
|---|---|
| Cover | Six engineering claims, each with a live figure and a link to its proof |
| The example | Open jobs read job by job: scatter of cost and schedule health, a cost curve, the at-risk table |
| Job detail | Hidden drill-through page: one job's health, cost curve, change orders, safety and quality |
| Model | Star schema with live row counts, the Time View calculation group |
| Security | Three roles, each with a tested result |
| Practice | Source control tree, pipeline stages, timed queries, reconciliation tests |
| Terms | Plain-English definitions |
| Dictionary | Every table, column, measure, calculation item, relationship and role, read from the model |

## Visuals
- Drawn as SVG measures (live, so numbers follow filters): headlines, page titles, the cover tile, the model diagram, security cards, governance, repo tree, pipeline, the cost curves on the example and job pages, and the timed-query bars.
- Kept native (they need hover, sorting or cross-filtering): the scatter, the at-risk and reconciliation tables, the dictionary tables, slicers, buttons, and the drill-through.

## Layout
| Path | What |
|---|---|
| `OwenCore.pbip` | Open this in Power BI Desktop |
| `OwenCore.Report/`, `OwenCore.SemanticModel/` | PBIR report and TMDL model, written by `_build/build.py` |
| `data/` | CSV source files, plus `evidence.csv` written by the test scripts |
| `brand/` | Logo (SVG and PNG), backstory, photo sources, cover photos in `web/` |
| `tests/` | `baseline.py` (figures from the raw files only), DAX tests, timings, evidence script |
| `pipelines/azure-pipelines.yml` | Pipeline sketch. Not run: there is no Azure DevOps project or workspace |
| `_build/` | Generators. `gen_data.py` (data), `model.py` and `story.py` and `drawings.py` (model and drawn measures), `report.py` (pages), `build.py` (writes everything) |
| `docs/` | This file, decisions, progress, claims, click checklist |
| `validation/` | Static checks and colour-vision check from this iteration |

## Rebuilding
Close Power BI Desktop without saving, then run `python _build/build.py` from the project folder. It writes the model and the report. Reopen the PBIP and click Refresh once. `python _build/build.py --report` leaves the model alone.

## What is not here
No paginated report, no sensitivity labels, no live deployment, no query folding (the source is CSV). The Company Manager role is tested with a stand-in sign-in name, because Desktop refuses invented names for View as.

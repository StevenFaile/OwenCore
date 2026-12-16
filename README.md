# OwenCore Civil Group: Power BI concept report

A concept Power BI report for a fictional civil engineering company. It shows open jobs, cost and schedule health, safety, quality, and how the model is built and checked.

Everything in this repository is invented: the company, its projects, people and numbers. The data comes from a fixed seed in `_build/gen_data.py`.

## What is here

| Path | What it is |
|---|---|
| `OwenCore.pbip` | Power BI project file. Open it in Power BI Desktop. |
| `OwenCore.SemanticModel/` | The semantic model as TMDL: tables, relationships, DAX measures, calculation group and roles. |
| `OwenCore.Report/` | The report pages and visuals as PBIR. |
| `data/` | The CSV files the model loads (synthetic). |
| `_build/` | Python scripts that generate the data and build the report files. |
| `tests/baseline.py` | Works out the expected figures from the CSV files, without the model. |
| `tests/queries.dax` | DAX queries used to check the measures. |
| `validation/colour.md` | Colour-contrast check notes. |
| `docs/` | Model documentation and measure lineage. |
| `brand/` | Logo, backstory and photo sources. Photos are from Pexels. |

## Before you open it

1. Open `OwenCore.SemanticModel/definition/expressions.tmdl` and set the data folder parameter (`FolderPath`) to the full path of the `data` folder on your machine. The value is a placeholder until you do this.
2. Open `OwenCore.pbip` in Power BI Desktop, then click Refresh once.

## Status

First iteration. Built, checked offline and tested in Power BI Desktop. See `docs/` for the measure lineage and decisions.

The timed-query figures come from an earlier run on fabricated data. They show how the timing is measured, not production performance. Rerun the timing scripts before quoting any figure.

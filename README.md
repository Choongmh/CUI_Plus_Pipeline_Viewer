# CUI+ Pipe Flow Viewer

**Author:** Choong Ming Hang (B.CS Data Science, University of Malaya)

An interactive HTML viewer for **Corrosion Under Insulation (CUI)** inspection data.
Inspection-report content (Section A drawing, Section B findings, RT thickness readings,
Section C summary) is structured into an Excel workbook, converted by a Python build
script into `data.js`, and shown in a single-page viewer with a traced pipe route,
colour-coded Finding Category (NFFS / PT / N/A), thickness tables and photo evidence.

> **Data note:** This is an anonymised academic version. Line tags, ISO/P&ID numbers,
> report numbers, contractor and inspector names are replaced with `DEMO` identifiers.
> Source reports and P&IDs are not included; the *Report* and *P&ID* buttons show a notice.

## Pipeline
```
data/CUI_Pipe_Flow_Data.xlsx ─┐
photo/<Pipe ID>/*.jpg ────────┼──► build/build_viewer.py ──► viewer/data.js ──► viewer/index.html
isometric/<Pipe ID>.png ──────┘
```

## Run
```bash
pip install openpyxl
cd build && python build_viewer.py      # validates links and writes viewer/data.js
# then open viewer/index.html in a browser
```

## Workbook sheets
| Sheet | Purpose |
|---|---|
| Report Register | One row per pipe / report, review status |
| Pipe Info | Page-1 data, Summary of Findings, Section C text |
| Section B | One row per finding box (photo, findings, category, criticality) |
| Pipe Route | Inspected locations in flow order + drawing coordinates; Finding Category by formula (worst of NFFS > PT > N/A) |
| Thickness | One row per RT / pit-gauge reading |
| Pipe Network | Connections between lines / equipment |
| Drawing | Traced route geometry (view, start, main, branch, stub) |
| Questions | Data-validation issues raised for engineering review |
| Legend & Log | Rules and change log |

## Extraction rule
Only information written in the source report is stored. Unclear items are recorded
in the *Questions* sheet instead of being guessed.

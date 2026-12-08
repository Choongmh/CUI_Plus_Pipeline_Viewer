# CUI+ Pipe Flow Viewer

> An interactive web viewer that turns pipe-by-pipe **Corrosion Under Insulation (CUI)** inspection findings into one clear, clickable view of each pipeline — from start to end.

🔗 **Live demo:** [CUI+ Pipe Flow Viewer](https://choongmh.github.io/CUI_Plus_Pipeline_Viewer/viewer/)

**Author:** Choong Ming Hang — B.CS (Data Science), University of Malaya
**Project type:** Industrial project (internship), personal portfolio version
**Guided by:** Tang Horng Eng – Ir. CEng

<!-- Add a screenshot or GIF of the viewer here, e.g. -->
<!-- ![CUI+ Pipe Flow Viewer](docs/screenshot.png) -->

---

## Table of contents
1. [The problem](#1-the-problem)
2. [The CUI+ approach](#2-the-cui-approach)
3. [Why this viewer was built](#3-why-this-viewer-was-built)
4. [Objectives](#4-objectives)
5. [How it solves the problem](#5-how-it-solves-the-problem)
6. [Key features](#6-key-features)
7. [How it works – end-to-end pipeline](#7-how-it-works--end-to-end-pipeline)
8. [Data model (Excel workbook)](#8-data-model-excel-workbook)
9. [Repository structure](#9-repository-structure)
10. [Getting started](#10-getting-started)
11. [Tech stack](#11-tech-stack)
12. [Limitations](#12-limitations)
13. [Future work](#13-future-work)
14. [Acknowledgement](#14-acknowledgement)

---

## 1. The problem

**Corrosion Under Insulation (CUI)** is corrosion of steel piping that happens *beneath* thermal or personnel-protection insulation. It is one of the hardest integrity threats to manage in process plants:

- **It is hidden.** Damage cannot be seen without removing insulation, so inspection is costly and can only cover selected locations.
- **It is location-specific.** Two points on the same pipe can be in very different condition — e.g. one elbow severely thinned while the next is healthy — depending on how water enters and moves along the pipe.
- **Evidence is fragmented.** Inspection results are written as one report per line (usually PDF): a drawing, photo boxes with findings, thickness readings and a summary. Each report stands alone, so it is hard to:
  - see the **whole route** of a pipe and where each finding sits on it,
  - tell which locations were only **mentioned**, which were **inspected**, and which were **measured**,
  - compare **related lines** (e.g. branches from the same header),
  - reuse the findings as **structured data** for risk assessment or prediction models.

As a result, decisions on *where to open insulation next* rely heavily on manual reading of many separate reports, and prediction models lack reliable, location-level evidence.

---

## 2. The CUI+ approach

CUI+ is an industrial initiative to move CUI management from scattered documents towards **data-driven, location-level decision making**. The general idea:

1. **Structure the evidence** – capture inspection report content (locations, findings, thickness, recommendations) as consistent data instead of free-form PDFs.
2. **Understand the pipe as a whole** – place every finding on the pipe route so patterns along the line become visible.
3. **Support better decisions** – use this structured, location-level evidence to strengthen risk assessment and help decide where inspection effort should go.

---

## 3. Why this viewer was built

Before any model can use inspection evidence, people need to **trust and understand** it. This viewer is the first building block of that workflow. It answers, for each pipe:

- *How does the pipe run, from start to end, and what is it connected to?*
- *Which locations does the report mention, and which were measured (RT / UT / pit gauge)?*
- *What was found at each location, how severe is it, and what was recommended?*

It gives engineers, reviewers and managers **one consistent view** instead of flipping through pages of separate reports.

---

## 4. Objectives

1. **Consolidate** inspection report content into a single, structured Excel workbook.
2. **Visualise** each pipe as a route with every inspected location placed in flow order.
3. **Highlight severity** clearly using the report's own Finding Category (NFFS / PT / N/A).
4. **Preserve traceability** – every value shown can be traced back to a specific report section.
5. **Link related pipes** so lines sharing a header or connection can be explored together.
6. **Keep it simple to maintain** – update Excel, run one script, refresh the page.

---

## 5. How it solves the problem

| Problem | Before | With the viewer |
|---|---|---|
| Hidden, location-specific damage | Findings spread across pages | Every location shown on the pipe route, colour-coded by severity |
| Mentioned vs measured unclear | Must read drawing, photo boxes and tables separately | ◆ marks locations with thickness readings; table lists every reading |
| Hard to see the whole pipe | One report at a time | Full route from start to end, including branches and multi-sheet drawings |
| Related lines hard to compare | No link between reports | Connection bar links upstream / downstream / sister lines with one click |
| Evidence not reusable | Locked in PDFs | Clean Excel + generated JSON, ready for analysis and future models |
| Trust in data | Manual copying, unclear sources | Strict rule: only what the report states; unclear items logged as questions |

---

## 6. Key features

- **Pipe selector** – switch between pipelines from a dropdown.
- **Pipe connection bar** – shows where the pipe comes from and goes to, plus other lines from the same upstream (clickable when they exist in the dataset).
- **Header cards** – line details such as service, unit, material, size, nominal / minimum thickness, operating and design conditions.
- **Interactive pipe route** – traced from the inspection isometric:
  - points coloured by **Finding Category**: 🔴 NFFS · 🟠 PT · ⚪ N/A
  - **◆** = thickness recorded, **●** = no thickness reading
  - flow arrows, START marker, branches, untagged connections (grey dashed)
  - **multi-page drawings** with ◀ 1/2 ▶ navigation
- **Location details panel** – click any point to see the inspection photo, findings, findings description, recommendation, damage mechanism, criticality and remaining life, laid out like the original report box.
- **Thickness table** – method, NDT location, reading, T_nom / T_min, stated wall loss, date and source.
- **Locations in flow order** – sortable overview table; selecting a row highlights the point on the drawing and switches drawing page if needed.
- **At-a-glance summary** – counts of locations, readings and Finding Categories.
- **Isometric reference** – open the original isometric drawing (all sheets) for cross-checking.

---

## 7. How it works – end-to-end pipeline

```
 ┌───────────────────────┐
 │ Inspection reports    │  drawing · photo boxes · thickness · summary
 └──────────┬────────────┘
            │ 1. Extract (only what the report states)
            ▼
 ┌───────────────────────┐
 │ data/                 │  CUI_Pipe_Flow_Data.xlsx  (single source of truth)
 │ photo/  isometric/    │  images named by Pipe ID / Box ID
 └──────────┬────────────┘
            │ 2. Build:  python build/build_viewer.py
            │    • reads all sheets
            │    • validates links (boxes, photos, drawings, thickness)
            │    • stops and lists errors if anything is missing
            ▼
 ┌───────────────────────┐
 │ viewer/data.js        │  window.CUI_DATA = { pipes: [...], network: [...] }
 └──────────┬────────────┘
            │ 3. Render (in the browser)
            ▼
 ┌───────────────────────┐
 │ viewer/index.html     │  HTML + CSS + vanilla JavaScript + SVG
 └──────────┬────────────┘
            │ 4. Publish:  git push → GitHub Actions → GitHub Pages
            ▼
       🌐 Live website
```

**Step by step**

1. **Extract** – report content is entered into `data/CUI_Pipe_Flow_Data.xlsx`. All data shown in the viewer comes from this workbook (and the images in `photo/` and `isometric/`).
2. **Build** – `build_viewer.py` converts the workbook into `viewer/data.js`. It also checks that every referenced photo, isometric image, Section B box and thickness location exists, so broken links never reach the website.
3. **Render** – `index.html` loads `data.js` and draws everything client-side: the SVG pipe route, coloured points, tables and detail panels. No server-side code or database is needed.
4. **Publish** – pushing to GitHub triggers a GitHub Actions workflow that deploys the static files to GitHub Pages.

> The website never reads the Excel file directly — it only reads `data.js`. Always run the build after editing the workbook.

---

## 8. Data model (Excel workbook)

| Sheet | One row per | Purpose |
|---|---|---|
| **Report Register** | Report / pipe | Pipe ID, report reference, file names, review status |
| **Pipe Info** | Pipe | Header data, Summary of Findings, Section C summary |
| **Section B** | Finding box | Photo, findings, description, recommendation, Finding Category, criticality, remaining life |
| **Pipe Route** | Location | Flow order, linked finding boxes, inspection legend, Finding Category (formula: worst of NFFS > PT > N/A), drawing position |
| **Thickness** | Reading | RT / UT / pit-gauge readings with T_nom, T_min, date and source |
| **Pipe Network** | Connection | Links between lines / equipment with source wording |
| **Drawing** | Drawing element | Traced route geometry: `view`, `start`, `main`, `branch`, `stub` |
| **Questions** | Open issue | Data-validation questions raised for engineering review |
| **Legend & Log** | Rule / change | Extraction rules and change log |

**Extraction rule:** only information written in the source report is stored. Where the report says N/A, N/A is stored; unclear items are recorded in **Questions** instead of being guessed.

---

## 9. Repository structure

```
CUI_Plus_Pipeline_Viewer/
├── .github/workflows/      # GitHub Pages deployment
├── build/
│   └── build_viewer.py     # Excel → viewer/data.js (with validation)
├── data/
│   └── CUI_Pipe_Flow_Data.xlsx
├── isometric/              # <PipeID>.png or <PipeID>a.png, <PipeID>b.png …
├── photo/
│   └── <PipeID>/<BoxID>.jpg
├── viewer/
│   ├── index.html          # the viewer (open this)
│   └── data.js             # generated – do not edit by hand
└── README.md
```

---

## 10. Getting started

**View online:** open the [live demo](https://choongmh.github.io/CUI_Plus_Pipeline_Viewer/viewer/).

**Run locally**
```bash
git clone https://github.com/Choongmh/CUI_Plus_Pipeline_Viewer.git
cd CUI_Plus_Pipeline_Viewer
# open viewer/index.html in your browser
```

**Update the data**
```bash
pip install openpyxl
# 1. edit data/CUI_Pipe_Flow_Data.xlsx (close Excel before building)
# 2. add photos to photo/<PipeID>/ and drawings to isometric/
cd build
python build_viewer.py        # → "OK - n pipe(s) ..." or a list of errors to fix
# 3. refresh viewer/index.html, then commit and push to update the website
```

---

## 11. Tech stack

| Layer | Tools |
|---|---|
| Data entry | Microsoft Excel (structured sheets + formulas) |
| Build / validation | Python 3, openpyxl |
| Front end | HTML5, CSS, vanilla JavaScript, SVG (no frameworks) |
| Hosting | GitHub Pages + GitHub Actions |

---

## 12. Limitations

- Pipe routes are **schematic traces** of the isometric drawings – correct in order and shape, not to scale.
- Flow direction and start points are shown only where the report states them.
- Data entry from reports is currently manual.
- As a static site, it has no user login or in-browser editing.

---

## 13. Future work

- **3D visualisation** – view pipe routes and findings in an interactive 3D model.
- **AI integration** – assist extraction from inspection reports and support CUI risk insights.
- **Search and filters** – find locations across all pipes; filter by Finding Category or measurement type.
- **Network overview** – one map linking all related pipes and headers.
- **Export** – one-click PDF / image of a pipe view for reports and presentations.
- **Platform integration** – connect to a central data platform instead of a standalone workbook.

---

## 14. Acknowledgement

This project was developed as part of an industrial project during my internship.
Special thanks to **Tang Horng Eng – Ir. CEng** for his guidance and technical direction throughout the project.

---

*© Choong Ming Hang. Shared as a portfolio project.*

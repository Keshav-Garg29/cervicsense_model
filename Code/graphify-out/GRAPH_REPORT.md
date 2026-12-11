# Graph Report - Code  (2026-12-11)

## Corpus Check
- 31 files · ~12,688 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 84 file(s) not represented in the graph (top: .mat 77, (none) 3, .csv 3)

## Summary
- 270 nodes · 490 edges · 18 communities (10 shown, 8 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5fd4c96`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Cervisense feasibility plan
- download.py
- Implementation steps by ticket
- Codex Hook Configuration
- Agent Skills Lock
- patient_reference.py
- dataset
- test_download.py
- GitHub Issues
- test_upload.py
- Cervisense
- Use invasive carcinoma as the v1 target
- domain.md
- upload.js
- development_report.py

## God Nodes (most connected - your core abstractions)
1. `inspect_patient()` - 14 edges
2. `patient_file()` - 14 edges
3. `invasive_pixel_masks()` - 13 edges
4. `read_patient_references()` - 12 edges
5. `alignment_sheets()` - 11 edges
6. `report()` - 11 edges
7. `DatasetConfig` - 11 edges
8. `UploadBrowserTests` - 11 edges
9. `import_patient()` - 11 edges
10. `prepare_dataset()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `report()` --references--> `DatasetConfig`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py
- `plot_lighting()` --calls--> `patient_file()`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py
- `plot_lighting()` --calls--> `read_rgb()`  [EXTRACTED]
  notebooks/development_report.py → src/data/eda.py
- `alignment_sheets()` --calls--> `patient_file()`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py
- `alignment_sheets()` --calls--> `read_maps()`  [EXTRACTED]
  notebooks/development_report.py → src/data/eda.py

## Import Cycles
- None detected.

## Communities (18 total, 8 thin omitted)

### Community 0 - "Cervisense feasibility plan"
Cohesion: 0.07
Nodes (34): Aligned image and mask transforms, Annotation map and outlier mask, Cervisense feasibility plan, Clinical metadata, Graphify incremental update, Graphify query and navigation, Graphify workflow, Heatmap and patient score (+26 more)

### Community 1 - "download.py"
Cohesion: 0.10
Nodes (13): DatasetConfig, download_file(), export_patient_split(), extract_patient_files(), import_patient(), import_patients(), load_config(), main() (+5 more)

### Community 2 - "Implementation steps by ticket"
Cohesion: 0.13
Nodes (14): #10 — Evaluate camera transfer and validate box probabilities, #11 — Gate browser percentages on camera validation, #2 — Import HyCervix and verify the patient split, #3 — Build the browser upload and results workflow, #4 — Settle the label policy and patient reference rules, #5 — Run and export development-only EDA, #6 — Build and verify shared RGB preprocessing, #7 — Train Model 1 and demo it in the browser (+6 more)

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

### Community 6 - "patient_reference.py"
Cohesion: 0.13
Nodes (9): read_patients(), write_csv(), main(), _normalize(), PatientReference, read_patient_references(), _resolve_reference(), summarize_patient_references() (+1 more)

### Community 7 - "dataset"
Cohesion: 0.17
Nodes (11): dataset, clinical_csv, development_folds, files_url, fold_manifest, patient_count, patient_manifest, raw_dir (+3 more)

### Community 9 - "GitHub Issues"
Cohesion: 0.29
Nodes (5): GitHub Issues, Pull requests, Wayfinding, Work with tickets, Triage labels

### Community 12 - "Use invasive carcinoma as the v1 target"
Cohesion: 0.29
Nodes (5): Flag CIN3 and invasive carcinoma in v1, Benchmark and display decisions, Patient reference labels, Pixel eligibility, Use invasive carcinoma as the v1 target

### Community 15 - "upload.js"
Cohesion: 0.15
Nodes (17): predict(), colorPhotoType(), hasThreeJpegComponents(), PNG_COLOR_TYPES, PNG_SIGNATURE, clearResult(), decodePhoto(), error (+9 more)

### Community 17 - "development_report.py"
Cohesion: 0.09
Nodes (18): alignment_sheets(), export_table(), label_coverage(), plot_lighting(), plot_regions(), report(), save(), patient_file() (+10 more)

## Knowledge Gaps
- **6 isolated node(s):** `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities`, `Graphify incremental update`, `Graphify query and navigation` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 110 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `patient_file()` connect `development_report.py` to `download.py`, `patient_reference.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **What connects `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Cervisense feasibility plan` be split into smaller, more focused modules?**
  _Cohesion score 0.0746031746031746 - nodes in this community are weakly interconnected._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09871794871794871 - nodes in this community are weakly interconnected._
- **Should `Implementation steps by ticket` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Should `patient_reference.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12873563218390804 - nodes in this community are weakly interconnected._
- **Should `test_upload.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._
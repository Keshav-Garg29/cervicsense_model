# Graph Report - Code  (2026-12-12)

## Corpus Check
- 43 files · ~16,165 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 84 file(s) not represented in the graph (top: .mat 77, (none) 3, .csv 3)

## Summary
- 378 nodes · 780 edges · 23 communities (15 shown, 8 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9291b48c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Cervisense feasibility plan
- download.py
- Implementation steps by ticket
- What the HyCervix development photos show
- Codex Hook Configuration
- Agent Skills Lock
- download.py
- dataset
- test_download.py
- GitHub Issues
- test_upload.py
- Cervisense
- Use invasive carcinoma as the v1 target
- domain.md
- upload.js
- development_report.py
- development_report.py
- ResizeGeometry
- train/model1.py

## God Nodes (most connected - your core abstractions)
1. `patient_file()` - 20 edges
2. `training_views()` - 19 edges
3. `load_config()` - 16 edges
4. `UploadBrowserTests` - 15 edges
5. `invasive_pixel_masks()` - 15 edges
6. `RGBTransform` - 14 edges
7. `DatasetConfig` - 14 edges
8. `inspect_patient()` - 14 edges
9. `verified_patients()` - 13 edges
10. `read_patient_references()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `main()` --uses--> `RGBTransform`  [INFERRED]
  notebooks/check_resize.py → src/data/preprocessing.py
- `PreprocessingTests` --uses--> `RGBTransform`  [INFERRED]
  tests/data/test_preprocessing.py → src/data/preprocessing.py
- `report()` --references--> `DatasetConfig`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py
- `write_report()` --references--> `DatasetConfig`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py
- `alignment_sheets()` --calls--> `patient_file()`  [EXTRACTED]
  notebooks/development_report.py → src/data/download.py

## Import Cycles
- None detected.

## Communities (23 total, 8 thin omitted)

### Community 0 - "Cervisense feasibility plan"
Cohesion: 0.07
Nodes (34): Aligned image and mask transforms, Annotation map and outlier mask, Cervisense feasibility plan, Clinical metadata, Graphify incremental update, Graphify query and navigation, Graphify workflow, Heatmap and patient score (+26 more)

### Community 1 - "download.py"
Cohesion: 0.10
Nodes (13): DatasetConfig, download_file(), export_patient_split(), extract_patient_files(), import_patient(), import_patients(), load_config(), main() (+5 more)

### Community 2 - "Implementation steps by ticket"
Cohesion: 0.13
Nodes (14): #10 — Evaluate camera transfer and validate box probabilities, #11 — Gate browser percentages on camera validation, #2 — Import HyCervix and verify the patient split, #3 — Build the browser upload and results workflow, #4 — Settle the label policy and patient reference rules, #5 — Run and export development-only EDA, #6 — Build and verify shared RGB preprocessing, #7 — Train Model 1 and demo it in the browser (+6 more)

### Community 3 - "What the HyCervix development photos show"
Cohesion: 0.20
Nodes (9): Development EDA exports, Do the markings line up with the photos?, How large are the invasive markings?, How much does lighting vary?, How much of each photo can be used?, Model 1 preprocessing, Reproduce the analysis, What the HyCervix development photos show (+1 more)

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

### Community 6 - "download.py"
Cohesion: 0.13
Nodes (9): read_patients(), write_csv(), main(), _normalize(), PatientReference, read_patient_references(), _resolve_reference(), summarize_patient_references() (+1 more)

### Community 7 - "dataset"
Cohesion: 0.08
Nodes (23): dataset, clinical_csv, development_folds, files_url, fold_manifest, patient_count, patient_manifest, raw_dir (+15 more)

### Community 9 - "GitHub Issues"
Cohesion: 0.29
Nodes (5): GitHub Issues, Pull requests, Wayfinding, Work with tickets, Triage labels

### Community 10 - "test_upload.py"
Cohesion: 0.08
Nodes (7): controlled_scores(), create_server(), decode_upload(), DemoHandler, region_boxes(), png(), UploadBrowserTests

### Community 12 - "Use invasive carcinoma as the v1 target"
Cohesion: 0.29
Nodes (5): Flag CIN3 and invasive carcinoma in v1, Benchmark and display decisions, Patient reference labels, Pixel eligibility, Use invasive carcinoma as the v1 target

### Community 15 - "upload.js"
Cohesion: 0.15
Nodes (17): predict(), colorPhotoType(), hasThreeJpegComponents(), PNG_COLOR_TYPES, PNG_SIGNATURE, clearResult(), decodePhoto(), error (+9 more)

### Community 17 - "development_report.py"
Cohesion: 0.09
Nodes (14): main(), training_views(), patient_file(), development_rows(), inspect_patient(), read_maps(), read_rgb(), region_sizes() (+6 more)

### Community 19 - "development_report.py"
Cohesion: 0.38
Nodes (8): alignment_sheets(), export_table(), label_coverage(), plot_lighting(), plot_regions(), report(), save(), write_report()

### Community 20 - "ResizeGeometry"
Cohesion: 0.15
Nodes (4): TrainingView, ResizeGeometry, RGBTransform, PreprocessingTests

### Community 21 - "train/model1.py"
Cohesion: 0.11
Nodes (8): PreparedTrainingView, Predictor, Model1, fit(), main(), masked_loss(), view_loss(), TrainingTests

## Knowledge Gaps
- **6 isolated node(s):** `Graphify incremental update`, `Graphify query and navigation`, `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 151 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `patient_file()` connect `development_report.py` to `download.py`, `test_upload.py`, `development_report.py`, `download.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **What connects `Graphify incremental update`, `Graphify query and navigation`, `Heatmap and patient score` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Cervisense feasibility plan` be split into smaller, more focused modules?**
  _Cohesion score 0.0746031746031746 - nodes in this community are weakly interconnected._
- **Why does `RGBTransform` connect `ResizeGeometry` to `development_report.py`, `test_upload.py`, `train/model1.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10384068278805121 - nodes in this community are weakly interconnected._
- **Should `Implementation steps by ticket` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12698412698412698 - nodes in this community are weakly interconnected._
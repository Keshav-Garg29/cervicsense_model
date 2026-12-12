# Graph Report - Code  (2026-12-12)

## Corpus Check
- 44 files · ~16,745 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 84 file(s) not represented in the graph (top: .mat 77, (none) 3, .csv 3)

## Summary
- 393 nodes · 811 edges · 23 communities (15 shown, 8 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ad95c5c7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Cervisense feasibility plan
- download.py
- Implementation steps by ticket
- What the HyCervix development photos show
- Codex Hook Configuration
- Agent Skills Lock
- Model 1 browser demo
- dataset
- test_download.py
- GitHub Issues
- test_upload.py
- Cervisense
- Use invasive carcinoma as the v1 target
- domain.md
- upload.js
- development_report.py
- import_patient
- ResizeGeometry
- main

## God Nodes (most connected - your core abstractions)
1. `patient_file()` - 20 edges
2. `training_views()` - 19 edges
3. `UploadBrowserTests` - 19 edges
4. `RGBTransform` - 18 edges
5. `load_config()` - 16 edges
6. `invasive_pixel_masks()` - 15 edges
7. `DatasetConfig` - 14 edges
8. `inspect_patient()` - 14 edges
9. `verified_patients()` - 13 edges
10. `TrainingView` - 12 edges

## Surprising Connections (you probably didn't know these)
- `UploadBrowserTests` --uses--> `TrainingView`  [INFERRED]
  tests/frontend/test_upload.py → src/data/augmentation.py
- `main()` --uses--> `RGBTransform`  [INFERRED]
  notebooks/check_resize.py → src/data/preprocessing.py
- `UploadBrowserTests` --uses--> `RGBTransform`  [INFERRED]
  tests/frontend/test_upload.py → src/data/preprocessing.py
- `PreprocessingTests` --uses--> `RGBTransform`  [INFERRED]
  tests/data/test_preprocessing.py → src/data/preprocessing.py
- `main()` --calls--> `training_views()`  [EXTRACTED]
  notebooks/check_resize.py → src/data/augmentation.py

## Import Cycles
- None detected.

## Communities (23 total, 8 thin omitted)

### Community 0 - "Cervisense feasibility plan"
Cohesion: 0.07
Nodes (34): Aligned image and mask transforms, Annotation map and outlier mask, Cervisense feasibility plan, Clinical metadata, Graphify incremental update, Graphify query and navigation, Graphify workflow, Heatmap and patient score (+26 more)

### Community 1 - "download.py"
Cohesion: 0.07
Nodes (19): main(), training_views(), export_patient_split(), load_config(), main(), prepare_dataset(), development_folds(), Patient (+11 more)

### Community 2 - "Implementation steps by ticket"
Cohesion: 0.13
Nodes (14): #10 — Evaluate camera transfer and validate box probabilities, #11 — Gate browser percentages on camera validation, #2 — Import HyCervix and verify the patient split, #3 — Build the browser upload and results workflow, #4 — Settle the label policy and patient reference rules, #5 — Run and export development-only EDA, #6 — Build and verify shared RGB preprocessing, #7 — Train Model 1 and demo it in the browser (+6 more)

### Community 3 - "What the HyCervix development photos show"
Cohesion: 0.20
Nodes (9): Development EDA exports, Do the markings line up with the photos?, How large are the invasive markings?, How much does lighting vary?, How much of each photo can be used?, Model 1 preprocessing, Reproduce the analysis, What the HyCervix development photos show (+1 more)

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

### Community 6 - "Model 1 browser demo"
Cohesion: 0.40
Nodes (4): Model 1 browser demo, Recorded development demo, Repeat the browser check, Reproduce training

### Community 7 - "dataset"
Cohesion: 0.08
Nodes (23): dataset, clinical_csv, development_folds, files_url, fold_manifest, patient_count, patient_manifest, raw_dir (+15 more)

### Community 9 - "GitHub Issues"
Cohesion: 0.29
Nodes (5): GitHub Issues, Pull requests, Wayfinding, Work with tickets, Triage labels

### Community 10 - "test_upload.py"
Cohesion: 0.10
Nodes (3): controlled_scores(), png(), UploadBrowserTests

### Community 12 - "Use invasive carcinoma as the v1 target"
Cohesion: 0.29
Nodes (5): Flag CIN3 and invasive carcinoma in v1, Benchmark and display decisions, Patient reference labels, Pixel eligibility, Use invasive carcinoma as the v1 target

### Community 15 - "upload.js"
Cohesion: 0.14
Nodes (18): predict(), colorPhotoType(), hasThreeJpegComponents(), PNG_COLOR_TYPES, PNG_SIGNATURE, clearResult(), decodePhoto(), error (+10 more)

### Community 17 - "development_report.py"
Cohesion: 0.09
Nodes (20): alignment_sheets(), export_table(), label_coverage(), plot_lighting(), plot_regions(), report(), save(), write_report() (+12 more)

### Community 19 - "import_patient"
Cohesion: 0.17
Nodes (6): download_file(), extract_patient_files(), import_patient(), import_patients(), patient_files(), stream_download()

### Community 20 - "ResizeGeometry"
Cohesion: 0.06
Nodes (10): TrainingView, PreparedTrainingView, ResizeGeometry, RGBTransform, create_server(), decode_upload(), DemoHandler, region_boxes() (+2 more)

### Community 21 - "main"
Cohesion: 0.18
Nodes (8): Model1, fit(), main(), masked_loss(), save_artifact(), select_epoch(), view_loss(), TrainingTests

## Knowledge Gaps
- **6 isolated node(s):** `Graphify incremental update`, `Graphify query and navigation`, `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 158 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `UploadBrowserTests` connect `test_upload.py` to `ResizeGeometry`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `UploadBrowserTests` (e.g. with `TrainingView` and `RGBTransform`) actually correct?**
  _`UploadBrowserTests` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Graphify incremental update`, `Graphify query and navigation`, `Heatmap and patient score` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Cervisense feasibility plan` be split into smaller, more focused modules?**
  _Cohesion score 0.0746031746031746 - nodes in this community are weakly interconnected._
- **Why does `RGBTransform` connect `ResizeGeometry` to `download.py`, `test_upload.py`, `main`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `RGBTransform` (e.g. with `main()` and `TrainingView`) actually correct?**
  _`RGBTransform` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07462686567164178 - nodes in this community are weakly interconnected._
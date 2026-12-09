# Graph Report - Code  (2026-12-09)

## Corpus Check
- 28 files · ~11,008 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 234 nodes · 359 edges · 19 communities (10 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1c542d24`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Cervisense feasibility plan
- download.py
- Implementation steps by ticket
- Graphify and Python Setup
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
- invasive_pixel_masks

## God Nodes (most connected - your core abstractions)
1. `read_patient_references()` - 12 edges
2. `import_patient()` - 11 edges
3. `prepare_dataset()` - 11 edges
4. `UploadBrowserTests` - 11 edges
5. `Implementation steps by ticket` - 11 edges
6. `HyCervixImportTests` - 10 edges
7. `invasive_pixel_masks()` - 9 edges
8. `read_patients()` - 9 edges
9. `dataset` - 9 edges
10. `load_config()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `load_config()`  [EXTRACTED]
  src/eval/patient_reference.py → src/data/download.py
- `read_patient_references()` --calls--> `patient_file()`  [EXTRACTED]
  src/eval/patient_reference.py → src/data/download.py
- `export_patient_split()` --calls--> `write_csv()`  [EXTRACTED]
  src/data/download.py → src/data/splits.py
- `prepare_dataset()` --calls--> `read_patients()`  [EXTRACTED]
  src/data/download.py → src/data/splits.py
- `Graphify workflow` --references--> `graphifyy dependency`  [INFERRED]
  AGENTS.md → requirements.txt

## Import Cycles
- None detected.

## Communities (19 total, 9 thin omitted)

### Community 0 - "Cervisense feasibility plan"
Cohesion: 0.09
Nodes (28): Aligned image and mask transforms, Annotation map and outlier mask, Cervisense feasibility plan, Clinical metadata, Heatmap and patient score, HyCervix dataset, Hyperspectral cube, Labelled-pixel Dice and cross-entropy (+20 more)

### Community 1 - "download.py"
Cohesion: 0.10
Nodes (14): DatasetConfig, download_file(), export_patient_split(), extract_patient_files(), import_patient(), import_patients(), load_config(), main() (+6 more)

### Community 2 - "Implementation steps by ticket"
Cohesion: 0.13
Nodes (14): #10 — Evaluate camera transfer and validate box probabilities, #11 — Gate browser percentages on camera validation, #2 — Import HyCervix and verify the patient split, #3 — Build the browser upload and results workflow, #4 — Settle the label policy and patient reference rules, #5 — Run and export development-only EDA, #6 — Build and verify shared RGB preprocessing, #7 — Train Model 1 and demo it in the browser (+6 more)

### Community 3 - "Graphify and Python Setup"
Cohesion: 0.33
Nodes (6): Graphify incremental update, Graphify query and navigation, Graphify workflow, Requirements-file installation, vk26 virtual environment, graphifyy dependency

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

### Community 6 - "patient_reference.py"
Cohesion: 0.12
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

## Knowledge Gaps
- **6 isolated node(s):** `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities`, `Graphify incremental update`, `Graphify query and navigation` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 104 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HyCervixImportTests` connect `test_download.py` to `download.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `import_patient()` (e.g. with `.file_url()` and `.archive()`) actually correct?**
  _`import_patient()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Heatmap and patient score`, `Patient-level diagnostic text`, `Planned shared config and utilities` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Cervisense feasibility plan` be split into smaller, more focused modules?**
  _Cohesion score 0.09425287356321839 - nodes in this community are weakly interconnected._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0975609756097561 - nodes in this community are weakly interconnected._
- **Should `Implementation steps by ticket` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Should `patient_reference.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11742424242424243 - nodes in this community are weakly interconnected._
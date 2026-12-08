# Graph Report - Code  (2026-12-08)

## Corpus Check
- 15 files · ~7,130 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 135 nodes · 187 edges · 15 communities (8 shown, 7 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `44f82cc9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Cervisense feasibility plan
- download.py
- Implementation steps by ticket
- Graphify and Python Setup
- Codex Hook Configuration
- Agent Skills Lock
- splits.py
- dataset
- HyCervixImportTests
- GitHub Issues
- Cervisense implementation path
- Cervisense
- 0001-flag-cin3-and-invasive-carcinoma-in-v1.md
- domain.md

## God Nodes (most connected - your core abstractions)
1. `import_patient()` - 11 edges
2. `main()` - 11 edges
3. `Implementation steps by ticket` - 11 edges
4. `HyCervixImportTests` - 9 edges
5. `dataset` - 8 edges
6. `export_patient_split()` - 7 edges
7. `read_patients()` - 7 edges
8. `HyCervix dataset` - 7 edges
9. `Cervisense feasibility plan` - 7 edges
10. `load_config()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `import_patient()` --uses--> `Patient`  [INFERRED]
  src/data/download.py → src/data/splits.py
- `export_patient_split()` --uses--> `Patient`  [INFERRED]
  src/data/download.py → src/data/splits.py
- `export_patient_split()` --calls--> `write_csv()`  [EXTRACTED]
  src/data/download.py → src/data/splits.py
- `main()` --calls--> `read_patients()`  [EXTRACTED]
  src/data/download.py → src/data/splits.py
- `Graphify workflow` --references--> `graphifyy dependency`  [INFERRED]
  AGENTS.md → requirements.txt

## Import Cycles
- None detected.

## Communities (15 total, 7 thin omitted)

### Community 0 - "Cervisense feasibility plan"
Cohesion: 0.12
Nodes (24): Aligned image and mask transforms, Annotation map and outlier mask, Cervisense feasibility plan, Clinical metadata, Heatmap and patient score, HyCervix dataset, Hyperspectral cube, Labelled-pixel Dice and cross-entropy (+16 more)

### Community 1 - "download.py"
Cohesion: 0.12
Nodes (10): DatasetConfig, download_file(), export_patient_split(), extract_patient_files(), import_patient(), load_config(), main(), patient_files() (+2 more)

### Community 2 - "Implementation steps by ticket"
Cohesion: 0.13
Nodes (14): #10 — Evaluate camera transfer and validate box probabilities, #11 — Gate browser percentages on camera validation, #2 — Import HyCervix and verify the patient split, #3 — Build the browser upload and results workflow, #4 — Settle the label policy and patient reference rules, #5 — Run and export development-only EDA, #6 — Build and verify shared RGB preprocessing, #7 — Train Model 1 and demo it in the browser (+6 more)

### Community 3 - "Graphify and Python Setup"
Cohesion: 0.33
Nodes (6): Graphify incremental update, Graphify query and navigation, Graphify workflow, Requirements-file installation, vk26 virtual environment, graphifyy dependency

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

### Community 7 - "dataset"
Cohesion: 0.22
Nodes (8): dataset, clinical_csv, development_folds, files_url, manifest_dir, patient_count, raw_dir, tmp_dir

### Community 9 - "GitHub Issues"
Cohesion: 0.29
Nodes (5): GitHub Issues, Pull requests, Wayfinding, Work with tickets, Triage labels

### Community 10 - "Cervisense implementation path"
Cohesion: 0.40
Nodes (4): Cervisense implementation path, Proposed implementation tickets, Skill sequence, When a model ticket is done

## Knowledge Gaps
- **6 isolated node(s):** `Planned shared config and utilities`, `Patient-level diagnostic text`, `Heatmap and patient score`, `Graphify incremental update`, `Graphify query and navigation` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 62 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Cervisense feasibility plan` connect `Cervisense feasibility plan` to `Cervisense implementation path`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `import_patient()` (e.g. with `.file_url()` and `Patient`) actually correct?**
  _`import_patient()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Planned shared config and utilities`, `Patient-level diagnostic text`, `Heatmap and patient score` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Cervisense feasibility plan` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._
- **Why does `Planned project layout` connect `Cervisense feasibility plan` to `Graphify and Python Setup`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Should `download.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11742424242424243 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `download.py` to `HyCervixImportTests`, `splits.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
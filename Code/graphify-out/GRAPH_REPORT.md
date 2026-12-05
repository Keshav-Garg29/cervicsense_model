# Graph Report - Code  (2026-12-05)

## Corpus Check
- Corpus is ~1,410 words - fits in a single context window. You may not need a graph.

## Summary
- 38 nodes · 47 edges · 6 communities (5 shown, 1 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.88)
- Token usage was unavailable for the semantic extraction.

## Community Hubs (Navigation)
- Data Preparation and Evaluation
- Labels and Training Rules
- Prototype and RGB Model
- Graphify and Python Setup
- Codex Hook Configuration
- Agent Skills Lock

## God Nodes (most connected - your core abstractions)
1. `HyCervix dataset` - 7 edges
2. `Cervisense feasibility plan` - 6 edges
3. `Planned project layout` - 6 edges
4. `Planned Model 2 RGB U-Net` - 5 edges
5. `Hyperspectral cube` - 4 edges
6. `Synthetic RGB image` - 4 edges
7. `Annotation map and outlier mask` - 4 edges
8. `Planned Model 1 spectral baseline` - 4 edges
9. `Planned model and training modules` - 3 edges
10. `Requirements-file installation` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Requirements-file installation` --references--> `graphifyy dependency`  [INFERRED]
  AGENTS.md → requirements.txt
- `Graphify workflow` --references--> `graphifyy dependency`  [INFERRED]
  AGENTS.md → requirements.txt

## Import Cycles
- None detected.

## Communities (6 total, 1 thin omitted)

### Community 0 - "Data Preparation and Evaluation"
Cohesion: 0.24
Nodes (9): Hyperspectral cube, Patient-level evaluation, Pixel sampling cap and cube cleanup, Planned data preparation, Planned evaluation modules, Planned Model 1 spectral baseline, Planned model and training modules, Planned project layout (+1 more)

### Community 1 - "Labels and Training Rules"
Cohesion: 0.25
Nodes (9): Aligned image and mask transforms, Annotation map and outlier mask, Clinical metadata, HyCervix dataset, Labelled-pixel Dice and cross-entropy, Normal versus HSIL + IC, Patient-level diagnostic text, Patient-level splitting (+1 more)

### Community 2 - "Prototype and RGB Model"
Cohesion: 0.40
Nodes (6): Cervisense feasibility plan, Heatmap and patient score, Planned Model 2 RGB U-Net, Planned three-sensor device, Prototype image transfer, Synthetic RGB image

### Community 3 - "Graphify and Python Setup"
Cohesion: 0.33
Nodes (6): Graphify incremental update, Graphify query and navigation, Graphify workflow, Requirements-file installation, vk26 virtual environment, graphifyy dependency

### Community 4 - "Codex Hook Configuration"
Cohesion: 0.50
Nodes (3): hooks (1 entries), PreToolUse, graphify hook-check

## Knowledge Gaps
- **6 isolated node(s):** `Patient-level diagnostic text`, `Heatmap and patient score`, `Planned shared config and utilities`, `vk26 virtual environment`, `Graphify query and navigation` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 10 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Planned project layout` connect `Data Preparation and Evaluation` to `Prototype and RGB Model`, `Graphify and Python Setup`?**
  _High betweenness centrality (0.298) - this node is a cross-community bridge._
- **What connects `Patient-level diagnostic text`, `Heatmap and patient score`, `Planned shared config and utilities` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `Cervisense feasibility plan` connect `Prototype and RGB Model` to `Data Preparation and Evaluation`, `Labels and Training Rules`?**
  _High betweenness centrality (0.253) - this node is a cross-community bridge._
- **Why does `HyCervix dataset` connect `Labels and Training Rules` to `Data Preparation and Evaluation`, `Prototype and RGB Model`?**
  _High betweenness centrality (0.218) - this node is a cross-community bridge._
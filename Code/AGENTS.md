# CLAUDE.md: Cervisense

Cervisense is a decision-support system that flags high-grade cervical lesions (HSIL+IC, i.e. CIN2 or worse) from cervix imaging. This repo is the feasibility phase, built on the public HyCervix dataset (Zenodo 18208664, CC-BY 4.0). It is not a validated diagnostic tool and cannot replace a biopsy.

The long-term device has three sensors (camera, bio-impedance, IR optical). HyCervix covers only the camera and optical branches. There is no impedance data here.

## Task
- Binary: Normal (labels 103, 104) vs HSIL+IC (201, 202, 300).
- Exclude pixels in `mask_outliers` and label ID 105. Leave out LSIL (200) and HPV-infected normal (100 to 102) in v1.
- Label IDs: 0 unlabelled, 100-102 normal HPV-infected, 103-105 normal gold standard, 200 CIN1, 201 CIN2, 202 CIN3, 300 invasive carcinoma.

## Data (one zip per patient, 77 patients)
- `cube.dat` + `cube.hdr`: 158-band hyperspectral cube (about 470 to 900 nm, trust the header). Read with `spectral`, memory-mapped. About 405 MB each.
- `Patient_X_RGB.png`: synthetic RGB made from the cube.
- `Patient_X_GT.mat`: `annotation_map` and `mask_outliers`. These are labels, never model inputs.
- `Patient_X_Diagnostic.txt`: patient-level diagnosis.
- `anonymizedClinicalData.csv`: use for the `Group` split and confounder checks only.

## Models
1. **Model 1 (baseline):** one pixel's normalized spectrum (SNV) in, score 0 to 1 out. Compare logistic regression, gradient boosting and a 1D-CNN. Patient score = mean pixel score.
2. **Model 2 (main):** U-Net with pretrained encoder. Input is the complete RGB image of the cervix, resized to a fixed size, because the prototype captures one whole RGB image. Output is a full-size heatmap plus a patient score. Loss is Dice plus cross-entropy on labelled pixels only.

## Structure
```
cervisense/
  requirements.txt      every package the project needs, listed before installing
  configs/config.yaml   paths, label groups, seeds, image size
  data/
    raw/                clinical CSV, small files (RGB, GT, Diagnostic)
    pixels/             per-patient .npz of labelled spectra
    tmp/                temporary zips and cubes, deleted after use
  src/
    data/               download.py, build_pixels.py, splits.py, dataset.py
    models/             spectral.py, unet.py
    train/              train_model1.py, train_model2.py
    eval/               metrics.py, heatmap.py
    utils.py            label groups, seeds, shared helpers
  notebooks/            exploration only
  results/              metrics, figures, checkpoints (git-ignored)
```

## Environment
- Work only inside the virtual environment `vk26`. Activate it before installing or running anything.
- List every package in `requirements.txt` first, then install from that file only after it is written. Never install a package directly with a one-off `pip install`.
- When a new package is needed, add it to `requirements.txt` first, then reinstall from the file.

## Code style
- Write straightforward code, no clever tricks.
- Comment what each code block is responsible for.
- Small functions, one job each, no duplicated logic.
- Keep label IDs, paths and seeds in config or `utils.py`, never hardcoded in scripts.

## Rules
- Split by patient, never by pixel. Use GroupKFold, and the official `Group` column for the final test.
- Fit any normalization or PCA on training patients only.
- Augment training data only. Apply the same transform to image and mask.
- Resize masks with nearest-neighbour. Check RGB and `annotation_map` sizes match.
- Cap pixels per label per patient (default 3000) to limit imbalance.
- Never use HPV, cytology, colposcopy or biopsy columns as image-model inputs.
- Report patient-level AUROC and sensitivity at fixed specificity, with confidence intervals. Pixel-level scores alone are optimistic.
- Delete each cube after extracting pixels. Never keep all 27 GB on disk.
- Scores are uncalibrated. Never describe them as a cancer probability.

## Known risks
- HyCervix RGB is synthetic, so test transfer to real prototype images.
- Only about 27 positive patients and 6 invasive carcinoma cases: treat results as a benchmark, not clinical evidence.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

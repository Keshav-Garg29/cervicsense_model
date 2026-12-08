# AGENTS.md — Cervisense

Cervisense is a feasibility project for flagging regions that may contain invasive cervical cancer. Model 1 is the sole model in v1. Use the public HyCervix dataset ([Zenodo 18208664](https://zenodo.org/records/18208664), [DOI](https://doi.org/10.5281/zenodo.18208664), CC-BY 4.0) for initial development. Treat the results as research evidence, separate from clinical diagnosis and biopsy.

## Model 1 and browser workflow

- **Input** — The user uploads one whole-cervix RGB photo from a camera. The app validates the upload and applies the same whole-image resize and normalization used during training. The photo alone supplies the model input.
- **Model** — A U-Net with a pretrained encoder produces a pixel score map for invasive cancer. Use Dice plus cross-entropy over eligible labelled pixels. Map the score map back to the original photo before drawing boxes.
- **Output** — Show the original photo with boxes around regions that meet the flagging threshold. If no region meets it, display “No region flagged.” The percentage requested for each box is the estimated probability that the boxed region contains invasive cancer. Display that percentage only after region-level calibration and independent validation on images from the intended camera. Until then, label the probability as unavailable.

## Data and labels

- HyCervix provides one archive per patient. Use `Patient_X_RGB.png` for RGB input and `Patient_X_GT.mat` for `annotation_map` and `mask_outliers`. HyCervix RGB is synthetic. Use prototype camera images to evaluate transfer.
- **Download only what the model needs, to keep disk use low.** The full dataset is 27.2 GB, almost all of it hyperspectral cubes that Model 1 does not use.
  - Fetch only `Patient_X_RGB.png`, `Patient_X_GT.mat` and `Patient_X_Diagnostic.txt` for each patient, plus `anonymizedClinicalData.csv` (`https://zenodo.org/records/18208664/files/anonymizedClinicalData.csv?download=1`). This is roughly 55 MB for all 77 patients, an estimate from Patient 1's file sizes. Save them under `data/raw/`.
  - Never download `cube.dat` or `cube.hdr` (about 405 MB per patient).
  - `src/data/download.py` reads just those three files out of each remote patient zip with `remotezip`, without fetching the whole archive. URL pattern: `https://zenodo.org/records/18208664/files/Patient_{i}.zip?download=1`, for patients 1 to 77.
  - Test this on one patient first, because it has not been verified against Zenodo. If it fails, fall back to downloading one patient zip at a time into `data/tmp/`, extracting only those three files, and deleting the zip before the next patient.
  - Skip patients already present in `data/raw/`, so reruns never repeat a download.
  - Add `remotezip` to `requirements.txt` before installing it.
- Use invasive carcinoma (`300`) as the sole positive class. Normal labels `103` and `104` are eligible negative labels. Exclude unlabelled pixels, `mask_outliers`, label `105`, HPV-infected Normal (`100`–`102`), and CIN1 (`200`). Set the handling of CIN2 and CIN3 (`201`, `202`) in training and evaluation before training. Keep them outside the positive class and report their treatment explicitly.
- Use `Patient_X_Diagnostic.txt` as the candidate source of patient-level reference labels. Verify the diagnosis mapping, eligibility, and disagreement rules before benchmarking. Use `anonymizedClinicalData.csv` for the official `Group` split and confounder checks. Keep annotation maps, outlier masks, and clinical metadata outside the model input.

## Development and evaluation

- Create and verify the development and final-test split by patient before exploratory analysis. Use the official `Group` column for the holdout and `GroupKFold` on development patients. Limit holdout access to split verification until the final evaluation.
- On development patients, check file integrity, RGB and mask dimensions and alignment, patient and pixel counts by label, outlier and labelled-pixel coverage, lesion sizes and locations, and lighting and colour variation. Use the findings to choose the resize policy, encoder normalization, and augmentation. Save notebooks in `notebooks/` and generated plots and summaries in `results/eda/`.
- Fit learned preprocessing on the training patients within each fold. Use paired image and mask augmentation only during training. Check that RGB and annotation dimensions match before resizing masks with nearest-neighbour interpolation. Share preprocessing between training and inference in `src/data/`.
- Before final testing, fix the model, box threshold, region-matching rule, and patient-score aggregation for evaluation. Report localization performance, patient-level AUROC, sensitivity at a fixed specificity, cohort counts, and uncertainty. HyCervix has about six invasive cancer patients across the full dataset. Report metrics only where the available cohort supports them, and identify any results the data cannot estimate.
- Calibrate region probabilities using labelled regions and assess them on independent patients from the intended camera. Define the reference outcome for a box and report calibration uncertainty before enabling percentage display.

## Structure
```
cervisense/
  requirements.txt      every package the project needs, listed before installing
  configs/config.yaml   paths, label groups, seeds, image size, thresholds
  data/
    raw/                RGB, ground truth, diagnoses and clinical CSV
    tmp/                temporary dataset archives, deleted after extraction
  src/
    data/               download, patient splits, RGB loaders and preprocessing
    models/             RGB U-Net
    train/              Model 1 training
    eval/               localization, metrics and calibration
    utils.py            label groups, seeds, shared helpers
  frontend/              image upload and region results
  notebooks/             exploratory analysis and plots
  tests/                 checks for data, models, and browser workflows
  results/               generated EDA reports, metrics, figures, checkpoints (git-ignored)
```

Keep dataset preparation, model definitions, training, evaluation, and the frontend in their respective folders. Mirror those boundaries in the tests as they grow. Create folders when they have a real use, and keep generated files in the designated data and results directories.

## Environment
- Work only inside the virtual environment `vk26`. Activate it before installing or running anything.
- List every package in `requirements.txt` first, then install from that file only after it is written. Never install a package directly with a one-off `pip install`.
- When a new package is needed, add it to `requirements.txt` first, then reinstall from the file.

## Code style
- Write straightforward code, no clever tricks.
- Comment what each code block is responsible for.
- Small functions, one job each, no duplicated logic.
- Keep label IDs, paths and seeds in config or `utils.py`, never hardcoded in scripts.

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

## Agent skills

### Issue tracker

Use GitHub Issues for Cervisense specs and tickets. Read `docs/agents/issue-tracker.md` before working with the tracker.

### Triage labels

Use the five default Matt Pocock triage labels. Read `docs/agents/triage-labels.md` before publishing or triaging issues.

### Domain docs

Cervisense uses a single-context layout. Read `docs/agents/domain.md` before exploring domain concepts.

## Ticket implementation workflow

- Before editing code for a ticket, explain the goal, the proposed changes and files, the data flow and interfaces, the frontend behavior, the verification plan, and any consequential risks or open decisions.
- If the plan changes materially, explain the change before proceeding with that part.
- For each model ticket, demo the trained artifact through the frontend and report the end-to-end test result.
- Leave all Git pushes and merges to the user.
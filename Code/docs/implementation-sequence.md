# Cervisense v1 implementation sequence

Parent spec [#1](https://github.com/Keshav-Garg29/cervicsense_model/issues/1) covers Model 1 for invasive carcinoma localization. All ten tickets are GitHub sub-issues with the `ready-for-agent` label. The **Blocked by** column lists the prerequisites verified on GitHub.

## Start here

1. Start [#2](https://github.com/Keshav-Garg29/cervicsense_model/issues/2) and [#3](https://github.com/Keshav-Garg29/cervicsense_model/issues/3) in parallel. Import HyCervix and verify the patient split while building the browser workflow with controlled predictions.
2. After [#2](https://github.com/Keshav-Garg29/cervicsense_model/issues/2), run [#4](https://github.com/Keshav-Garg29/cervicsense_model/issues/4) and [#5](https://github.com/Keshav-Garg29/cervicsense_model/issues/5) in parallel. Set the label policy and run development-only EDA.
3. After both finish, complete [#6](https://github.com/Keshav-Garg29/cervicsense_model/issues/6). Use the EDA and label rules to build shared preprocessing.
4. After the browser and preprocessing are ready, complete [#7](https://github.com/Keshav-Garg29/cervicsense_model/issues/7). Train Model 1 and demo the trained artifact in the browser.
5. Complete [#8](https://github.com/Keshav-Garg29/cervicsense_model/issues/8) to lock the benchmark rules before final evaluation.
6. After the benchmark is locked, run [#9](https://github.com/Keshav-Garg29/cervicsense_model/issues/9) and [#10](https://github.com/Keshav-Garg29/cervicsense_model/issues/10) in parallel when intended-camera data is available. The HyCervix holdout report can proceed independently.
7. After camera validation, complete [#11](https://github.com/Keshav-Garg29/cervicsense_model/issues/11). Enable percentages only if the evidence supports them. Otherwise, retain “Probability unavailable.”

## What each ticket delivers

| GitHub issue | Blocked by | Deliverable |
| --- | --- | --- |
| [#2](https://github.com/Keshav-Garg29/cervicsense_model/issues/2) Import HyCervix and verify the patient split | None | Fetch the official clinical CSV and selectively extract three files per patient from the remote HyCervix archives. Export the verified manifest and development folds before analysis. |
| [#3](https://github.com/Keshav-Garg29/cervicsense_model/issues/3) Build the browser upload and results workflow | None | Let a prototype operator upload one whole-cervix RGB photo and see the original photo with any flagged regions. Verify the workflow with controlled predictions. |
| [#4](https://github.com/Keshav-Garg29/cervicsense_model/issues/4) Settle the label policy and patient reference rules | [#2](https://github.com/Keshav-Garg29/cervicsense_model/issues/2) | Give researchers one documented definition of a target lesion, pixel eligibility, and patient benchmark eligibility for invasive carcinoma localization. |
| [#5](https://github.com/Keshav-Garg29/cervicsense_model/issues/5) Run and export development-only EDA | [#2](https://github.com/Keshav-Garg29/cervicsense_model/issues/2) | Give the team reproducible development data evidence from which to choose image geometry, normalization, and augmentation. |
| [#6](https://github.com/Keshav-Garg29/cervicsense_model/issues/6) Build and verify shared RGB preprocessing | [#4](https://github.com/Keshav-Garg29/cervicsense_model/issues/4), [#5](https://github.com/Keshav-Garg29/cervicsense_model/issues/5) | Use one whole-image RGB preprocessing contract from training through browser inference, with a mapping that takes scores back to the original image. |
| [#7](https://github.com/Keshav-Garg29/cervicsense_model/issues/7) Train Model 1 and demo it in the browser | [#3](https://github.com/Keshav-Garg29/cervicsense_model/issues/3), [#6](https://github.com/Keshav-Garg29/cervicsense_model/issues/6) | Produce a trained RGB U-Net artifact that a prototype operator can run through the ordinary upload-to-result browser workflow. |
| [#8](https://github.com/Keshav-Garg29/cervicsense_model/issues/8) Lock the benchmark protocol on development patients | [#7](https://github.com/Keshav-Garg29/cervicsense_model/issues/7) | Freeze an executable evaluation protocol on development data before opening the final-test cohort for evaluation. |
| [#9](https://github.com/Keshav-Garg29/cervicsense_model/issues/9) Run and report the final HyCervix evaluation | [#8](https://github.com/Keshav-Garg29/cervicsense_model/issues/8) | Apply the frozen protocol to the official holdout and report what the synthetic RGB cohort supports. |
| [#10](https://github.com/Keshav-Garg29/cervicsense_model/issues/10) Evaluate camera transfer and validate box probabilities | [#8](https://github.com/Keshav-Garg29/cervicsense_model/issues/8) | Measure how the locked Model 1 transfers to intended-camera photos and determine whether independent evidence supports an individual box probability. |
| [#11](https://github.com/Keshav-Garg29/cervicsense_model/issues/11) Gate browser percentages on camera validation | [#10](https://github.com/Keshav-Garg29/cervicsense_model/issues/10) | Show a calibrated box probability only when reviewed independent camera evidence supports it, and show “Probability unavailable” otherwise. |

The data workflow exports the patient manifest before EDA, keeps exploratory notebooks in `notebooks/`, and saves generated EDA plots and summaries in `results/eda/`. Model 1 uses the RGB photo as its sole input. The HyCervix holdout report measures performance on synthetic RGB images, and the camera validation ticket supplies the evidence for showing individual box probabilities.

## Implementation steps by ticket

Work in the `vk26` environment. Add any new dependency to `requirements.txt` before installing from that file. Use the checkpoints below to decide when each ticket is ready for review.

### #2 — Import HyCervix and verify the patient split

**Purpose.** Produce a repeatable dataset import and a verified split manifest for all downstream work.

1. Record the official HyCervix release and attribution. Download the clinical CSV and use patient IDs and the official `Group` field to identify the development and final-test cohorts.
2. Verify selective extraction on Patient 1. Use `remotezip` to read the RGB image, ground-truth MAT file, and diagnosis from each remote ZIP into `data/raw/`. Skip completed patients. If range reads fail, stage one complete archive at a time in `data/tmp/`, extract only those three members, and delete the temporary archive before continuing. Report incomplete imports by patient ID.
3. Export a patient manifest with one row per patient and the official group assignment. Check for duplicate IDs, missing group assignments, and overlap between development and final-test patients. Limit use of final-test data to split verification at this stage.
4. Define `GroupKFold` membership for development patients and verify every fold keeps each patient on one side of the training and validation split.

**Done when** a repeated import reproduces the same manifest and the split and fold checks pass.

From the workspace root with `vk26` active, run `python -m src.data.download --probe` to verify the first patient, then run `python -m src.data.download` to import the full roster. The command writes `results/data/patient_manifest.csv` and `results/data/development_folds.csv`. The default is five development folds. Each row in the fold export names the patient's validation fold. The other development patients in that fold are its training set.

Dataset attribution: Carlos Vega, Norberto Medina, Raquel Leon, Himar Fabelo, Alicia Martín, and Gustavo M. Callico. HyCervix, version 1, Zenodo, 2026. [DOI 10.5281/zenodo.18208664](https://doi.org/10.5281/zenodo.18208664) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

### #3 — Build the browser upload and results workflow

**Purpose.** Exercise the complete upload-to-result flow before a trained artifact is available.

1. Build the single-photo upload and validation flow for a whole-cervix RGB image. Give the operator actionable feedback when the upload is missing, invalid, or inference fails.
2. Connect the workflow to controlled inference responses with flagged boxes, empty results, and a failure case.
3. Render each box on the original image using source-image coordinates. Verify that overlay positions remain correct when the displayed photo scales.
4. Show “No region flagged” for a successful empty result and “Probability unavailable” on flagged boxes. Exercise these states through the browser entry point.

**Done when** the browser tests cover valid and invalid uploads, coordinate placement, empty results, and failed inference.

### #4 — Settle the label policy and patient reference rules

**Purpose.** Define which pixels supervise Model 1 and which patient diagnoses qualify for the benchmark.

1. Record invasive carcinoma (`300`) as the sole positive class and normal labels `103` and `104` as eligible negatives. Exclude unlabelled and outlier pixels and labels `100`–`102`, `105`, and `200`.
2. Document the treatment of CIN2 (`201`) and CIN3 (`202`) for training and evaluation before training. Preserve their original grades and keep them outside the positive class.
3. Review development diagnosis text and the relevant clinical CSV fields. Write down the mapping to patient-level reference labels, eligibility criteria, and the rule for discordant or unresolved diagnoses. Record exclusion counts and reasons in benchmark outputs.
4. Align the glossary and ADR with the invasive-only target. Check representative label and diagnosis fixtures against the documented rules.

**Done when** the same documented policy can be applied consistently to training supervision and patient evaluation.

### #5 — Run and export development-only EDA

**Purpose.** Collect evidence for preprocessing and identify data quality issues before training.

1. Load only patients in the verified development manifest. Inventory RGB, ground-truth, and diagnosis files and report missing or unreadable files.
2. Verify the RGB, annotation map, and outlier mask dimensions and alignment. Summarize patient and pixel counts by source label and quantify outlier and labelled-pixel coverage.
3. Plot lesion sizes and locations along with lighting and colour variation. Record observations that inform resizing, encoder normalization, and augmentation.
4. Save the reproducible notebooks in `notebooks/` and export plots and summaries to `results/eda/`.

**Done when** the notebooks reproduce the exports and the findings provide a basis for the preprocessing choices.

### #6 — Build and verify shared RGB preprocessing

**Purpose.** Use consistent whole-image geometry and normalization in training and inference while preserving aligned supervision.

1. Choose the resize policy, encoder normalization, and paired training augmentation using the EDA findings. Record those choices in configuration.
2. Implement the deterministic RGB resize and normalization once in the shared data code. Keep masks and metadata separate from model input.
3. Check RGB and mask dimensions before applying a transform. Resize masks using nearest-neighbour interpolation and apply paired image and mask augmentation only during training. Fit any learned preprocessing on the training patients within each fold.
4. Carry the original image dimensions and the resize geometry through inference. Verify the inverse mapping restores the score map to the original photo before box extraction. Test train and inference preprocessing parity and alignment with representative image dimensions.

**Done when** training and browser inference share the deterministic transform and alignment and coordinate checks pass.

### #7 — Train Model 1 and demo it in the browser

**Purpose.** Produce a trained RGB U-Net artifact and run it through the normal upload workflow.

1. Configure the pretrained encoder and U-Net. Train with Dice plus cross-entropy over eligible pixels in the development folds.
2. Record fold membership, seed, model and preprocessing settings, and checkpoint selection. Save the selected artifact and development results in the designated results area.
3. Load the trained artifact in the browser inference workflow. Map its pixel scores to the original photo dimensions before generating the displayed boxes.
4. Upload a development or demo photo through the normal browser flow. Check original-image box placement and result text, and record the trained artifact and end-to-end test result.

**Done when** another contributor can load the artifact and repeat the browser demo using the recorded configuration.

### #8 — Lock the benchmark protocol on development patients

**Purpose.** Freeze the scoring, matching, and reporting procedure for final evaluation.

1. Record the selected model artifact and browser flagging cutoff using development results. Choose the overlap threshold and use one-to-one matching against tight boxes around reference lesions.
2. Define the patient score as the strongest candidate region score before browser cutoff. Choose the patient operating cutoff on development data to target at least 90% specificity.
3. Record cohort eligibility, metrics, the uncertainty method, and when a result is unsupported. Keep the browser cutoff and the patient operating cutoff explicit.
4. Run the evaluation entry point on development patients to confirm it reproducibly applies the frozen rules. Save the benchmark configuration before final-test access.

**Done when** the final evaluator can apply the recorded protocol directly to the holdout.

### #9 — Run and report the final HyCervix evaluation

**Purpose.** Measure the locked model on the official synthetic RGB holdout and report what the cohort supports.

1. Use the verified final-test manifest with the frozen model and benchmark configuration.
2. Apply the fixed box-matching and patient-score rules. Report localization counts and metrics, patient-level AUROC, and sensitivity and achieved specificity at the frozen operating cutoff where estimable.
3. Report the eligible cohort sizes, exclusions, confounder checks, and uncertainty. Identify results that cannot be estimated from the available cohort and state why.
4. Export the report with the evaluated artifact and protocol identifiers. If presenting box precision, report it as an aggregate HyCervix metric with the matched and evaluable box counts.

**Done when** the report can be traced to the official holdout manifest and the frozen benchmark configuration.

### #10 — Evaluate camera transfer and validate box probabilities

**Purpose.** Determine how Model 1 transfers to photos from the intended camera and what evidence supports an individual box probability.

1. Prespecify the reference outcome for a positive box, such as sufficient overlap with a verified invasive lesion, and define the intended-camera cohorts.
2. Apply the locked model to labelled camera photos and summarize transfer performance with cohort counts.
3. Fit a calibration mapping using labelled regions and assess it on independent patients from the intended camera. Report calibration uncertainty under the prespecified reference outcome.
4. Record whether the available evidence supports displaying percentages and identify the model artifact and intended camera covered by the assessment.

**Done when** the camera report records the evidence and display decision or explains why the probability remains unavailable.

### #11 — Gate browser percentages on camera validation

**Purpose.** Make individual box percentages reflect the camera validation decision.

1. Read the validation decision and identify the supported model artifact, camera, and calibration mapping.
2. Show a calibrated percentage next to a flagged box only when the released workflow has applicable independent validation. Otherwise, show “Probability unavailable.”
3. Test both display states through the normal upload-to-result flow. Verify a successful empty prediction still shows “No region flagged.”
4. Record the display state supported by the camera evaluation in the end-to-end results.

**Done when** the browser behaves correctly with both validated calibration and missing or insufficient evidence.

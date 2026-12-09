# Use invasive carcinoma as the v1 target

[Ticket #4](https://github.com/Keshav-Garg29/cervicsense_model/issues/4) revises the target and patient comparison in [ADR 0001](0001-flag-cin3-and-invasive-carcinoma-in-v1.md) for the [v1 specification](https://github.com/Keshav-Garg29/cervicsense_model/issues/1).

## Pixel eligibility

Use `300` as the sole positive label and `103` and `104` as the eligible normal labels. Any nonzero `mask_outliers` value overrides the annotation. Exclude unlabelled pixels (`0`), HPV-infected normal labels (`100`–`102`), label `105`, CIN1 (`200`), CIN2 (`201`), CIN3 (`202`), and unknown labels from the eligible mask.

CIN2 and CIN3 contribute neither to training loss nor to the primary pixel evaluation denominator. They supply no invasive reference lesions for localization. A predicted box with zero eligible pixels is unevaluable and excluded from the primary box-precision denominator. Boxes containing eligible pixels follow the prespecified lesion-matching rule. Preserve the original grades for development summaries and any exploratory grade-specific reporting.

## Patient reference labels

Join the verified cohort manifest and clinical CSV by `AnonID`, confirm complete membership against the official `Group`, and verify each diagnosis path against the patient's expected raw file. Read diagnosis files only for the requested cohort. Compare `Patient_X_Diagnostic.txt` with `DefinitiveDiagnostic` after normalizing case and whitespace. The text values in the release are `Healthy`, `HPV Infection`, `CIN 1`, `CIN 2`, `CIN 3`, and `Invasive Carcinoma`. Keep the candidate diagnosis available even when the patient is excluded.

| Agreed diagnosis | Corroboration | Primary benchmark label |
| --- | --- | --- |
| Invasive Carcinoma | `BiopsyResult` is `Invasive Carcinoma` | Positive |
| Healthy | `HPVTest` is `HPV Negative`, `ColposcopyResult` is `Normal`, and `BiopsyResult` is `No` or `Normal` | Negative |
| HPV Infection, CIN 1, CIN 2, or CIN 3 | Outside the primary comparison | Excluded |

The release uses negative HPV testing and normal colposcopy for reference-normal tissue. The invasive comparison requires explicit pathology corroboration because the diagnostic text and definitive CSV diagnosis can agree even when the biopsy result differs. This narrows the eligible cohort. Colposcopy and cytology do not override an invasive pathology result. [HyCervix release](https://doi.org/10.5281/zenodo.18208664), [dataset paper, sections 3.3–3.5](https://doi.org/10.3390/data11030062)

Report one primary exclusion reason per patient. Apply the checks in order. An unavailable or unrecognized diagnosis file, unverified definitive diagnosis, or disagreement between the two diagnosis fields takes precedence. For an agreed invasive diagnosis, a documented different pathology result is a biopsy disagreement, while absent or unrecognized biopsy evidence is unverified. For an agreed healthy diagnosis, documented CIN, HPV infection, or invasive pathology takes precedence over other failures to verify normal status. Agreed CIN and HPV diagnoses are excluded from the primary comparison by design. An annotation or a model prediction cannot resolve any disagreement. Report patient IDs and reasons in the reference audit data for the benchmark, and publish aggregate positive, negative, and exclusion counts by reason for the evaluated cohort.

The development audit found agreement between the diagnosis file and definitive diagnosis for all 63 patients. It identified 2 eligible invasive patients, 15 eligible healthy patients, and 46 exclusions. Of the exclusions, 40 were outside the comparison, 2 had biopsy disagreements, 1 lacked verified biopsy evidence, and 3 lacked a verified healthy reference. The audit command is `python -m src.eval.patient_reference` from the `vk26` environment. Final-test diagnoses remain reserved for final evaluation.

## Benchmark and display decisions

Use the strongest candidate-region score before browser filtering as the patient score. Choose the development operating point to target at least 90% specificity and report achieved final-test specificity, sensitivity, cohort counts, and uncertainty where estimable. For localization, use tight rectangles around invasive reference lesions, match each lesion at most once, and fix the overlap threshold on development data.

When benchmark box precision is available, report it once beside the image with the HyCervix source and the matched and evaluable box counts. Each flagged box shows “Probability unavailable” until independent intended-camera validation supports calibrated box probabilities for a prespecified region reference outcome.

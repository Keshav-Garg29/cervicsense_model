# Flag CIN3 and invasive carcinoma in v1

Superseded by [ADR 0002](0002-use-invasive-carcinoma-as-the-v1-target.md), which records the revised target and carries forward the benchmark and display decisions.

Cervisense v1 uses one positive class for CIN3 and invasive cervical carcinoma. Both findings are in scope for localization, so one flag can represent either finding. CIN1 and CIN2 are outside the v1 detection target.

HyCervix labels `202` and `300` are positive. Annotated CIN1 (`200`), CIN2 (`201`), and eligible normal tissue (`103` and `104`) are negative for this target. Retain the original lesion grades for v2. Exclude unlabelled and outlier pixels from training.

The primary patient benchmark compares verified CIN3 or invasive carcinoma against verified eligible normal patients. Cross-check the diagnosis file against the applicable clinical CSV fields. Exclude patients with unresolved grades from the primary comparison and report the counts and reasons. Use the CSV for the published split and reference verification in v1. Age, smoking history, and other risk factors belong in future patient-context reporting.

Use the strongest candidate region's score as the patient score before applying the browser display cutoff. Report invasive carcinoma versus normal as a secondary comparison where the cohort supports it. Report CIN1 and CIN2 flag rates separately where estimable.

Choose the patient-score cutoff on development data to target at least 90% specificity. Apply that fixed cutoff to the held-out cohort and report achieved specificity, sensitivity, and patient counts. Note any estimates the cohort cannot support.

For localization, compare each predicted box with a tight rectangle around the annotated lesion. A reference lesion can match at most one predicted box. Fix the required overlap on development data before final testing.

The results screen shows measured HyCervix box precision once beside the photo, with the number of matched and evaluable boxes, once the benchmark is available. Individual boxes show “Probability unavailable” until an independent evaluation on images from the intended camera supports calibrated box probabilities. A future box probability estimates the chance that the box sufficiently overlaps a verified target lesion under a prespecified reference rule.

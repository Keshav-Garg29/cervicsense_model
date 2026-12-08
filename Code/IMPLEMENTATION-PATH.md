# Cervisense implementation path

Build Cervisense one working frontend feature at a time. The first milestone is a trained Model 1 logistic regression baseline that runs on a hyperspectral case selected in the browser and displays its patient score. The ticket includes the data preparation, patient split checks, training, inference, and frontend code needed for that workflow.

Follow [AGENTS.md](AGENTS.md) for the HyCervix label rules, patient-level splitting, model definitions, and evaluation requirements. This roadmap describes the order of work. The approved spec and GitHub Issues will hold the final acceptance criteria and blocking relationships.

## Skill sequence

| Step | Skill | Result |
| --- | --- | --- |
| 1 | [`$setup-matt-pocock-skills`](.agents/skills/setup-matt-pocock-skills/SKILL.md) | Resume the GitHub Issues setup. Sign in to the GitHub CLI, verify `Keshav-Garg29/cervicsense_model`, and confirm the triage labels and agent docs. |
| 2 | [`$grill-with-docs`](.agents/skills/grill-with-docs/SKILL.md) | Agree on the frontend workflow, patient eligibility and reference labels, RGB patient-score aggregation, and the benchmark protocol. Record settled terms in the root glossary and decisions in ADRs where appropriate. |
| 3 | [`$to-spec`](.agents/skills/to-spec/SKILL.md) | Agree on the interfaces to test and write the parent spec. Require a working browser workflow and evidence for every model ticket. |
| 4 | [`$to-tickets`](.agents/skills/to-tickets/SKILL.md) | Review the proposed vertical slices and blockers, then publish the approved tickets to GitHub. Keep the same planning conversation from step 2 through this step. |
| 5 | [`$implement`](.agents/skills/implement/SKILL.md), [`$tdd`](.agents/skills/tdd/SKILL.md), and [`$code-review`](.agents/skills/code-review/SKILL.md) | Start a fresh session for each unblocked ticket. Pass the ticket and parent spec to `$implement`, which uses test-driven development and reviews the result against both the repo standards and the spec. Verify the running frontend before moving on. |
| 6 | [`$pr`](.agents/skills/pr/SKILL.md) | When opening a pull request for a ticket, include browser evidence and the passing test result. Repeat steps 5 and 6 as each ticket becomes unblocked. |
| 7 | [`$retro`](.agents/skills/retro/SKILL.md) | After a milestone, capture improvements to the workflow, tests, or tooling while the implementation session is still available. |

If a frontend decision needs a runnable demo, use [`$handoff`](.agents/skills/handoff/SKILL.md) → [`$prototype`](.agents/skills/prototype/SKILL.md) → `$handoff` between steps 2 and 3. Bring the decision back to the planning session before writing the spec.

## Proposed implementation tickets

| Ticket | Blocked by | Frontend acceptance | Test evidence |
| --- | --- | --- | --- |
| 1. Model 1 logistic regression | — | Select a hyperspectral case, run the trained baseline, and show the patient score as the mean of the pixel scores. | Verify patient-grouped splits, pixel filtering, sampling and cleanup, and SNV. Run the browser flow with a small trained logistic regression artifact. |
| 2. Model 1 gradient boosting | 1 | Select gradient boosting for the same case and see its patient score. | Verify model selection uses the correct trained artifact and the same development folds and aggregation rule. |
| 3. Model 1 1D-CNN | 2 | Run the trained 1D-CNN for the same case and compare all three spectral model outputs. | Verify the CNN training-to-inference path and exercise all model choices through the browser. |
| 4. Model 2 RGB U-Net | 1 for the shared frontend and split workflow | Select a whole RGB image and display the trained U-Net's full-size heatmap aligned to the original image, along with its patient score. | Verify labelled-pixel loss, paired training-only augmentation, and nearest-neighbour mask resizing. Exercise browser inference with a trained artifact and an RGB image alone. |
| 5. Held-out feasibility benchmark | 3 and 4 | View patient-level AUROC, sensitivity at the prespecified specificity, confidence intervals, and cohort counts. | Verify that model choices and thresholds are fixed on development data before holdout scoring. Check metric and interval behavior with small fixtures. |
| 6. Prototype RGB transfer check | 5 and suitable prototype images | Run prototype images through the RGB workflow and show the source of each result. | Verify full-frame inference, output alignment, and source labels. Report transfer metrics when suitable reference labels are available. Otherwise report compatibility and qualitative findings. |

The intended review order is Model 1, Model 2, then benchmark and transfer. The RGB ticket can start once the shared frontend and split workflow exist. It has no dependency on the gradient boosting or 1D-CNN model artifacts.

## When a model ticket is done

- The frontend accepts the intended input through its normal case or image workflow.
- The application runs a trained artifact for the selected model and displays the real output as an uncalibrated model score, with a spatially aligned heatmap for Model 2.
- An end-to-end test exercises that workflow with a small trained artifact. Targeted checks cover the data and model behavior introduced by the ticket.
- The reviewer can open the working frontend and follow reproducible demo steps. The ticket or PR records the preview evidence and the checks that passed.

Use small deterministic fixtures for routine tests and run the full HyCervix benchmark separately. Run Python work in `vk26` and record dependencies in `requirements.txt` before installing them. Present benchmark results as feasibility evidence.

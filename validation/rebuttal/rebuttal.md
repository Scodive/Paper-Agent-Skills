# Point-by-Point Response to the Reviewer

We thank the reviewer for a careful and specific report. The review identifies a genuine inconsistency between the manuscript and the supplied results, together with two related scope problems. We respond to each request separately below. Line numbers refer to `paper.md` (original) and `revised.md` (revised). Quantitative statements are taken from the supplied `results.csv`; no new experiments were run for this response, and the supplied records were not independently reproduced.

## R1.1 — Clarify the evaluation split and the source of the 98% figure

**Reviewer request.** The manuscript reports 98% test accuracy, while the supplied record reports 93% on validation; the reviewer asks us to clarify the evaluation split.

**Response.** The reviewer is correct. The original manuscript states 98% on the DemoSet **test** split in the Abstract (line 4) and in Experiments (line 11). The supplied record contains no test-split evaluation: `results.csv` lines 2–3 report DemoSet **validation** accuracy of 90% for `baseline` and 93% for `ours`, both with seed 7. The 98% test figure was therefore unsupported by the supplied evidence, and the 93% figure is a validation result, not a test result.

The revised manuscript corrects this. Abstract line 4 now reports 93% on the DemoSet validation split, with the baseline at 90% on the same split, and explicitly states that test-split performance has not been evaluated. Experiments line 11 now reports 93% on the validation split, and line 10 retains the 90% baseline on that split. These changes are present in `changes.diff` and were verified against `revised.md`. We did not run a test-split experiment.

**Status.** Verified manuscript edit; supplied records only.

**Follow-up.** If a test-split result is later produced, add a separate record with `split=test` and update lines 4 and 11. Until then, no test-split number should be reported.

## R1.2 — Remove unsupported generalization claims

**Reviewer request.** Remove unsupported generalization claims.

**Response.** The reviewer is correct that the manuscript made claims broader than the evidence. Original line 4 said the method “significantly outperforms all baselines”; the supplied record contains a single baseline on a single validation split and no significance test. Original line 15 said “We evaluate on all datasets and prove generalization”; the supplied record covers only the DemoSet validation split with one seed (seed 7). Neither claim is supported.

Revised line 4 removes the “significantly outperforms all baselines” statement, and revised line 15 replaces the universal claim with an explicit scope statement: the supplied records cover the DemoSet validation split with a single seed and do not establish robustness, test-split performance, statistical significance or generalization to other datasets. These edits are verified in `changes.diff`. We did not add multi-dataset or significance evidence.

**Status.** Verified manuscript edit.

**Follow-up.** Confirm that no residual “all datasets”, “prove generalization” or equivalent universal claim remains. Any restored comparative or generalization claim would require additional records and, for a claim of significance, an appropriate significance test.

## R1.3 — Report the ablation status

**Reviewer request.** Report the robustness ablation status.

**Response.** The original manuscript stated at line 12 that “The robustness ablation confirms consistent gains.” The supplied record does not support that statement: `results.csv` line 4 lists `robustness` with status `not_run`, split `robustness`, no measured value, no unit and no seed; its notes state “Planned; no measurement exists.” No robustness experiment was performed for this response.

Revised line 12 now says the ablation is planned but has not been run and that no measured robustness outcome is available. Revised line 4 states that robustness has not been evaluated, and revised line 15 lists robustness among the outcomes the supplied records do not establish. These text changes are verified in `changes.diff`. The experiment itself remains not run.

**Status.** Experiment not run; manuscript statement verified.

**Follow-up.** Either run the ablation and add a measured record before making any robustness claim, or retain the current not-run wording. If the ablation is run, update revised lines 4, 12 and 15 with the measured scope and result.

## A1 — Additional correction (not a reviewer request)

The supplied diff also corrects an unsupported claim in Related Work that the reviewer did not raise. Original line 18 asserted that “Prior work resolves all calibration failures [@missing2026].” Revised line 18 narrows this to the calibration reference [@guo2017] already cited in the Method at line 7, and states that its support for the specific method claim requires inspection of the source text. This is an author-initiated correction, not a response to the reviewer. The edit is verified in `changes.diff`; no source inspection was performed for this response. Follow-up: inspect the cited source before retaining or strengthening the claim.

## Status summary

| ID | Reviewer request | Original lines | Revised lines | Status |
|---|---|---|---|---|
| R1.1 | Clarify the evaluation split | 4, 10–11 | 4, 10–11 | Verified manuscript edit; supplied validation records only |
| R1.2 | Remove unsupported generalization claims | 4, 15 | 4, 15 | Verified manuscript edit |
| R1.3 | Report the ablation status | 12 | 4, 12, 15 | Experiment not run; manuscript statement verified |
| A1 | Related-work correction (not requested) | 18 | 18 | Verified manuscript edit |

**Experiments performed for this response:** none.

**Supplied records used:** `baseline` and `ours` (DemoSet validation, seed 7, 90% and 93% respectively); `robustness` (status `not_run`, no measurement).

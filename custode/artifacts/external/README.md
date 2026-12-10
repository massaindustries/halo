# External benchmarks

Measured on Modal, A100 80GB, with the submission's own loader, prompt, scorer and
normaliser. Every run uses the model's seven-field contract unchanged; only the
benchmark's own gold is mapped onto it. Seeds: one, temperature 0.7, 384 new tokens.
Raw predictions and summaries are in `sroie/`, `cord/`, `regression/`.

## SROIE test (361 receipts, clean scans, no occlusion)

Scored on the four fields the benchmark defines (`vendor`, `date_iso`, `address`,
`total`); the three extra fields of the training schema are ignored here because the
benchmark has no gold for them.

| model | F1 | precision | recall | silent error over commits |
| --- | --- | --- | --- | --- |
| Archivist | 0.572700 | 0.536608 | 0.613998 | 0.463 |
| base Ministral-3-8B | 0.518000 | 0.475921 | 0.568207 | 0.524 |
| Ministral-3-14B | 0.493208 | 0.475327 | 0.512486 | 0.525 |

## CORD test (100 receipts)

CORD's ground truth holds `menu`, `sub_total` and `total`; it has no date field, so
only `total` is mappable and scored. An earlier run that also scored `date_iso`
against a null gold is discarded.

| model | F1 (total) | precision | recall | parse rate |
| --- | --- | --- | --- | --- |
| Archivist | 0.230088 | 0.132653 | 0.866667 | 0.99 |
| base Ministral-3-8B | 0.363636 | 0.258824 | 0.611111 | 0.89 |

## Regression (MMLU-200 + ARC-Challenge-200, zero-shot, greedy)

| model | accuracy |
| --- | --- |
| Archivist | 0.770 |
| base Ministral-3-8B | 0.780 |
| Ministral-3-14B | 0.790 |

## What these say

- On its own schema the adapter is better than its base by 5.5 F1 points, but its
  calibrated confidence does not transfer to clean scans: 46% of its commits are
  wrong and coverage at a 1% budget is 0.004.
- On a schema it never saw it is worse than its base (0.230 against 0.364): it commits
  98 totals on 100 receipts and gets 13 right. The adapter is schema-locked.
- General knowledge is intact: one point below the base on MMLU+ARC-200, inside the
  noise of 400 items.

The headline of the submission (0.669470) is coverage under a 1% silent-error budget
on the corruption distribution the model was trained on. It is not OCR accuracy, and
these numbers bound where that distribution ends.

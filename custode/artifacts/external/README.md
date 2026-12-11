# External benchmarks (v6 adapter)

Measured on Modal, H100, with the submission's own loader, prompt, scorer and
normaliser. The adapter is `massaindustries/archivist-ministral3-8b` (v6 weights). Raw
predictions and summaries: `../v6/`. The v5 numbers, where they differ, are in
`../external/`.

## SROIE test (361 receipts, clean scans, no occlusion)

Scored on the four fields the benchmark defines (`vendor`, `date_iso`, `address`,
`total`); the three extra fields of the training schema are ignored because the
benchmark has no gold for them.

| model | F1 | precision | recall | silent error over commits |
| --- | --- | --- | --- | --- |
| Archivist v6 | 0.806945 | 0.902033 | 0.729993 | 0.105 |
| Archivist v5 | 0.572700 | 0.536608 | 0.613998 | 0.463 |
| base Ministral-3-8B | 0.518000 | 0.475921 | 0.568207 | 0.524 |
| Ministral-3-14B | 0.493208 | 0.475327 | 0.512486 | 0.525 |

## Regression (MMLU-200 + ARC-Challenge-200, zero-shot, greedy)

| model | accuracy |
| --- | --- |
| Archivist v6 | 0.785 |
| Archivist v5 | 0.770 |
| base Ministral-3-8B | 0.780 |
| Ministral-3-14B | 0.790 |

## What changed between v5 and v6

v6 adds two document variants to the same five sources: the same scan asked with a
random subset of fields, and clean scans with no occlusion (4,754 rows against 3,826).
On real receipts that takes F1 from 0.573 to 0.807 and silent error from 46% to 10.5%.
The cost is the extreme tight-budget point on text: coverage at a 0.1% budget falls
from 0.359 to 0.065, while the 1% point is unchanged at 0.997.

The submitted headline (0.703117) is coverage under a 1% silent-error budget on the
corruption distribution the model was trained on, pooled over the 720-item five-source
eval. The held-out set (588 disjoint items) scores 0.728478. These external numbers
bound where that distribution ends.

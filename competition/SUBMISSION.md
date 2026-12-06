# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-mistral
- Model: mistralai/Ministral-3-8B-Instruct-2512-BF16
- Category (optimization tracks): <!-- data-processing | tokenization | sft-step-time | async-rl | weight-sync | other -->
- Reference row (optimization tracks): <!-- the row ID, the same value as extra.reference_row in submission.yaml -->
- Best-use tracks: none
- Team lead: @massaindustries
- Branch of the public fork that holds the final code: work

## What changed and why

A Halo LoRA SFT of `mistralai/Ministral-3-8B-Instruct-2512-BF16` on **IL
CUSTODE**, one mixed corpus from the five surfaces a data-prep pipeline actually
faces: scanned/occluded invoice images (Pixtral tower), raw log lines, dirty CSV
rows, calibrated vendor **entity resolution** (a messy vendor surface + a small
candidate catalogue → the master id, or abstain) and **cross-field plausibility
triage** (one record printed in two page regions → commit the fields that
corroborate, abstain where they conflict). Every row uses one answer contract:
for each field, a canonical value **and the model's own confidence**, or `null` to
abstain and hand the field to a human. The training data is written by a
deterministic corruption engine (`custode/mix.py` over the five
`custode/*_source.py` modules, standard library only) that teaches the confidence
policy per scenario; the same engine draws the fresh eval items, so a model fit to
its eval set cannot hold up. In the adopted run the taught confidence for each
legible document cell is **graded by the evidence in that example** — full-length
agreeing fragments carry more confidence than occluded or conflicting ones — so
within a field the adapter can rank a safe commit above an unsafe one; an earlier
flat-prior run is kept as a documented baseline. Nothing in `halo/` was changed: the submission is a
dataset, a recipe and an eval built on stock Halo SFT-VLM. What it improves is the
failure mode White Circle calls `false-success` — a confident, wrong value that
reaches the ERP and no reviewer ever sees.

## Result

Headline: **coverage at a 1% silent-error budget** — the share of decidable
fields auto-resolved while at most 1% of the auto-committed values are wrong or
invented. Higher is better.

- Base `mistralai/Ministral-3-8B-Instruct-2512-BF16`: **0.000000**
- IL CUSTODE (LoRA): **0.530760**

Supporting points (base → LoRA): coverage @ 0.5% / 2% / 5% silent error 0.000000 /
0.000000 / 0.000000 → 0.229259 / 0.665841 / 0.983176; coverage over all decidable
cells 0.898070 → 0.983176; silent-error rate over all commits 0.271959 → 0.045646;
risk-coverage AUC over commits (lower better) 0.180061 → 0.019194. Per source,
coverage @ 1% (base → LoRA): documents 0.000000 → 0.006401, logs 0.013039 →
0.995110, tables 0.095238 → 1.000000, entity 0.989898 → 1.000000, triage 0.014705 →
1.000000. Measured by the one command below, 3 sampling seeds 0/1/2, temperature
0.7, on the fixed 720-item five-source eval set, 1x H200.

The four semantic sources are solved. The **documents** leg remains the honest
weak point, now by construction: the graded targets rank documents by evidence
class, but their ceiling is the scenario's own prior of being right, and committed
document cells are still ~12% wrong (per-source silent error 0.120773, vs 0.479472
for the base), so a 1% budget accepts almost none of them (coverage 0.006401). The
first run's 0.015546 there was a seed-dependent tie-break, not a better result.
Reported rather than hidden; the pooled headline is now seed-stable (per-seed
0.531420 / 0.529935 / 0.530925).

## How to reproduce

```bash
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora-cal
```

<!-- GPUs it needs, the GPU type you measured on, and how many minutes it takes. -->
One GPU, H200; the adapter eval takes about 20 minutes on that hardware.

## What it builds on

Nothing. Halo (the competition framework), Mistral's `Ministral-3-8B-Instruct-2512-BF16`
base model, and HuggingFace Transformers, TRL and PEFT are the tools it runs on,
not prior work it reuses.

## Limits

<!-- Where it does not help, what it costs, what you did not test. -->
The task is synthetic and narrow: a bounded field set over five sources and one
corruption model. The documents leg remains the honest weak point, now by
construction: the graded targets rank documents by evidence class, but their
ceiling is the scenario's own prior of being right, and committed document cells
are still ~12% wrong (per-source silent error 0.120773, vs 0.479472 for the base),
so a 1% budget accepts almost none of them (coverage 0.006401, base 0.000000). The
first run's 0.015546 there was a seed-dependent tie-break (per-seed 0.400792 /
0.009896 / 0.401781), not a better result; the adopted headline is seed-stable
(per-seed 0.531420 / 0.529935 / 0.530925, spread 0.001484) and the four semantic
sources are solved (logs/tables/entity/triage at 0.995110-1.000000 coverage,
per-source silent error at most 0.007780). Closing the documents gap needs a
per-item within-field confidence the corruption engine does not yet model. Only the
language tower's projections are adapted, the Pixtral vision tower stays frozen.
The taught policy is the policy in the generator, not a learned judgment about
which real ERP should win, so a deployment would have to check it against its own
validators. Abstention quality is measured on generated and openly-licensed items,
not on a production sample.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @massaindustries, 2026-12-05

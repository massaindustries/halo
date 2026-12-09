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

A Halo LoRA SFT of `mistralai/Ministral-3-8B-Instruct-2512-BF16` on
**Archivist**, one mixed corpus from the five surfaces a data-prep pipeline actually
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
its eval set cannot hold up. In the adopted run **every taught confidence is
calibrated to measured correctness**: the clean log/table/entity/triage
extractions carry 0.96–0.99, printed canonical document values 0.90–0.95, the
annotation-rewritten vendor and address their honest 0.92/0.78 bands, and the
invoice id (whose gold is anchored on an OCR-word regex) 0.30–0.40. The eval gold,
eval items, prompt text and scorer are untouched; earlier graded-band and
flat-prior runs are kept as documented baselines. Nothing in `halo/` was changed: the submission is a
dataset, a recipe and an eval built on stock Halo SFT-VLM. What it improves is the
failure mode White Circle calls `false-success` — a confident, wrong value that
reaches the ERP and no reviewer ever sees.

## Result

Headline: **coverage at a 1% silent-error budget** — the share of decidable
fields auto-resolved while at most 1% of the auto-committed values are wrong or
invented. Higher is better.

- Base `mistralai/Ministral-3-8B-Instruct-2512-BF16`: **0.000164**
- Archivist (LoRA): **0.669470**

Supporting points (base → LoRA): coverage @ 0.5% / 2% / 5% silent error 0.000164 /
0.000164 / 0.000164 → 0.624113 / 0.774039 / 0.982022; coverage over all decidable
cells 0.893122 → 0.983506; silent-error rate over all commits 0.271849 → 0.052422;
risk-coverage AUC over commits (lower better) 0.166702 → 0.010665. Per source,
coverage @ 1% (base → LoRA): documents 0.000457 → 0.013260, logs 0.017522 →
0.996332, tables 0.095238 → 1.000000, entity 0.983164 → 1.000000, triage 0.012745 →
0.999019. Measured by the one command below, 3 sampling seeds 0/1/2, temperature
0.7, on the fixed 720-item five-source eval set, 1x H200.

The four semantic sources are solved. The **documents** leg remains the honest
weak point: committed document cells are still 0.138919 wrong (0.480324 for the
base), so documents coverage at 1% is 0.013260 — double the earlier submission's
0.006401 — while the pooled headline is 0.669470 (per-seed 0.665017 / 0.670954 /
0.672439). Calibrating the confidence instead of merely grading it is what moved
the headline: at the pooled 1% budget the clean non-document extractions fill the
error budget first, and the document fields enter in accuracy order until it binds.

## How to reproduce

```bash
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora-cal3
```

<!-- GPUs it needs, the GPU type you measured on, and how many minutes it takes. -->
One GPU, H200; the adapter eval takes about 21 minutes on that hardware.

## What it builds on

Nothing. Halo (the competition framework), Mistral's `Ministral-3-8B-Instruct-2512-BF16`
base model, and HuggingFace Transformers, TRL and PEFT are the tools it runs on,
not prior work it reuses.

## Limits

<!-- Where it does not help, what it costs, what you did not test. -->
The task is synthetic and narrow: a bounded field set over five sources and one
corruption model. The documents leg remains the honest weak point: committed
document cells are still 0.138919 wrong for the adapter (0.480324 for the base),
and the 1% budget doubles documents coverage from 0.006401 to 0.013260 because the
calibrated non-document extractions fill the budget first. The four semantic
sources are solved (logs/tables/entity/triage at 0.996332–1.000000 coverage,
per-source silent error at most 0.004881). A first attempt at the documents gap —
continuous per-item evidence grading — measured 0.509978 and was rejected. Only
the language tower's projections are adapted, the Pixtral vision tower stays frozen.
The taught policy is the policy in the generator, not a learned judgment about
which real ERP should win, so a deployment would have to check it against its own
validators. Abstention quality is measured on generated and openly-licensed items,
not on a production sample. On a disjoint held-out set (588 items, published as
`massaindustries/archivist-heldout-eval`) the same command gives 0.694818
(conservative per-seed minimum 0.683598) against 0.000815 for the base. The
untrained Ministral-3-14B base (1.75× the parameters) scores 0.001814 on the
same eval vs 0.000164 for the 8B base: scaling alone does not calibrate.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @massaindustries, 2026-12-05

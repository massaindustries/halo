# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-mistral
- Model: mistralai/Ministral-3-8B-Instruct-2512-BF16
- Category (optimization tracks): <!-- data-processing | tokenization | sft-step-time | async-rl | weight-sync | other -->
- Reference row (optimization tracks): <!-- the row ID, the same value as extra.reference_row in submission.yaml -->
- Best-use tracks: Best use of Modal (platform track, `partner_tracks: ["modal"]`)
- Team lead: @massaindustries
- Branch of the public fork that holds the final code: work

## What changed and why

A Halo LoRA SFT of `mistralai/Ministral-3-8B-Instruct-2512-BF16` on **Archivist**,
one training set with two halves: the five supplier surfaces a data-prep pipeline
actually faces (scanned/occluded invoice images through the Pixtral tower, raw log
lines, dirty CSV rows, calibrated vendor entity resolution, cross-field plausibility
triage), and 1,139 curated enterprise document cases for logistics, manufacturing and
pharma. Every row uses one answer contract: for each field, a canonical value **and
the model's own confidence**, or `null` to abstain and hand the field to a human. The
eval is selective prediction, not accuracy: the headline is how much of the decidable
work can be auto-resolved while at most 1% of committed values are wrong or invented: the failure mode White Circle calls `false-success`. Nothing in `halo/` was changed:
the submission is a dataset, a recipe and an eval built on stock Halo SFT-VLM.

## Result

720-item five-source supplier eval, 3 seeds, base and adapter by the same command
and scorer:

- Base `mistralai/Ministral-3-8B-Instruct-2512-BF16`: **0.000330**
- Archivist v8: **0.657760**

Supporting points (base → adapter): coverage @ 0.5% / 2% / 5% 0.000330 → 0.635164 /
0.789378 / 0.980868; coverage over all decidable cells 0.890483 → 0.980868;
silent-error rate over commits 0.268050 → 0.046201; risk-coverage AUC 0.159445 →
0.009036. Per source at 1%: documents 0.000914 → 0.010059, logs 0.012225 → 0.995925,
tables 0.895238 → 1.000000, entity 0.979798 → 1.000000, triage 0.013725 → 0.997059.

Held-out 588 items (disjoint): 0.701142 against 0.000815.

Three held-out benchmarks, 300 cases each, same loader, prompt and scorer:
SupplyBench-V1 0.6100 vs 0.2810, SteelBench-V1 0.5909 vs 0.1441, MedBench-V1
case-level STP@1% 0.0611 vs 0.0578; mean 0.4207 vs 0.1610.

The same benchmarks were run against six zero-shot API models. The adapter beats its
base by 2.2x and 4.1x, but **it is not state of the art**: a frontier model leads on
every one of the three domains, because its confidence is finer-grained. v8 writes
four tiers, 82% of its commits sit at 0.97 and 1.6% of those are wrong, so a 1%
budget cannot admit that tier whole. Accepting a confidence tier whole (the rule MedBench already uses) gives 0.437 and 0.431 on Supply and Steel and 0.650 on the
supplier eval, and the frontier models keep their lead. The full comparison is in the
writeup.

## How to reproduce

```bash
python custode/eval_command.py --model massaindustries/archivist-ministral3-8b-v8
```

The harness ships with this submission; `--model` selects which model it scores. With
no `--model`, the same command scores the base model from the same checkout, so the
baseline and the adapter come from one command, one loader and one scorer.

One H100, 19 minutes on the adapter side of the 720-item eval.

## What it builds on

Nothing but the tools it runs on: Halo (the competition framework), Mistral's
`Ministral-3-8B-Instruct-2512-BF16`, and HuggingFace Transformers, TRL and PEFT. The
training data is generated and curated for this submission.

## Limits

Synthetic, bounded: five sources and seven document fields, one corruption model, one
curated corpus. The documents leg remains the weakest source, coverage at 1% 0.010059.
MedBench barely moves the base, 0.0611 against
0.0578, because the clinical queues ask for counting and comparing, which a confidence
tier cannot fix. On all three benchmarks a zero-shot frontier API model resolves more
work at the same budget. Only the language tower's projections are adapted; the
Pixtral vision tower stays frozen. The taught policy is the policy of the corpus, so a
deployment must check it against its own validators, and abstention quality is
measured on generated and openly-licensed items, not on a production sample.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @massaindustries, 2026-12-05

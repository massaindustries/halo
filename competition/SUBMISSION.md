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
its eval set cannot hold up. Nothing in `halo/` was changed: the submission is a
dataset, a recipe and an eval built on stock Halo SFT-VLM. What it improves is the
failure mode White Circle calls `false-success` — a confident, wrong value that
reaches the ERP and no reviewer ever sees.

## Result

Headline: **coverage at a 1% silent-error budget** — the share of decidable
fields auto-resolved while at most 1% of the auto-committed values are wrong or
invented. Higher is better.

- Base `mistralai/Ministral-3-8B-Instruct-2512-BF16`: **0.000495**
- IL CUSTODE (LoRA): **0.270823**

Supporting points (base → LoRA): coverage @ 0.5% / 2% / 5% silent error 0.000495 /
0.000495 / 0.000495 → 0.005608 / 0.762164 / 0.975260; coverage over all decidable
cells 0.894772 → 0.980043; silent-error rate over all commits 0.267584 → 0.050151;
risk-coverage AUC over commits (lower better) 0.176336 → 0.022262. Per source,
coverage @ 1% (base → LoRA): documents 0.001372 → 0.015546, logs 0.010595 →
0.994703, tables 0.152381 → 1.000000, entity 0.989899 → 1.000000, triage 0.018627 →
1.000000. Measured by the one command below, 3 sampling seeds 0/1/2, temperature
0.7, on the fixed 720-item five-source eval set, 1x H200.

The four semantic sources are solved. The **documents** leg is the honest weak
point and the pooled figure is seed-unstable: per-seed coverage @ 1% on the adapter
is 0.400792 / 0.009896 / 0.401781. Both are reported rather than hidden.

## How to reproduce

```bash
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora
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
corruption model. The documents leg barely beats the base at the 1% budget
(0.001372 → 0.015546), because the adapter learned a near-constant confidence per
document field and so cannot rank a correct commit above a wrong one within a
field; only the language tower's projections are adapted, the Pixtral vision tower
stays frozen. The pooled 0.270823 is seed-unstable. The taught policy is the policy
in the generator, not a learned judgment about which real ERP should win, so a
deployment would have to check it against its own validators. Abstention quality is
measured on generated and openly-licensed items, not on a production sample.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @massaindustries, 2026-12-05

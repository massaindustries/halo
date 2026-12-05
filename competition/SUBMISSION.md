# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-mistral
- Model: mistralai/Ministral-3-8B-Instruct-2512-BF16
- Category (optimization tracks): <!-- data-processing | tokenization | sft-step-time | async-rl | weight-sync | other -->
- Reference row (optimization tracks): <!-- the row ID, the same value as extra.reference_row in submission.yaml -->
- Best-use tracks: <!-- modal, baseten, nebius, openrouter, firecrawl, lovable, white-circle, or none -->
- Team lead: @massaindustries
- Branch of the public fork that holds the final code: work

## What changed and why

A Halo LoRA SFT of `mistralai/Ministral-3-8B-Instruct-2512-BF16` on **IL CUSTODE**
(`ft-mistral`), a synthetic task of supplier master-data reconciliation. The
model reads the same supplier twice — an ERP record (`SOURCE_A`, the system of
record) and a supplier self-declaration (`SOURCE_B`, a portal form or a PDF) —
and for each of nine fields (`legal_name`, `vat_id`, `iban`, `country`, `city`,
`postal_code`, `payment_terms_days`, `currency`, `contact_email`) returns a
canonical value **and its own confidence**, or `null` to abstain and hand the
field to a human. It also decides whether the two records describe the same supplier. The
training data is written by a deterministic corruption engine
(`custode/generator.py`, standard library only, seed `20261205`) that teaches one
fixed policy per field: recover a value when only one side is structurally
invalid, abstain when both sides are valid but differ or when a checksum alone
disagrees. Nothing in `halo/` was changed: the submission is a dataset, a recipe
and an eval built on stock Halo SFT. What it improves is the failure mode White
Circle calls `false-success` — a confident, wrong value that reaches the ERP and
no reviewer ever sees.

## Result

Headline: **coverage at a 1% silent-error budget** — the share of decidable
fields auto-resolved while at most 1% of the auto-committed values are wrong or
invented. Higher is better.

- Base `mistralai/Ministral-3-8B-Instruct-2512-BF16`: **0.004809**
- IL CUSTODE (LoRA): **0.999171**

The base model can auto-resolve essentially nothing — its invented values sit at
confidence `1.0`, so they are the first thing the confidence curve accepts. The
fine-tune resolves the whole decidable workload while staying under the budget.
Supporting points (base → LoRA): coverage @ 0.5% / 2% / 5% silent error
0.004809 / 0.026700 / 0.108292 → 0.999171 / 0.999171 / 0.999171; coverage over
all decidable cells 0.332504 → 0.999171; silent-error rate over all commits
0.064810 → 0.002648; risk-coverage AUC over commits (lower better) 0.018802 →
0.003495; match accuracy 0.245 → 0.995833. Measured by the one command below, 3
sampling seeds 0/1/2, temperature 0.7, on the fixed 400-item eval set (generator
seed 999), 1x H200.

## How to reproduce

```bash
python custode/eval_command.py --model massaindustries/custode-ministral3-8b-lora
```

<!-- GPUs it needs, the GPU type you measured on, and how many minutes it takes. -->
One GPU, H200; the adapter eval takes about 29 minutes on that hardware.

## What it builds on

Nothing. Halo (the competition framework), Mistral's `Ministral-3-8B-Instruct-2512-BF16`
base model, and HuggingFace Transformers and PEFT are the tools it runs on, not
prior work it reuses.

## Limits

<!-- Where it does not help, what it costs, what you did not test. -->
The task is synthetic and narrow: nine fields of one domain, one corruption
model. The taught policy is the policy in the generator, not a learned judgment
about which real ERP should win; a deployment would have to check the policy
against its own validators. Only the text tower is trained — the Pixtral vision
tower is frozen and no item has an image. Abstention quality is measured on
generated items, not on a production sample.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @massaindustries, 2026-12-05

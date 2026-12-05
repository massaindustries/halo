# IL CUSTODE — calibrated supplier master-data reconciliation

A post-training entry for the White Circle Halo Competition, **Mistral track**
(`ft-mistral`), on `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

## The problem

A large company holds the same suppliers twice: once in the **ERP**, the system
of record (`SOURCE_A`), and once from the supplier's **self-declaration**
(`SOURCE_B`, a portal form, a PDF, a CSV). The two records drift. Legal names
gain a suffix, VAT numbers get a country prefix, IBANs are re-typed, payment
terms are written three ways. A back office must reconcile them **per field**:
take one side, repair it, or refuse and escalate.

The field is not short of tools that *format* an answer. It is short of systems
that know **when their own answer is not trustworthy**. A confident wrong IBAN
that reaches the ERP is worse than no answer at all: a human never sees it, and
it silently corrupts the master data. This is White Circle's `false-success`
failure mode in production form.

## The task the model learns

One item = two supplier records over nine fields (`legal_name`, `vat_id`,
`iban`, `country`, `city`, `postal_code`, `payment_terms_days`, `currency`,
`contact_email`). The model returns strict JSON:

```json
{"match": true,
 "fields": {"iban": {"value": "DE89...", "confidence": 0.93},
            "city": {"value": null,     "confidence": 0.04}, "...": {}}}
```

- `value` is a canonical value, or `null` = **abstain**, hand the field to a
  human.
- `confidence` is the model's own belief in that cell.
- `match` says whether the two records are the same supplier; when it is false
  every field abstains.

`country` is the **anchor**: the two records always agree on it, so
country-relative validity checks (VAT and IBAN prefix and length) stay
well-defined even when every other field is corrupt.

## Why it is not a formatting benchmark

The eval is _selective prediction_. For every `(item, field)` cell:

- **coverage** — the share of *decidable* cells (gold has a concrete value) where
  the model commits;
- **silent error** — a committed cell that is wrong or invented (a committed
  value where the gold is `null`, i.e. it should have abstained);
- **risk–coverage curve** — sweep the confidence bar over committed cells in
  descending confidence; the curve is cumulative silent error against coverage. A
  lower area is a better-calibrated system.

High accuracy with bad calibration does **not** win: sorting by stated
confidence must separate safe commits from unsafe ones. A model that is right but
unsure, or wrong or inventing while confident, is punished. This is the headline
metric: **coverage at a 1% silent-error budget** — how much of the decidable work
can be auto-resolved while at most 1% of the auto-committed values are wrong or
invented. Abstaining everything scores zero coverage, so it cannot win that way.

## How the data is made

`generator.py` (standard library only, fully deterministic) writes records
under a fixed policy, so training rows and fresh eval items come from the same
distribution through different seeds. Per field it draws one scenario:

| scenario | meaning | gold |
| --- | --- | --- |
| `agree` | both sides valid and equal | the value |
| `recover` | one side structurally invalid, the other valid | the valid side, repaired |
| `format` | same content, different spelling | the canonical spelling |
| `conflict` | both structurally valid but different | `null` (abstain) |
| `hard` | structurally valid but checksum-invalid, looks plausible | `null` (abstain) |
| `nonmatch` | different suppliers | `match=false`, all `null` |

The taught policy needs no external validator at inference: single-side
structural invalidity is recovered, a both-valid disagreement or a checksum-only
disagreement is abstained. The **corruption engine is the fresh-item
generator** — the judges can draw unseen items from the same distribution, so a
model fit to the eval set cannot hold up.

## Files

| file | role |
| --- | --- |
| `generator.py` | data generator: `sft`, `eval`, `raw` subcommands |
| `harness.py` | selective-prediction scorer |
| `eval_command.py` | **the one command that scores a model** |
| `eval_model.py` | model loading, chat rendering, batched generation |
| `configs/sft-ministral3-8b-custode-lora.yaml` | Halo SFT recipe (LoRA) |
| `test_generator.py`, `test_harness.py` | invariant tests |

## Reproduce

```bash
# training data and eval items (deterministic), from the repo root
python custode/generator.py sft  --seed 20261205 --n 4000 --out /tmp/custode-sft.jsonl
python custode/generator.py eval --seed 999      --n 400  --out /tmp/custode-eval.jsonl

# score a model (base, or the trained checkpoint / LoRA adapter), 3 seeds
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/custode-ministral3-8b-lora
```

Training uses Halo (`halo launch sft …`), data and checkpoints on the Hugging
Face Hub. Everything is open source by the final submission.

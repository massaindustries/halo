# IL CUSTODE — a calibrated Ministral for messy enterprise records

A post-training entry for the White Circle Halo Competition, **Mistral track**
(`ft-mistral`), on `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

## The problem

A data-prep pipeline has to read the records a company actually holds: scanned
and occluded **documents** the finance team OCR'd by eye, **log dumps** nobody
normalised, **CSV exports** with `ERROR` and `UNKNOWN` where a value should be,
and the supplier master data those records have to be reconciled against. The
record is messy and the same value shows up in more than one place, written more
than one way.

The field is not short of tools that *format* an answer. It is short of systems
that know **when their own answer is not trustworthy**. A confident wrong IBAN
that reaches the ERP is worse than no answer at all: a human never sees it, and
it silently corrupts the master data. This is White Circle's `false-success`
failure mode in production form.

## The task the model learns

Five sources, one answer contract. Every item is one messy record; the model
returns strict JSON:

```json
{"fields": {"vendor": {"value": "ACME SUPPLIES LTD", "confidence": 0.92},
            "total":  {"value": null,               "confidence": 0.05}, "...": {}}}
```

- `value` is a canonical value, or `null` = **abstain**, hand the field to a
  human.
- `confidence` is the model's own belief in that cell.

| source | input | fields | what is learned |
| --- | --- | --- | --- |
| `documents` | scanned / occluded invoice image (Pixtral tower) | `vendor`, `date_iso`, `address`, `total`, `currency`, `invoice_id`, `tax_id` | read a printed field, or refuse |
| `logs` | one raw log line | `timestamp`, `severity`, `component`, `host`, `pid`, `message` | extract a typed field from noise |
| `tables` | one dirty CSV row as text | `payment_method` | normalise a categorical token or refuse |
| `entity` | a messy vendor surface + a small candidate catalogue | `vendor_id` | resolve to a master id, or abstain |
| `triage` | one record printed in two regions | `vendor`, `invoice_id`, `date_iso`, `total` | commit fields that corroborate, refuse where they conflict |

The last two are the semantic core: *which master record is this?*, and *do the
two surfaces of this value agree?* — the two decisions a validator cannot make.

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

`mix.py` (standard library plus `Pillow`, fully deterministic) builds the whole
corpus from five source modules. Training rows and fresh eval items come from the
same generators through different seeds, so a model fit to its eval set cannot
hold up.

| source | corpora | generator |
| --- | --- | --- |
| `documents` | `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0), `katanaml-org/invoices-donut-data-v1` (MIT) | deterministic occlusion / blur / jitter rendering |
| `tables` | `adityasuyal/cafe-sales-cleaned` (MIT), raw CSVs | dirty tokens kept intact |
| `logs` | — | synthetic, seeded per item |
| `entity` | — | synthetic catalogue + surface corruption |
| `triage` | — | synthetic two-surface records |

The design rule is **"the model owns meaning; the pipeline owns exactness."** The
model returns surfaces verbatim and canonicalises only on meaning; format
normalisation (epoch/ISO/syslog timestamps, checksums, tax-id prefixes) stays in
deterministic pipeline code on-premise. The corruption engine carries the
confidence the model should hold about each scenario, so the supervision is a
*policy*, not a naive label.

## Files

| file | role |
| --- | --- |
| `mix.py` | builds the five-source corpus (`--report`, `--out-sft`, `--out-eval`, `--push`) |
| `docs_source.py` | documents source: SROIE + donut invoices, occlusion rendering |
| `logs_source.py` | synthetic raw log lines |
| `tables_source.py` | dirty CSV rows from `cafe-sales-cleaned` |
| `entity_source.py` | Phase B: calibrated vendor entity resolution |
| `triage_source.py` | Phase B: cross-field plausibility triage |
| `harness.py` | selective-prediction scorer (pooled, per source, per field) |
| `eval_command.py` | **the one command that scores a model** |
| `eval_model.py` | model loading, chat rendering, batched generation |
| `fields.py` | shared typed normaliser |
| `generator.py` | legacy two-supplier generator (fallback only) |
| `configs/sft-ministral3-8b-custode-mixed-lora.yaml` | Halo SFT-VLM recipe (LoRA), the submission |
| `configs/sft-ministral3-8b-custode-lora.yaml` | text-only incumbent recipe (fallback) |
| `test_sources.py`, `test_harness.py`, `test_generator.py` | invariant tests |

## Reproduce

```bash
# training data and eval items (deterministic), from the repo root
python custode/mix.py --out-sft /tmp/custode-mixed-sft.jsonl --out-eval /tmp/custode-mixed-eval.jsonl
python custode/mix.py --report    # sample shapes + oracle score

# score a model (base, or the trained adapter), 3 seeds
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora
```

Training uses Halo on one H200:

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-mixed-lora.yaml -- \
  --output_dir=/outputs/custode-mixed-lora-v2 --report_to=none
```

Data, checkpoints and the measured results live on the Hugging Face Hub and under
`custode/artifacts/`. Everything is open source by the final submission.

# IL CUSTODE

**A small model that knows when not to answer.** Post-training track `ft-mistral`,
White Circle Halo Competition. Base model:
`mistralai/Ministral-3-8B-Instruct-2512-BF16`.

---

## The problem

Every company that has been around for a while holds the same suppliers twice.
Once in the **ERP**, the system of record — the row finance pays from. Once from
the supplier's own **self-declaration**: a portal form, an onboarding PDF, a
spreadsheet the account manager filled in by hand. The two drift apart. A legal
name gains a `S.p.A.` suffix, a VAT number gains a country prefix, an IBAN is
retyped with a transposed pair, payment terms are written three different ways.

Somebody in the back office has to reconcile them, field by field: take one side,
repair one side, or refuse and escalate.

This is not a formatting problem. The models are fine at producing a clean JSON
object. The problem is that **a wrong answer and a right answer look identical**
when they come out. If a confidently wrong IBAN reaches the ERP, no human ever
sees it, and the master data rots silently — the supplier is paid twice, or not
at all, weeks later. Illustrative cost per bad master-data record: a duplicate
supplier entry is routinely €50–500 of manual cleanup by the time anyone notices,
and a misdirected payment is unbounded.

That failure mode has a name in the White Circle control layer: **`false-success`**
— a run that reports success and corrupts something. IL CUSTODE is that failure
mode turned into a training task, and a metric that captures it.

## The twist: abstention is the product

Most reconciliation "AI" wraps a model in a validator and has it emit the most
likely value. We do the opposite. The model is trained to emit, for every field,
**a canonical value and its own confidence — or `null`, meaning "I refuse, send
this to a human."** The interesting output is the `null`. The eval is
*selective prediction*, not accuracy: a system that gets 99% of fields right and
is wrong on the 1% it was sure about is worthless, because that 1% is the only
1% that matters.

This is the gap tooling does not close. A schema validator catches a malformed
IBAN; it cannot tell you that two well-formed IBANs disagree and the model should
refuse. Calibration is the missing piece, and it is measurable.

## The task

One item is a pair of records for one supplier over nine fields:

`legal_name`, `vat_id`, `iban`, `country`, `city`, `postal_code`,
`payment_terms_days`, `currency`, `contact_email`.

The model returns strict JSON:

```json
{
  "match": true,
  "fields": {
    "legal_name": { "value": "ACME SPA", "confidence": 0.94 },
    "iban":       { "value": null,       "confidence": 0.05 },
    "...":        { }
  }
}
```

- `value` is a canonical value, or `null` = **abstain**.
- `confidence` is the model's stated belief in that cell.
- `match` says whether the two records are the same supplier; when it is `false`
  every field abstains, because there is nothing to reconcile.

`country` is the **anchor**: the two records always agree on it, so
country-relative validity (VAT and IBAN prefix and length) stays well defined
even when every other field is corrupt. This is what lets the taught policy
reason about `vat_id` and `iban` without an external registry.

## The data: a corruption engine, not a scrape

`custode/generator.py` is standard-library Python, fully deterministic, and it is
both the training-set generator and the fresh-item generator. Per field it draws
one scenario from a fixed policy, so training rows and unseen eval items come from
the same distribution through different seeds:

| scenario | what the two sides look like | gold |
| --- | --- | --- |
| `agree` | both valid and equal | the value |
| `recover` | one side structurally invalid, the other valid | the valid side, repaired |
| `format` | same content, different spelling | the canonical spelling |
| `conflict` | both valid but different | `null` (abstain) |
| `hard` | a checksum-invalid value that looks plausible | `null` (abstain) |
| `nonmatch` | two different suppliers | `match=false`, all `null` |

Because the corruption engine *is* the fresh-item generator, a model that
memorises its eval set cannot hold up: the judges draw new items of the same kind
from the same engine. There is no way to fit the test.

Training set: 4000 conversations, seed `20261205`. Eval set: 400 items, seed
`999`, disjoint. 100% synthetic; no third-party data, no model wrote the text.

## The eval: silent errors are what we count

`custode/harness.py` scores a model as a selective predictor. For every
`(item, field)` cell:

- **coverage** — the share of cells the model commits to (value ≠ `null`).
- **silent-error rate** — among committed cells, the share that are wrong, or
  invented (a committed value where the gold is `null`). This is the number a
  finance team never sees.
- **risk–coverage AUC** — sort cells by stated confidence, commit in descending
  order, sweep the threshold; the area under silent-error vs. coverage. A system
  whose confidence *separates* its safe commits from its unsafe ones has a low
  area; one that is confidently wrong does not.

The headline is **silent-error rate at a fixed coverage**. High accuracy with bad
calibration does not win.

## Results

<!-- FILL from the measured eval: base vs tuned, silent-error at fixed coverage, coverage, risk-coverage AUC, per-field. -->

## How to reproduce

```bash
# training data and eval items (deterministic)
python custode/generator.py sft  --seed 20261205 --n 4000 --out /tmp/sft.jsonl
python custode/generator.py eval --seed 999      --n 400  --out /tmp/eval.jsonl

# score a model (base, or the trained LoRA adapter), 3 seeds, one command
python custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py massaindustries/custode-ministral3-8b-lora
```

Training ran with Halo on one H200 (HuggingFace Jobs):

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-lora.yaml -- \
  --output_dir=/outputs/custode-8b-lora --report_to=none
```

## Artifacts

| what | where |
| --- | --- |
| Model (LoRA adapter) | `massaindustries/custode-ministral3-8b-lora` |
| Training set | `massaindustries/custode-sft` |
| Eval set | `massaindustries/custode-eval` |
| Code (generator, harness, eval, recipe) | `custode/` in the submission fork |

## Third-party materials

- `mistralai/Ministral-3-8B-Instruct-2512-BF16` (Mistral AI), the frozen base.
- Halo (White Circle), the training framework — used unmodified.
- HuggingFace Transformers, TRL, Accelerate, PEFT — the stack Halo runs on.
- Nothing else. No external dataset and no model-generated text.

## Platforms used

- **HuggingFace Jobs** — all training and evaluation compute, on 1× H200. Chosen
  because it needs no card and bills against the competition credits.
- No other partner platform was used for compute.

## Where it does not help

Nine fields, one domain, one synthetic corruption model. The taught policy is
the policy in the generator; a real deployment must check it against its own
validators. The Pixtral vision tower is frozen and no item has an image. Whether
the calibration transfers to a production sample is untested.

---

Team lead: @massaindustries

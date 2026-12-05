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
at all, weeks later. The cleanup cost is an unsourced order-of-magnitude estimate,
not a measured figure: a duplicate supplier entry runs €50–500 of manual work by
the time anyone notices, and a misdirected payment is unbounded.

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

- **decidable** — the gold has a concrete value (the two sides agree, or one side
  is repairable). Everything else is a field only a human can resolve.
- **coverage** — the share of *decidable* cells the model commits to (value ≠
  `null`).
- **silent error** — a committed cell that is wrong, or invented (a committed
  value where the gold is `null`, i.e. the model should have abstained). This is
  the number a finance team never sees.
- **risk–coverage curve** — sort the committed cells by stated confidence, accept
  them highest-first, and plot cumulative silent error against coverage. A
  system whose confidence *separates* its safe commits from its unsafe ones
  stays safe as the bar drops; one that is confidently wrong does not.

The headline is **coverage at a 1% silent-error budget**: how much of the
decidable work can be auto-resolved while no more than 1% of the auto-committed
values are wrong or invented. This is the metric that punishes the `false-success`
mode by construction — the base model's invented values sit at confidence `1.0`,
so they are the *first* thing the curve accepts and they collapse the budget.
High accuracy with bad calibration does not win; abstaining everything does not
win either, because abstaining scores zero coverage.

## Results

All numbers from `custode/eval_command.py`, 3 sampling seeds (0/1/2), temperature
0.7, batch 8, max 768 new tokens, on the fixed 400-item eval set (generator seed
999), 1x H200. Base = `mistralai/Ministral-3-8B-Instruct-2512-BF16`; IL CUSTODE =
the LoRA adapter. The headline is coverage at a fixed silent-error budget; higher
is better.

| metric | base | IL CUSTODE |
| --- | --- | --- |
| **coverage @ 1% silent error (headline)** | **0.0048** | **0.9992** |
| coverage @ 0.5% / 2% / 5% silent error | 0.0048 / 0.0267 / 0.1083 | 0.9992 / 0.9992 / 0.9992 |
| coverage over all decidable cells | 0.3325 | 0.9992 |
| silent-error rate over all commits (lower better) | 0.0648 | 0.0026 |
| risk–coverage AUC over commits (lower better) | 0.0188 | 0.0035 |
| match accuracy (same supplier) | 0.245 | 0.996 |
| invented values (mean per seed) | 46 | 5.3 |

The base model is worse than it looks. It does commit to a third of the decidable
fields, but on records that are *not* the same supplier it invents a value at
confidence `1.0` (46 times per seed), and it marks almost every pair `match=false`
(37 `true` of 400, against 339 that are truly the same supplier) for a match
accuracy of 0.245 — barely above the 0.15 an always-`false` guess scores. Those
confident inventions are exactly the cells the risk–coverage curve accepts first,
so the base score at a 1% budget is ~0.005: there is almost no field it can be
trusted to auto-resolve. This is the `false-success` mode, measured.

The fine-tune learns the taught policy: recover a field when only one side is
structurally invalid, abstain when both sides are valid but differ (or a checksum
alone disagrees), and mark two different suppliers `match=false`. It leaves almost
nothing to a human and still holds 0.26% silent error, under the 1% budget. The
gap is not raw accuracy — it is calibration and the willingness to abstain, which
is the whole point.

Training: LoRA (r=32, alpha=64) on the language tower only, 1 epoch (495 steps)
over 4000 generated conversations, `train_loss` 0.0378, `eval_loss` 0.03166, about
10 minutes on one H200. The Pixtral vision tower is frozen and no item has an
image.

## How to reproduce

```bash
# training data and eval items (deterministic)
python custode/generator.py sft  --seed 20261205 --n 4000 --out /tmp/sft.jsonl
python custode/generator.py eval --seed 999      --n 400  --out /tmp/eval.jsonl

# score a model (base, or the trained LoRA adapter), 3 seeds, one command
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/custode-ministral3-8b-lora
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

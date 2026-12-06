# IL CUSTODE

**An on-premise Ministral-3 8B that reads messy enterprise records and abstains
instead of inventing values.** Post-training track `ft-mistral`, White Circle Halo
Competition. Base model: `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

---

## The problem, stated honestly

Companies hold the same supplier twice. Once in the **ERP**, the row finance pays
from. Once from the supplier's own **self-declaration** — a portal form, an
onboarding PDF, a hand-filled spreadsheet. The two drift apart: a legal suffix
appears, a VAT number gains a country prefix, an IBAN is retyped with a transposed
pair. And the raw material is messier than that: the ERP side also holds **scanned
documents** the finance team OCR'd by eye, **log dumps** nobody normalised, and
**CSV exports** with `ERROR` and `UNKNOWN` where a value should be.

The models are not bad at emitting a clean JSON object. The problem is that **a
wrong answer and a right answer look identical on the way out.** A confidently
wrong IBAN reaches the ERP, no reviewer ever sees it, and the master data rots
silently. White Circle's control layer has a name for that failure: **`false-success`**
— a run that reports success and corrupts something. IL CUSTODE is that failure
mode turned into a training task and into a metric.

This is not a formatting problem and it is not "AI that cleans your data". A
schema validator catches a malformed IBAN; it cannot tell you that two well-formed
IBANs disagree and the right move is to refuse. The missing piece is
**calibration** — knowing, per field, how much of its own answer to trust — and it
is measurable.

## The twist: abstention is the product

Most reconciliation tooling wraps a model in a validator and makes it emit the most
likely value. We do the opposite. The model is trained to emit, for every field,
**a canonical value and its own confidence — or `null`, meaning "I refuse, send
this to a human."** The interesting output is the `null`. The eval is *selective
prediction*, not accuracy: a system that gets 99% of fields right and is wrong on
the 1% it was sure about is worthless, because that 1% is the only 1% that matters.

This is the established framing of **risk–coverage** selective prediction
(Geifman & El-Yaniv, NeurIPS 2017; Conformal Risk Control, ICLR 2024), and more
recently of **per-field selective risk control for document extraction** (Gurram,
2026). The headline is **coverage at a ≤1% silent-error budget**: how much of the
decidable work can be auto-resolved while no more than 1% of the auto-committed
values are wrong or invented. A system whose confidence *separates* its safe commits
from its unsafe ones keeps coverage as the budget tightens; one that is confidently
wrong collapses. We report the whole risk–coverage curve and its area, not a single
flattering point.

## The task: five messy sources, one answer contract

One item is one messy enterprise record; the answer is always the same strict JSON:

```json
{ "fields": { "vendor": { "value": "ACME SUPPLIES LTD", "confidence": 0.92 },
              "total":  { "value": null,               "confidence": 0.05 } } }
```

`value` is a canonical value or `null` (abstain); `confidence` is the model's own
belief in that cell. Five sources share that contract, covering the three things a
data-prep pipeline actually faces — read it, normalise it, decide whether to keep
it:

| source | input | fields | what is being learned |
| --- | --- | --- | --- |
| **documents** | scanned / occluded invoice images (Pixtral tower) | `vendor`, `date_iso`, `address`, `total`, `currency`, `invoice_id`, `tax_id` | read a printed field, or refuse |
| **logs** | raw log lines | `timestamp`, `severity`, `component`, `host`, `pid`, `message` | extract a typed field from noise |
| **tables** | dirty CSV rows as text | `payment_method` | normalise a categorical token or refuse |
| **entity** | vendor surface + a small candidate catalogue | `vendor_id` | the Phase-B matcher: resolve to a master id, or abstain |
| **triage** | one record whose fields appear in *two* page regions | `vendor`, `invoice_id`, `date_iso`, `total` | corroborate or refuse |

The last two are the semantic core. **Entity resolution** answers *which master
record is this?* — the worst field in a scanned document is the free-text vendor
name, and the product answer is not "type the name" but "resolve it, or hand the
pair to a human". **Cross-field triage** answers the complementary question: the
fields are already on the page, but the same value is printed twice in two regions
(a letterhead and a remit-to block) — commit it when the two surfaces corroborate,
abstain when they genuinely conflict, because a value printed two different ways is
a person's job to settle.

## The data: a corruption engine is the instructor

The training set is generated, not scraped, and the generator *is* the eval-set
generator. That is the anti-memorisation property: the judges can draw fresh items
of the same kind from the same engine, so a model fit to its eval set cannot hold
up.

- **documents** come from two real, openly-licensed corpora — `jsdnrs/ICDAR2019-SROIE`
  (CC-BY-4.0) and `katanaml-org/invoices-donut-data-v1` (MIT) — with the visible
  corruption (blur, occlusion, jitter, surface rewrites) applied deterministically.
- **tables** come from `adityasuyal/cafe-sales-cleaned` (MIT), loaded raw with its
  dirty tokens intact.
- **logs**, **entity** and **triage** are fully synthetic, standard-library Python,
  seeded per item.

The design rule is **"the model owns meaning; the pipeline owns exactness."** The
model returns surfaces verbatim and canonicalises only on meaning; format
normalisation (epoch/ISO/syslog timestamps, checksums, tax-id prefixes) stays in
deterministic pipeline code on-premise. The corruption engine is the instructor
leg: each scenario carries the confidence the model should hold about it, so the
supervision is a *policy*, not a naive label.

## Results

One mixed dataset, one SFT-VLM LoRA, one adapter; base and adapter scored by
`custode/eval_command.py` in a single job (HuggingFace Jobs
`6b157290dccc34da94596ee0`), 3 sampling seeds, on the fixed 720-item five-source
eval set (2984 cells, 2021 decidable). Wall time in that job: base 836 s, adapter
1177 s. The submitted adapter is the **graded-confidence retrain** (the mechanism
is below): SFT job `6b156e985f905d980060e3d7`, train_loss 0.09315, 733.9 s on
1× H200. The first run's full record (flat per-field priors; eval job
`6b14a3badccc34da9455b894`, base 931 s / adapter 1270 s, headline 0.270823 with
per-seed spread 0.391885) is kept in `custode/artifacts/eval-results.txt` as a
documented baseline and for rollback.

**Headline — coverage at a 1% silent-error budget (fraction of decidable cells
auto-resolved while ≤1% of committed values are wrong or invented):**

| budget | base | IL CUSTODE |
| --- | --- | --- |
| 0.5% | 0.000000 | 0.229259 |
| **1%** | **0.000000** | **0.530760** |
| 2% | 0.000000 | 0.665841 |
| 5% | 0.000000 | 0.983176 |

Supporting: coverage over all decidable cells 0.898070 → 0.983176; silent-error
rate over all commits 0.271959 → 0.045646, below 5% for the first time;
risk–coverage AUC over commits (lower is better) 0.180061 → 0.019194; parse rate
0.978703 → 1.000000. The base model resolves essentially nothing at any budget —
its invented values sit at confidence `1.0`, so they are the first thing the
curve accepts.

**Per source, coverage at 1% / silent error (base → adapter):**

| source (cells) | cov@1% | silent error |
| --- | --- | --- |
| documents (1260) | 0.000000 → **0.006401** | 0.479472 → 0.120773 |
| logs (900) | 0.013039 → **0.995110** | 0.110892 → 0.003264 |
| tables (224) | 0.095238 → **1.000000** | 0.211954 → 0.000000 |
| entity (120) | 0.989898 → **1.000000** | 0.000000 → 0.000000 |
| triage (480) | 0.014705 → **1.000000** | 0.093722 → 0.007780 |

The **four semantic sources are solved**: at the 1% budget the adapter
auto-resolves logs, tables, entity resolution and cross-field triage at
0.995110–1.000000 coverage with at most 0.007780 per-source silent error. **The
documents leg is the honest weak point, and we report it as such.** There, the
graded targets moved the ranking, but a 1% budget still accepts almost none of the
document cells: coverage at 1% is 0.006401, base 0.000000.

**Why the documents leg stays weak, and why that is now by construction.** The
first run taught a **near-constant confidence per document field** — stable across
seeds, but carrying no information *within* a field, so the confidence curve could
not rank a correct commit above a wrong one and coverage-at-budget collapsed. The
submitted run replaces the flat priors with **graded bands**
(`custode/docs_source.py`, `graded_confidence`, commit `20ce8534`): vendor and
address step down from 0.78 toward 0.40 as the printed read fragments
(0.40 + 0.38 × token coverage), a total is taught 0.95 when its fragments appear
once and 0.85 when they appear twice, `date_iso` keeps 0.92 on the pinned shape,
0.86 on other shapes and 0.80 when both shapes are valid, and
currency/invoice_id/tax_id sit at 0.85 with one candidate and 0.70 with conflicting
candidates. That is what turned documents from a seed-dependent tie-break into a
real ranking. But the bands grade *examples*: they rank within a field only
coarsely, by evidence class, and their ceiling is the scenario's own prior of being
right. On this eval, committed document cells are still ~12% wrong (per-source
silent error 0.120773, vs 0.479472 for the base), so a 1% budget accepts almost
none of them (coverage 0.006401). Closing the gap needs what the corruption engine
does not yet model — a per-item, within-field confidence — and that is a data
problem for the next retrain, not a scoring fix. We report the number we measured
instead of the one we wanted.

**Seed stability.** The adopted headline is seed-stable — per-seed coverage at 1%
is 0.531420 / 0.529935 / 0.530925, spread 0.001484, with per-seed silent error
0.043956 / 0.045363 / 0.047619. The first run's 0.270823 was real but unstable
(spread 0.391885, per-seed 0.400792 / 0.009896 / 0.401781): its documents cells
were a constant-confidence tie-break the sampling seed decided. We report the
pooled figure and the per-seed spread together, because a headline that hides them
would not be honest.

**The per-item confidence we suspected was needed -- measured, and it lost.** The
paragraph above names per-item grading as the likely next step, so we ran that
retrain (v4): confidence graded from each image's own evidence -- continuous,
not banded -- same corpus, same frozen eval, same job shape, 3 seeds. It is a
real improvement off-metric: coverage at 0.5% silent error 0.229259 -> 0.383638
and risk-coverage AUC 0.019792 -> 0.017166. But at the metric's 1% operating
point the extra abstention sheds more accepted document cells than the better
ranking wins back (documents coverage at 1% 0.006401 -> 0.004572), and the
headline fell 0.530760 -> 0.509978. The submission keeps the bands and only what
the metric confirms; the rejected run's full record is in
`custode/artifacts/eval-results.txt` ("REJECTED v4"), its code in
`custode/artifacts/v4-continuous-targets.patch`.

## Where this sits

**The task is a documented one.** Bodensohn et al., *Unveiling Challenges for LLMs
in Enterprise Data Engineering* (PVLDB 19(2), 2026), and the LLM data-preparation
surveys (Zhou et al., 2026; He et al., *IEEE TKDE* 38(10), 2026) lay out exactly
this workload — messy enterprise **tabular** records — and name abstention as an
open need. We do not claim to automate cleaning; **we build and measure the
calibrated side-channel** those pipelines are missing, end to end.

**The semantic pieces have prior art, and we position against it.** Entity
resolution with LLMs is established (Peeters, Steiner & Bizer, EDBT 2025; Wang et
al., *Match, Compare, or Select?*, COLING 2025). Those systems ask *are these two a match?*; ours is the
bounded product form — resolve a noisy surface to a small catalogue id, with a
confidence, or abstain. Cleaning-by-routing-to-programs is established too (TabClean,
2026; collaborative large/small data repair, 2026); we do the **complementary** job,
where the small on-prem model *judges* and deterministic code *repairs*.

**The metric is established — we inherit it and re-anchor it on documents.** Coverage
at a risk budget is selective classification (Geifman & El-Yaniv, NeurIPS 2017),
made distribution-free by Conformal Risk Control (ICLR 2024), and recently applied
per field to document extraction (Gurram, 2026). Calibration as a first-class LLM
criterion is now studied directly (ConfidenceBench, 2026; Sanz-Guerrero & von der
Wense, 2026; tabular QA confidence, 2026). Our contribution is to carry that framing
into the White Circle `false-success` failure mode and report the whole curve.

**Why a small on-prem model.** LoRA Land (2024) shows 224 of 310 fine-tuned
7B-class models beating GPT-4 on their tasks — the economic case for an 8B that runs
where the data lives, rather than shipping documents to an API. Honesty about the
boundary: our generator and our eval share a distribution, and selective
classification degrades under shift (Liang, Peng & Sun, TMLR 2024); we measure on
held-out seeds and openly-licensed corpora, not on a production sample.

## How to reproduce

The one eval command, run on the base model and on the trained one by the same
script and the same seeds:

```bash
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora-cal
```

Training ran with Halo on one H200 (HuggingFace Jobs `6b156e985f905d980060e3d7`):

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-mixed-lora.yaml -- \
  --output_dir=/outputs/custode-mixed-lora-v3 --report_to=none
```

## Artifacts

| what | where |
| --- | --- |
| Model (mixed LoRA adapter, submitted) | `massaindustries/custode-mixed-ministral3-8b-lora-cal` |
| First-run adapter (flat priors; lineage and rollback) | `massaindustries/custode-mixed-ministral3-8b-lora` |
| Training set (five sources, 3826 rows, graded-target revision `08b466c7`) | `massaindustries/custode-mixed-sft` |
| Eval set (five sources, 720 items) | `massaindustries/custode-mixed-eval` |
| Evidence (training log, eval JSON, timings, per-run record) | `custode/artifacts/` in the submission fork |
| Code | `custode/` in the submission fork |

## Third-party materials

- `mistralai/Ministral-3-8B-Instruct-2512-BF16` (Mistral AI) — the frozen base.
- Halo (White Circle) — the training framework, used unmodified.
- `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0), `katanaml-org/invoices-donut-data-v1` (MIT),
  `adityasuyal/cafe-sales-cleaned` (MIT) — the real corpora, read-only.
- HuggingFace Transformers, TRL, Accelerate, PEFT — the stack Halo runs on.

## Platforms used

- **HuggingFace Jobs** — all training (SFT-VLM LoRA) and evaluation compute, on
  1× H200. Chosen because it needs no card and bills against the competition
  credits. Train jobs `6b149fa1dccc34da9455a6fc` (first run) and
`6b156e985f905d980060e3d7` (submitted adapter); eval jobs
`6b14a3badccc34da9455b894` (first run) and `6b157290dccc34da94596ee0`
(submitted adapter).
- No other partner platform was used for compute.

## Where it does not help

One model, one mixed dataset, one submitted adapter (the graded-confidence
retrain; the first run is kept for lineage and rollback); five sources and a
bounded field set. Only the language tower's projections are adapted — the Pixtral
vision tower stays frozen. The documents leg remains weak, by construction, for
the reason analysed above; the rest of the headline is now seed-stable. The
taught policy is the policy encoded in the generator, so a real deployment must
re-check it against its own validators. Arithmetic is deliberately out of scope —
the model judges meaning, the pipeline does math. Abstention quality is measured on
generated and openly-licensed items, not on a production sample.

---

Team lead: @massaindustries

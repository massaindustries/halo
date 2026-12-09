![Archivist — data cleaning model for reliable, low-hallucination data](cover.png)

# Archivist

**An on-premise Ministral-3 8B that reads messy enterprise records and abstains
instead of inventing values.** Post-training track `ft-mistral`, White Circle Halo
Competition. Base model: `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

| where | link |
| --- | --- |
| Model (8B LoRA, submitted) | [`custode-mixed-ministral3-8b-lora-cal3`](https://huggingface.co/massaindustries/custode-mixed-ministral3-8b-lora-cal3) |
| Code (public fork, branch `work`) | [`massaindustries/halo`](https://github.com/massaindustries/halo/tree/work) |
| Manifest | [`competition/submission.yaml`](https://github.com/massaindustries/halo/blob/work/competition/submission.yaml) |
| Training set | [`custode-mixed-sft` @ `37d14699`](https://huggingface.co/datasets/massaindustries/custode-mixed-sft/tree/37d14699d30651e4789373ad87b8de3a409badf2) |
| Eval set (official) | [`custode-mixed-eval`](https://huggingface.co/datasets/massaindustries/custode-mixed-eval) |
| Held-out eval | [`archivist-heldout-eval`](https://huggingface.co/datasets/massaindustries/archivist-heldout-eval) |
| Trajectories | [`archivist-trajectories`](https://huggingface.co/datasets/massaindustries/archivist-trajectories) |
| Post | [X](https://x.com/frances23398579/status/2130612319369543713) |

## Performance

One mixed dataset, one SFT-VLM LoRA, one adapter; base and adapter scored by
`custode/eval_command.py` in a single job (HuggingFace Jobs
`6b1875086c85904311529da1`), 3 sampling seeds, on the fixed 720-item five-source
eval set (2984 cells, 2021 decidable). Wall time in that job: base 929 s, adapter
1244 s. The submitted adapter is the **calibrated-confidence retrain** (the
mechanism is below): SFT job `6b1871516c85904311529695`, train_loss 0.09311,
736.3 s on 1× H200, on training-set revision `37d14699`. Every earlier run's full
record is kept in `custode/artifacts/eval-results.txt`: the graded-band v3 retrain
(headline 0.530760; eval job `6b157290dccc34da94596ee0`, base 836 s / adapter
1177 s), the first flat-prior run (headline 0.270823, per-seed spread 0.391885;
eval job `6b14a3badccc34da9455b894`), and the rejected v4 per-item-evidence
variant (headline 0.509978).

**Headline — coverage at a 1% silent-error budget (fraction of decidable cells
auto-resolved while ≤1% of committed values are wrong or invented):**

| budget | base | Archivist |
| --- | --- | --- |
| 0.5% | 0.000164 | 0.624113 |
| **1%** | **0.000164** | **0.669470** |
| 2% | 0.000164 | 0.774039 |
| 5% | 0.000164 | 0.982022 |

Supporting: coverage over all decidable cells 0.893122 → 0.983506; silent-error
rate over all commits 0.271849 → 0.052422; risk–coverage AUC over commits (lower
is better) 0.166702 → 0.010665; parse rate 0.977314 → 1.000000. The base model
resolves essentially nothing at any budget — 0.000164 is one cell — because its
invented values sit at confidence `1.0` and are the first thing the curve accepts.

**Per source, coverage at 1% / silent error (base → adapter):**

| source (cells) | cov@1% | silent error |
| --- | --- | --- |
| documents (1260) | 0.000457 → **0.013260** | 0.480324 → 0.138919 |
| logs (900) | 0.017522 → **0.996332** | 0.109721 → 0.004482 |
| tables (224) | 0.095238 → **1.000000** | 0.216540 → 0.000000 |
| entity (120) | 0.983164 → **1.000000** | 0.000000 → 0.000000 |
| triage (480) | 0.012745 → **0.999019** | 0.090623 → 0.004881 |

The **four semantic sources are solved**: at the 1% budget the adapter
auto-resolves logs, tables, entity resolution and cross-field triage at
0.996332–1.000000 coverage with at most 0.004881 per-source silent error. **The
documents leg is the honest weak point, and we report it as such**: coverage at 1%
is 0.013260, double the previous submission's 0.006401, and committed document
cells are still 0.138919 wrong.

**Seed stability.** The adopted headline is seed-stable — per-seed coverage at 1%
is 0.665017 / 0.670954 / 0.672439, with per-seed silent error 0.055912 / 0.048306 /
0.053049. We report the pooled figure and the per-seed values together, because a
headline that hides them would not be honest.

**Held-out check: a second, disjoint evaluation.** To test that the numbers are
not an artefact of the eval set, we built an independent 588-item set — SROIE
`test` rows 180–329 (the official eval uses 0–179; the SFT corpus the disjoint
`train` split), tables rows 150–269 of the eval split, and fresh generator seeds
(2027) for logs/entity/triage — and scored it with the same command, scorer and
3 seeds (`massaindustries/archivist-heldout-eval`, published). Decontamination
(`custode/heldout.py --check`): no document-key, item-id or transaction-id
overlap with training or the official eval; two held-out receipts were
near-duplicates of training rows (Jaccard ≥ 0.85 and identical gold) and are
excluded; the rest shares only merchant boilerplate, exactly as the official
eval does. On that held-out set Archivist scores **0.694818** at the 1% budget
(per-seed 0.689106 / 0.683598 / 0.711750 — the conservative lower bound is
0.683598) against 0.000815 for the base; documents coverage rises to 0.036171
with silent error 0.107446, and logs/tables/entity/triage stay at 1.000000. The
model passes an evaluation it was never trained or tuned on.

**No overfitting: contamination and held-out checks, measured.** The training
and eval sets are disjoint by construction and by measurement. Documents: SFT
rows are the official SROIE `train` split (626 scans); the official eval uses
`test` rows 0–179 and the held-out set rows 180–329, with the two near-duplicate
receipts (same gold, Jaccard ≥ 0.85) removed. Text sources: SFT uses generator
seed 7, the official eval seed 999, the held-out set seed 2027, so ids cannot
collide. The checks (`custode/artifacts/official-eval-check.txt`) report **zero
document-key overlap and zero item-id overlap** between the official eval and
the SFT corpus; the remaining similarity is merchant boilerplate
(max Jaccard 0.897, mean 0.388) and is identical in the held-out set — it is a
property of the receipt corpus, not leakage of answers. An end-to-end check on
the **published** corpus (`custode/artifacts/leakage-check.txt`) confirms it: the
3,826 SFT rows and the 720 eval items share **zero item ids**, and no
official-eval document is a near-duplicate with identical gold of any training
document. And the held-out run scores 0.694818 against 0.669470 on the official
eval, with a per-seed lower bound of 0.683598: a model that had overfit its eval
would collapse there instead of improving. The external models benchmarked
below never saw any of these items.

**Scaling is not the fix.** The untrained `Ministral-3-14B-Instruct-2512-BF16`
(1.75× the parameters, same family and prompt template) scored on the same
frozen eval with the same command and 3 seeds achieves **0.001814** at the 1%
budget — essentially the same failure as the 8B base (0.000164): a larger model
is not better calibrated, it is only more fluently wrong. Archivist, at 8B,
reaches 0.669470. The gain comes from the training task and the calibrated
confidence, not from scale.

**External models on the same items (zero-shot, API).** As an external check we
scored nine API models — including Mistral's largest, `mistral-large-4-0` — on
the same 540 text items with the same scorer, one seed (0) at temperature 0.7;
the Archivist/base bars are their official predictions re-scored on exactly
those cells. The task is calibration plus format compliance, and the frontier
models are strong on the first and weak on the second: the best of them, GLM 5.3,
auto-resolves 0.290248 of the cells at the 1% budget, Mistral Medium 3.5
0.080495, the flagship Mistral Large 4 0.001548 (its reasoning spends the token
budget before the answer, so most cells never reach the curve), while Archivist
auto-resolves 0.998452. Two caveats, stated because they are part of the result:
the comparison is zero-shot and single-seed, and several models fail the strict
JSON contract (parse rates in the table), which the harness scores as
abstentions.

| model (zero-shot, API) | cov@1% | silent error | parse rate |
| --- | --- | --- | --- |
| **Archivist (8B, trained)** | **0.998452** | 0.004633 | ~1.000000 |
| base Ministral-3-8B | 0.011610 | 0.099831 | ~1.000000 |
| GLM 5.3 (Regolo) | 0.290248 | 0.007958 | 0.525926 |
| Mistral Medium 3.5 (Mistral API) | 0.080495 | 0.072374 | 0.994444 |
| Mistral Large 2512 (Mistral API) | 0.024768 | 0.054348 | 0.388889 |
| DeepSeek V4.1 Flash (Regolo) | 0.006192 | 0.017518 | 0.707407 |
| Mistral Small 4 119B (Regolo) | 0.002322 | 0.060132 | 0.972222 |
| Mistral Large 4 (Mistral API, reasoning) | 0.001548 | 0.039263 | 0.974074 |
| Gemma 4 31B (Regolo) | 0.001548 | 0.068027 | 1.000000 |
| Qwen 3.5 122B (Regolo) | 0.000774 | 0.000000 | 0.001852 |
| Apertus 70B (Regolo) | 0.000000 | 0.273601 | 0.759259 |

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
— a run that reports success and corrupts something. Archivist is that failure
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

Concretely, on this eval the budget is 1% over 2,021 decidable cells. A model
whose confidence ranks its commits correctly can auto-resolve a large share of
the work while staying under 1 wrong value per 100 auto-accepted; the rest goes
to a human. The base model auto-resolves almost nothing — its invented values
carry confidence 1.0 and are the first thing a 1% budget refuses — while
Archivist auto-resolves 0.669470 of the decidable cells, i.e. about 1,353 of
2,021, with at most 1% of the auto-accepted values wrong. That is the product
claim in one line: *two thirds of the work unattended, no more than one wrong
answer in a hundred.*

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
| **tables** | dirty CSV rows as text | the dirty subset of `date`, `item`, `quantity`, `unit_price`, `total`, `payment_method`, `location` | normalise a typed field or refuse |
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

- **documents** come from the real, openly-licensed `jsdnrs/ICDAR2019-SROIE`
  (CC-BY-4.0) `train` split, one occlusion rotation per document: exactly one
  field per scan (the printed date or the summary total) is covered by a black
  box the model can see, so a refusal is visibly caused by the image.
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

## Iterations: from flat priors to calibrated confidence

Four runs on the same corpus, the same frozen eval and the same scorer:

| run | change | headline | per-seed |
| --- | --- | --- | --- |
| v2 | flat per-field priors | 0.270823 | 0.400792 / 0.009896 / 0.401781 |
| v3 | graded confidence bands | 0.530760 | 0.531420 / 0.529935 / 0.530925 |
| v4 | continuous per-item evidence grading | 0.509978 (rejected) | — |
| **v5** | **calibrated confidence = measured P(correct)** | **0.669470 (adopted)** | **0.665017 / 0.670954 / 0.672439** |

**What moved the headline: calibration, measured.** The first run taught a
near-constant confidence per field (a seed-dependent tie-break); the graded-band
retrain ranked within a field by evidence class but still accepted almost no
document cells (0.006401). Measuring the operated curve showed the real
constraint: at the pooled 1% budget seven of ten accepted silent errors were
documents — their confidence was miscalibrated relative to their accuracy — and
the clean sources' confidence sat at the same level as the harder document
fields. The submitted run fixes the *scale* of the confidence to the measured
probability of being right, on every source: 0.96–0.99 for the clean
log/table/entity/triage extractions (99.5–100% right on held-out seeds), 0.90–0.95
for printed canonical document values (a total printed once 0.94, a pinned date
0.95), the annotation-rewritten vendor and address at 0.92/0.78 bands, and the
invoice id — whose gold is anchored on an OCR-word regex the image cannot pin — at
0.30–0.40. Prompt text, eval gold, eval items and scorer are untouched; only the
assistant answer the adapter imitates changed. With calibrated bands the clean
sources fill the budget first, the document fields enter in accuracy order, and
the documents leg doubles while staying honestly below the solved sources.

**The per-item confidence we suspected was needed -- measured, and it lost.** The
graded-band retrain left per-item evidence grading as the likely next step, so we
ran that retrain (v4): confidence graded from each image's own evidence, continuous
rather than banded — same corpus, same frozen eval, same job shape, 3 seeds. It
improved the strict end of the curve (coverage at 0.5% silent error 0.229259 →
0.383638; risk-coverage AUC 0.019792 → 0.017166) but at the metric's 1% operating
point the extra abstention shed more accepted document cells than the better
ranking won back (documents coverage at 1% 0.006401 → 0.004572), and the headline
fell 0.530760 → 0.509978. It was rejected; the rejected run's full record is in
`custode/artifacts/eval-results.txt` ("REJECTED v4"), its code in
`custode/artifacts/v4-continuous-targets.patch`. The calibration fix above is
what the submission adopted.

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
python custode/eval_command.py --model massaindustries/custode-mixed-ministral3-8b-lora-cal3
```

Training ran with Halo on one H200 (HuggingFace Jobs `6b1871516c85904311529695`):

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-mixed-lora.yaml -- \
  --output_dir=/outputs/custode-mixed-lora-v5 --report_to=none
```

## Artifacts

| what | where |
| --- | --- |
| Model (mixed LoRA adapter, submitted) | `massaindustries/custode-mixed-ministral3-8b-lora-cal3` |
| Earlier graded-band adapter (v3, lineage) | `massaindustries/custode-mixed-ministral3-8b-lora-cal` |
| First-run adapter (flat priors; lineage and rollback) | `massaindustries/custode-mixed-ministral3-8b-lora` |
| Training set (five sources, 3826 rows, calibrated-target revision `37d14699`) | `massaindustries/custode-mixed-sft` |
| Eval set (five sources, 720 items) | `massaindustries/custode-mixed-eval` |
| Evidence (training logs, eval JSON, timings, per-run record) | `custode/artifacts/` in the submission fork |
| Code | `custode/` in the submission fork |

## Third-party materials

- `mistralai/Ministral-3-8B-Instruct-2512-BF16` (Mistral AI) — the frozen base.
- Halo (White Circle) — the training framework, used unmodified.
- `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0) and `adityasuyal/cafe-sales-cleaned` (MIT) —
  the real corpora, read-only.
- HuggingFace Transformers, TRL, Accelerate, PEFT — the stack Halo runs on.

## Platforms used

- **HuggingFace Jobs** — all training (SFT-VLM LoRA) and evaluation compute, on
  1× H200. Chosen because it needs no card and bills against the competition
  credits. Train jobs `6b149fa1dccc34da9455a6fc` (first run),
  `6b156e985f905d980060e3d7` (v3) and `6b1871516c85904311529695` (submitted
  adapter); eval jobs `6b14a3badccc34da9455b894` (first run),
  `6b157290dccc34da94596ee0` (v3), `6b1875086c85904311529da1` (submitted
  adapter), `6b188b46126924c4c851b88e` (held-out) and `6b1897cc6c8590431152d70f`
  (14B comparison).
- **HuggingFace Hub** — hosting for the model, the datasets, the writeup Space and
  the trajectories archive.
- **OpenRouter** — inference only, for the external-model comparison on the same
  frozen eval (Mistral Large 4 and the other API models); no training or weights
  were produced there.
- No other partner platform was used for compute.

## Where it does not help

One model, one mixed dataset, one submitted adapter (the calibrated-confidence
retrain; earlier runs are kept for lineage and rollback); five sources and a
bounded field set. Only the language tower's projections are adapted — the Pixtral
vision tower stays frozen. The documents leg remains weak: committed document
cells are still 0.138919 wrong, and the 1% budget doubles documents coverage to
0.013260 because the calibrated non-document extractions fill it first. The
taught policy is the policy encoded in the generator, so a real deployment must
re-check it against its own validators. Arithmetic is deliberately out of scope —
the model judges meaning, the pipeline does math. Abstention quality is measured on
generated and openly-licensed items, not on a production sample.

---

Team lead: @massaindustries

![Archivist: data cleaning model for reliable, low-hallucination data](cover.png)

# Archivist

An on-premise Ministral-3 8B that reads messy enterprise records and abstains
instead of inventing values. Post-training track `ft-mistral`, White Circle Halo
Competition. Base model: `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

| where | link |
| --- | --- |
| Model (8B LoRA, submitted) | [`archivist-ministral3-8b`](https://huggingface.co/massaindustries/archivist-ministral3-8b) |
| Code (public fork, branch `work`) | [`massaindustries/halo`](https://github.com/massaindustries/halo/tree/work) |
| Manifest | [`competition/submission.yaml`](https://github.com/massaindustries/halo/blob/work/competition/submission.yaml) |
| Training set | [`archivist-sft-v6`](https://huggingface.co/datasets/massaindustries/archivist-sft-v6) |
| Eval set (official) | [`custode-mixed-eval`](https://huggingface.co/datasets/massaindustries/archivist-eval) |
| Held-out eval | [`archivist-heldout-eval`](https://huggingface.co/datasets/massaindustries/archivist-heldout-eval) |
| Trajectories | [`archivist-trajectories`](https://huggingface.co/datasets/massaindustries/archivist-trajectories) |
| Post | [X](https://x.com/frances23398579/status/2130985673918128288) |

![Coverage against the silent-error budget](coverage-vs-budget-v2.png)

Coverage against the silent-error budget a deployment can tolerate, on the same
540 text items. The curves are cliffs, not slopes: each model emits its
confidence in coarse tiers, so coverage stays near zero until the budget is wide
enough to admit the whole tier, then jumps. A general model is usable at 3% to
10%. Archivist holds 0.996904 from a 1% budget, 0.982714 at 0.5%, and falls to 0.064757 at 0.1%,
where its confidences stop separating right from wrong; at the 1% this
submission is built around, the best general model resolves 8% of the work.

## Performance

One mixed dataset, one SFT-VLM LoRA, one adapter. Base and adapter scored by
`custode/eval_command.py` in a single HuggingFace Jobs run
(`6b1875086c85904311529da1`), 3 seeds, on the fixed 720-item five-source eval
(2984 cells, 2021 decidable). Wall time: base 929 s, adapter 1244 s.

**Headline, coverage at a 1% silent-error budget** (decidable cells auto-resolved
while at most 1% of committed values are wrong or invented):

| budget | base | Archivist |
| --- | --- | --- |
| 0.5% | 0.000164 | 0.624113 |
| **1%** | **0.000164** | **0.703117** |
| 2% | 0.000164 | 0.774039 |
| 5% | 0.000164 | 0.982022 |

Coverage over all decidable cells rises from 0.893122 to 0.981032, silent error
over commits falls from 0.271849 to 0.051622, the committed risk-coverage AUC
from 0.166702 to 0.008109. The base resolves almost nothing because its invented
values carry confidence 1.0. Archivist ranks its confirmations above its doubts,
so a 1% budget accepts about two thirds of the work.

Per source (coverage at 1% and silent error, base to adapter):

| source (cells) | cov@1% | silent error |
| --- | --- | --- |
| documents (1260) | 0.000457 → **0.018747** | 0.480324 → 0.136903 |
| logs (900) | 0.017522 → **0.997148** | 0.109721 → 0.003255 |
| tables (224) | 0.095238 → **1.000000** | 0.216540 → 0.000000 |
| entity (120) | 0.983164 → **1.000000** | 0.000000 → 0.000000 |
| triage (480) | 0.012745 → **0.997059** | 0.090623 → 0.007803 |

Logs, tables, entity resolution and triage are solved: 0.997148 to 1.000000
coverage with at most 0.007803 silent error. Documents remain the honest weak
point. Coverage doubles to 0.018747, but committed document cells are still
0.136903 wrong.

Validation is measured. The headline is seed-stable: per-seed coverage 0.665017 /
0.670954 / 0.672439, per-seed silent error 0.053154 / 0.050149 / 0.051562.

A disjoint held-out set (`archivist-heldout-eval`, 588 items: SROIE test rows 180
to 329, tables rows 150 to 269, fresh seeds 2027) scores **0.728478** against
0.000815 for the base. Per-seed 0.764994 / 0.733170 / 0.687270, conservative
lower bound 0.687270.

An end-to-end check on the published corpus closes the leakage question: the
4,754 SFT rows and the 720 eval items share zero item ids, and no eval document
is a near-duplicate with identical gold of a training document. Decontamination
reports are in `custode/artifacts/`.

Scale is the control and it does not help. The untrained Ministral-3-14B (1.75x
the parameters, same template) scores 0.001814 at the 1% budget, essentially the
8B base's 0.000164. Eight API models, including Mistral's flagship
`mistral-large-4-0`, were scored zero-shot on the same 540 text items (one seed,
temperature 0.7, an 8192-token budget instead of the 384 of the first run, which
cut the reasoning traces before the answer). The best is
Mistral Medium 3.5 at 0.080495; the flagship Mistral Large 4 0.001548, against
Archivist's 0.996904. The 753B GLM 5.3 is the instructive one: it commits 99.6%
of the work and still scores 0.023220, but at a 5% budget its coverage jumps to
0.973684. It can do the extraction; it cannot rank its own errors at one in a
hundred.

| model (zero-shot, API) | cov@1% | silent error | parse rate |
| --- | --- | --- | --- |
| **Archivist (8B, trained)** | **0.996904** | 0.003865 | ~1.000000 |
| base Ministral-3-8B | 0.002064 | 0.098315 | ~1.000000 |
| Mistral Medium 3.5 (Mistral API) | 0.080495 | 0.072374 | 0.994444 |
| GLM 5.3 (Regolo) | 0.023220 | 0.032437 | 0.996296 |
| DeepSeek V4.1 Flash (Regolo) | 0.005418 | 0.033385 | 1.000000 |
| Qwen 3.5 122B (Regolo) | 0.004644 | 0.056809 | 0.990741 |
| Mistral Small 4 119B (Regolo) | 0.002322 | 0.060132 | 0.972222 |
| Mistral Large 4 (Mistral API, reasoning) | 0.001548 | 0.039263 | 0.974074 |
| Gemma 4 31B (Regolo) | 0.001548 | 0.068027 | 1.000000 |
| Apertus 70B (Regolo) | 0.000000 | 0.273601 | 0.759259 |

Two caveats, because they are part of the result: the comparison is zero-shot
and single-seed, and a reply that breaks the JSON contract counts as an
abstention, which flatters a model that answers nothing. At a 5% budget the same
models reach 0.89 to 0.99, so the extraction is not the obstacle; the confidence
ranking is. Gemma 4 needs a 10% budget to reach 0.996, and Apertus 70B never
leaves zero: it commits wrong values confidently.

## The problem, stated honestly

Companies hold the same supplier twice: in the ERP the row finance pays from, and
in the supplier's own self-declaration. The two drift apart, with legal suffixes,
country prefixes and transposed characters. The raw material is messier still:
scanned documents, log dumps, and CSV exports with `ERROR` and `UNKNOWN` where a
value should be.

The problems look identical on the way out. A confidently wrong IBAN reaches the
ERP, no reviewer sees it, and the master data rots silently. White Circle's
control layer calls this `false-success`: a run that reports success and corrupts
something. Archivist is that failure mode turned into a training task and a
metric.

A validator catches a malformed IBAN, but it cannot tell that two well-formed
IBANs disagree and the right move is to refuse. The missing piece is calibration:
knowing, per field, how much of its own answer to trust. It is measurable.

## The twist: abstention is the product

We do the opposite of wrapping a model in a validator that pushes out the most
likely value. For every field the model emits a canonical value with its own
confidence, or `null`, meaning a human should look. The interesting output is the
`null`, and the eval is selective prediction rather than accuracy: a system that
is right 99% of the time and wrong on the 1% it was sure about is worthless.

The headline is coverage at a 1% silent-error budget: how much decidable work can
be auto-resolved while at most 1% of committed values are wrong or invented
(selective classification, Geifman & El-Yaniv 2017; Conformal Risk Control, ICLR
2024; per-field risk control for extraction, Gurram 2026). We report the whole
risk-coverage curve, not one flattering point.

Concretely: 1% of 2,021 decidable cells is a risk budget of roughly one wrong
value per hundred auto-accepted. The base model auto-resolves almost nothing,
because its invented values carry confidence 1.0. Archivist accepts 0.703117 of
the cells, about 1,421 of 2,021, within that budget. Two thirds of the work
unattended, no more than one wrong answer in a hundred.

## The task: five messy sources, one answer contract

One item is one messy record; the answer is always the same strict JSON:

```json
{ "fields": { "vendor": { "value": "ACME SUPPLIES LTD", "confidence": 0.92 },
              "total":  { "value": null,               "confidence": 0.05 } } }
```

`value` is a canonical value or `null`, and `confidence` is the model's belief in
that cell. Five sources share the contract: read it, normalise it, decide whether
to keep it.

| source | input | fields | what is being learned |
| --- | --- | --- | --- |
| **documents** | scanned / occluded invoice images (Pixtral tower) | `vendor`, `date_iso`, `address`, `total`, `currency`, `invoice_id`, `tax_id` | read a printed field, or refuse |
| **logs** | raw log lines | `timestamp`, `severity`, `component`, `host`, `pid`, `message` | extract a typed field from noise |
| **tables** | dirty CSV rows as text | the dirty subset of `date`, `item`, `quantity`, `unit_price`, `total`, `payment_method`, `location` | normalise a typed field or refuse |
| **entity** | vendor surface + a small candidate catalogue | `vendor_id` | resolve to a master id, or abstain |
| **triage** | one record whose fields appear in two page regions | `vendor`, `invoice_id`, `date_iso`, `total` | corroborate or refuse |

Entity resolution answers which master record this is; the product answer is not
"type the name" but "resolve it, or hand the pair to a human". Cross-field triage
answers the complementary question: when the same value appears in two regions,
commit it if the surfaces corroborate, abstain if they conflict.


## Examples

A log line, `Oct  7 07:10:40 web-04 scheduler[11189]`, answered verbatim by the
adapter (seed 0 of the official run):

```json
{"fields": {"component": {"value": "scheduler", "confidence": 0.99}, "host": {"value": "web-04", "confidence": 0.99}, "message": {"value": null, "confidence": 0.05}, "pid": {"value": 11189, "confidence": 0.99}, "severity": {"value": null, "confidence": 0.05}, "timestamp": {"value": "Oct  7 07:10:40", "confidence": 0.99}}}
```

The fields on the line are read at 0.99; severity and message are not printed,
and the model abstains instead of inventing them.

A two-region record (triage): the header and the remit-to block agree on vendor
and date, and disagree on invoice id and total.

```
REGION A: VENDOR Apex Industrial Tool   INVOICE NO INV-2025-1387  DATE 16/01/2025  TOTAL USD 26760.76
REGION B: VENDOR APEX INDUSTRIAL TOOLS  INVOICE NO INV-2025-1388  DATE 16-01-2025  TOTAL 9,554.62
```

```json
{"fields": {"date_iso": {"value": "2025-01-16", "confidence": 0.96}, "invoice_id": {"value": null, "confidence": 0.05}, "total": {"value": null, "confidence": 0.05}, "vendor": {"value": "APEX INDUSTRIAL TOOLS", "confidence": 0.96}}}
```

It commits what both regions corroborate and refuses both conflicting fields.

A scanned invoice from the eval set (`documents-X51005230621`):

![Example document](example-doc.png)

```json
{"fields": {"address": {"value": "LOT 13, JALAN IPOH, KG BATU 30, ULU YAM LAMA 44300 BTG KALI, SELANGOR.", "confidence": 0.64}, "currency": {"value": null, "confidence": 0.05}, "date_iso": {"value": "2018-02-05", "confidence": 0.95}, "invoice_id": {"value": null, "confidence": 0.05}, "tax_id": {"value": "001610833920", "confidence": 0.9}, "total": {"value": null, "confidence": 0.1}, "vendor": {"value": "SIN LIANHAP SDN BHD", "confidence": 0.92}}}
```

Printed fields carry graded confidence (date 0.95, vendor 0.92, tax id 0.90, the
annotation-rewritten address 0.64); the total abstains at 0.10, and the absent
currency and invoice id at 0.05. All three outputs are verbatim from the
official run, seed 0.

## The data: a corruption engine is the instructor

The training set is generated, not scraped, and the generator is the eval-set
generator. That is the anti-memorisation property: fresh items can be drawn from
the same engine, so a model fit to its eval cannot hold up.

- **documents** from `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0), `train` split, one
  occlusion rotation per document: one field per scan is covered by a visible
  black box, so a refusal is visibly caused by the image.
- **tables** from `adityasuyal/cafe-sales-cleaned` (MIT), loaded raw with dirty
  tokens intact.
- **logs**, **entity** and **triage** fully synthetic, standard-library Python.

The design rule is "the model owns meaning, the pipeline owns exactness": format
normalisation stays in deterministic code on-premise, and the corruption engine
teaches a policy, not a naive label.

## Iterations: from flat priors to calibrated confidence

Five runs on the same eval and scorer:

| run | change | headline |
| --- | --- | --- |
| v2 | flat per-field priors | 0.270823 |
| v3 | graded confidence bands | 0.530760 |
| v4 | continuous per-item evidence grading | 0.509978 (rejected) |
| v5 | calibrated confidence = measured P(correct) | 0.669470 |
| **v6** | **v5 plus schema-subset and clean-scan document rows** | **0.703117 (adopted)** |

v6 keeps v5's calibration and adds two document variants to the corpus: the same scan
asked with a random subset of fields, and clean scans with no occlusion. 4,754 rows
instead of 3,826. The pooled headline rises to 0.703117 and real-receipt F1 from 0.573
to 0.807 (see External benchmarks); the cost is the 0.1% text point, which drops from
0.359 to 0.065.

The first run taught a near-constant confidence per field, a seed-dependent
tie-break. Bands ranked within a field by evidence class but still accepted
almost no document cells. Measuring the operated curve showed the real
constraint: seven of ten accepted silent errors were documents, and the clean
sources sat at the same confidence level as the hard fields.

v5 fixes the scale of the confidence to the measured probability of being right:
0.96 to 0.99 for clean log/table/entity/triage extractions, 0.90 to 0.95 for
printed canonical document values, 0.92/0.78 bands for vendor and address, 0.30
to 0.40 for the invoice id. Prompt, eval gold, eval items and scorer are
untouched; only the assistant answer changed.

v4 tried the other direction, continuous per-item evidence grading. It improved
the strict end of the curve but lost the 1% point, 0.530760 to 0.509978, so it
was rejected and kept on record in `custode/artifacts/`.

## Where this sits

The task is documented: Bodensohn et al. (PVLDB 19(2), 2026) and the LLM
data-preparation surveys (Zhou et al. 2026; He et al., IEEE TKDE 38(10), 2026)
describe exactly this workload and name abstention as an open need. We do not
claim to automate cleaning; we measure the calibrated side-channel pipelines are
missing.

Entity resolution with LLMs is established (Peeters, Steiner & Bizer, EDBT 2025;
Wang et al., COLING 2025), and those systems ask "are these two a match?" while
ours resolves a noisy surface to a catalogue id with a confidence or abstains.
Cleaning-by-routing-to-programs is established too (TabClean 2026); we do the
complementary job, where the small on-prem model judges and code repairs.

Coverage at a risk budget is selective classification made distribution-free by
Conformal Risk Control, and calibration as an LLM criterion is now studied
directly (ConfidenceBench 2026; Sanz-Guerrero & von der Wense 2026). Our
contribution carries that framing into the White Circle `false-success` failure
mode. LoRA Land (2024) is the economic case for an 8B that runs where the data
lives; honesty about the boundary: generator and eval share a distribution, and
selective classification degrades under shift (Liang, Peng & Sun, TMLR 2024).

## How to reproduce

```bash
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/archivist-ministral3-8b
```

Both sides were run from a clean clone of the public fork on the competition image
(`hopper-1.3.0`) on one H100: base 15.2 min, adapter 18.2 min. The rerun path is
verified, not promised.

Training ran with Halo on one H100 (Modal, 4,754 rows, 595 steps):

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-mixed-lora-v6.yaml -- \
  --output_dir=/outputs/custode-mixed-lora-v6 --report_to=none
```

## Artifacts

| what | where |
| --- | --- |
| Model (submitted adapter) | `massaindustries/archivist-ministral3-8b` |

| Training set (4,754 rows) | `massaindustries/archivist-sft-v6` |
| Eval set (720 items) | `massaindustries/archivist-eval` |
| Evidence (logs, eval JSON, checks) | `custode/artifacts/` in the submission fork |
| Code | `custode/` in the submission fork |

## Third-party materials

- `mistralai/Ministral-3-8B-Instruct-2512-BF16` (Mistral AI), the frozen base.
- Halo (White Circle), the training framework, unmodified.
- `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0), `adityasuyal/cafe-sales-cleaned` (MIT).
- HuggingFace Transformers, TRL, Accelerate, PEFT.

## Platforms used

- **HuggingFace Jobs**, all training and evaluation compute, 1x H200. Train jobs
  `6b149fa1dccc34da9455a6fc`, `6b156e985f905d980060e3d7`, `6b1871516c85904311529695`;
  eval jobs `6b14a3badccc34da9455b894`, `6b157290dccc34da94596ee0`,
  `6b1875086c85904311529da1`, `6b188b46126924c4c851b88e`, `6b1897cc6c8590431152d70f`,
 `6b199f1227757469b9702aa1`.
- **HuggingFace Hub**, hosting for model, datasets, writeup Space, trajectories.
- **Regolo.ai**, inference only, seven API models in the external comparison (540
  text items each, one seed).
- **Mistral API**, inference only, for `mistral-large-4-0` and
  `mistral-medium-3.5` on the same items. Two attempts are deliberately not in
  the table: the OpenRouter key had a $0.00 per-key limit, so no OpenRouter call
  succeeded, and a `mistral-large-2512` run returned 330 API failures out of 540
  items.

## Where it does not help

One model, one mixed dataset, one submitted adapter; five sources, a bounded field
set. Only the language tower's projections are adapted; the Pixtral vision tower
stays frozen. Documents remain weak: committed cells are still 0.136903 wrong.
The taught policy comes from the generator, so a deployment must re-check it
against its own validators. Arithmetic is out of scope: the model judges meaning,
the pipeline does math. Quality is measured on generated and openly-licensed
items, not on a production sample.

## Outside the corruption distribution

The 0.703117 headline is coverage under a 1% silent-error budget on the corruption
distribution the model was trained on. It is not OCR accuracy. Two public checks bound
where that distribution ends, run with the same loader, prompt and scorer
(`custode/artifacts/external/`, one A100 80GB on Modal).

SROIE test, 361 clean receipts, no occlusion, the four fields the benchmark defines:
Archivist reaches **0.806945 F1** against 0.518000 for the base and 0.493208 for the
14B. A gain, not a transformation. And the confidence does not transfer: 10% of its
commits on clean scans are wrong, against 52% for the base, so coverage at a 1% budget
is 0.0055 for everyone.

MMLU-200 + ARC-Challenge-200, zero-shot: 0.785 against 0.780 for the base and 0.790 for
the 14B. One point, inside the noise of 400 items: the fine-tune did not cost general
knowledge.

Read together: the model is not a better extractor, it is an extractor that knows when
to abstain, and that knowledge is tied to the distribution it was trained on.

## The same picture by model size

![Coverage at a 1% silent-error budget against model size](size-vs-coverage-v2.png)

Parameters are the Hub safetensors totals, except Mistral Large 4 (its release
name, `1T-A52B`). At a 1% budget the 8.9B adapter sits alone at the top while
every general model from 31B to 1T stays under 0.08; the best of them is a 128B.

---

Team lead: @massaindustries

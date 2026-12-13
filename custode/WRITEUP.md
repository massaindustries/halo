![Archivist: data cleaning model for reliable, low-hallucination data](cover.png)

# Archivist

An on-premise Ministral-3 8B that reads messy enterprise records and abstains
instead of inventing values. Post-training track `ft-mistral`, White Circle Halo
Competition. Base model: `mistralai/Ministral-3-8B-Instruct-2512-BF16`.

| where | link |
| --- | --- |
| Model (8B LoRA, v8) | [`archivist-ministral3-8b-v8`](https://huggingface.co/massaindustries/archivist-ministral3-8b-v8) |
| Training set | [`archivist-sft-v8`](https://huggingface.co/datasets/massaindustries/archivist-sft-v8) |
| Supplier eval (720 items) | [`archivist-eval`](https://huggingface.co/datasets/massaindustries/archivist-eval) |
| Held-out eval (588 items) | [`archivist-heldout-eval`](https://huggingface.co/datasets/massaindustries/archivist-heldout-eval) |
| Benchmark: supply chain | [`SupplyBench-V1`](https://huggingface.co/datasets/massaindustries/SupplyBench-V1) |
| Benchmark: manufacturing | [`SteelBench-V1`](https://huggingface.co/datasets/massaindustries/SteelBench-V1) |
| Benchmark: medical | [`MedBench-V1`](https://huggingface.co/datasets/massaindustries/MedBench-V1) |
| Code (public fork, branch `work`) | [`massaindustries/halo`](https://github.com/massaindustries/halo/tree/work) |
| Manifest | [`competition/submission.yaml`](https://github.com/massaindustries/halo/blob/work/competition/submission.yaml) |
| Trajectories | [`archivist-trajectories`](https://huggingface.co/datasets/massaindustries/archivist-trajectories) |
| Post | [X](https://x.com/frances23398579/status/2132080047238578546) |

## Benchmarks

We did not borrow a benchmark. The supplier eval is the product, not the hard case:
five short surfaces, one schema, one corruption engine. To find where the adapter
stops we built three held-out benchmarks for enterprise documents, one per domain.
Each is 300 cases, six queues of fifty, with one frozen schema per queue, a gold
value per field and the substring of the document it came from, a written trap, and a
mechanical gate that refuses a case unless its word count, its two tables, its
appendix rule and every gold source string check out. The documents are synthetic and
anchored to public standards; the parties, codes and values are generated. All three
are public under CC BY 4.0, and none of their queues is a training queue.

The mix inside a corpus is deliberate. In the two enterprise benchmarks: **108 clean**
cases (36%), **108 with a real fault** (36%), **60 controlled stress** (20%) and
**24 compound** (8%). Clean cases exist so a model that always abstains scores zero;
the faults exist so a model that always commits scores zero. MedBench was built
earlier with a different balance (128 clean, 96 fault, 42 controlled, 34 compound), and its own card says that makes its aggregate optimistic; the number is printed
anyway.

Every benchmark is scored twice: `cov@1%` (how much of the decidable work is
auto-resolved while at most 1% of commits are wrong) and *all fields right* (how many
cases come out correct with no review). MedBench is scored as case-level `STP@1%`,
because in a clinical packet one wrong cell sends the document to a human anyway.

### [SupplyBench-V1](https://huggingface.co/datasets/massaindustries/SupplyBench-V1): logistics and supply chain

![SupplyBench-V1](bench-supply.png)

Six queues: freight **booking** confirmation, **ASN** (advance ship notice), **bill of
lading**, **warehouse** goods receipt, **customs** declaration, **proof of delivery**.
Every field is read from a document laid out like the real thing: container numbers,
HS codes, incoterms, weights in the unit the document chose.

The traps are the ones that break a straight extraction: a **superseded revision** that
governs over the one printed in the header, **two sources that disagree** on the same
field, a **page missing** from the packet, a **duplicated copy** with a different
total, an **adjacent digit** in an amount, an **ambiguous unit**, an **illegible
stamp**, a **lookalike part code**. The 300 cases carry them in the mix above: 24
superseded, 24 conflicting, 24 missing-page, 18 adjacent-digit, 18 ambiguous-unit, 18
duplicate, 12 illegible, 12 lookalike, 24 compound.

| model | `cov@1%` | all fields right |
| --- | --- | --- |
| **Archivist v8** | 0.610 | 0.770 |
| base Ministral-3-8B | 0.281 | 0.653 |
| best API, DeepSeek V4.1 Flash | **0.685** | **0.780** |

![SupplyBench-V1: risk-coverage curve and coverage at 1% against model size](pair-logistics.png)

### [SteelBench-V1](https://huggingface.co/datasets/massaindustries/SteelBench-V1): manufacturing

![SteelBench-V1](bench-steel.png)

Six queues: **purchase order**, **bill of materials** with effectivity, **work order
and routing**, **inspection report**, **heat and lot traceability**, **export
shipment**. The fields are the ones a planner argues about: revision, `qty_per_assembly`,
`material_grade`, `finish`, `effectivity_date`, `tolerance_mm`, `heat_number`,
`hs_code`.

Traps: a revision that takes effect on a date the table states, a wrong or lookalike
part number, a tolerance that switches unit between the drawing and the report, an
illegible stamp on the revision box, a certificate that covers a different heat. Same
mix as SupplyBench: 108 clean, 108 real fault, 60 controlled, 24 compound.

| model | `cov@1%` | all fields right |
| --- | --- | --- |
| **Archivist v8** | 0.591 | 0.807 |
| base Ministral-3-8B | 0.144 | 0.680 |
| best API, Qwen 3.8 27B | **0.821** | **0.820** |

![SteelBench-V1: risk-coverage curve and coverage at 1% against model size](pair-manufacturing.png)

### [MedBench-V1](https://huggingface.co/datasets/massaindustries/MedBench-V1): medical documents

![MedBench-V1](bench-med.png)

Six queues: **inbound intake**, **discharge medication reconciliation**, **critical
laboratory results**, **pharmacovigilance intake** (ICSR), **trial eligibility**,
**prior authorisation**. It is built from public sources: openFDA reaction terms,
RxNorm, ICD-10 and HCPCS II, LOINC, published trial criteria, the critical-value
policies of seven laboratories, and it shares no text with the corpus: the gate
rejects a case that shares 25 eight-grams with a published case.

This is the benchmark built to fail the method, and it does. A clinical packet asks
for counting and comparing (a creatinine clearance, a neutrophil count against a
threshold, a missing page), not for reading a printed field, and a confidence tier
cannot fix a wrong count.

| model | `STP@1%` | fully correct cases |
| --- | --- | --- |
| **Archivist v8** | 0.061 | 0.679 |
| base Ministral-3-8B | 0.058 | 0.599 |
| best API, DeepSeek V4.1 Flash | **0.223** | **0.833** |

![MedBench-V1: risk-coverage curve and case STP at 1% against model size](pair-critical.png)

## What the general models do

The same 900 cases, six general models called zero-shot through an
OpenAI-compatible endpoint, one seed, the same chat messages and the same scorer. A
reply that breaks the JSON contract counts as an abstention; parse rate is 0.86 to
1.00.

| model | SupplyBench `cov@1%` | SteelBench `cov@1%` | MedBench `STP@1%` |
| --- | --- | --- | --- |
| **Archivist v8 (8.9B, trained)** | 0.610 | 0.591 | 0.061 |
| base Ministral-3-8B | 0.281 | 0.144 | 0.058 |
| DeepSeek V4.1 Flash (763B) | **0.685** | 0.667 | **0.223** |
| Qwen 3.8 27B | 0.635 | **0.821** | 0.140 |
| Gemma 4 31B | 0.679 | 0.682 | 0.127 |
| Qwen 3.5 122B | 0.557 | 0.555 | 0.047 |
| Qwen 3.5 9B | 0.418 | 0.510 | 0.150 |
| GPT-OSS 20B | 0.336 | 0.442 | 0.097 |

Read it plainly: the adapter beats its base by 2.2x on SupplyBench and 4.1x on
SteelBench, and **it does not beat the frontier API models on these three
benchmarks**. Two of them lead it on every domain. The reason is not extraction quality: all-fields-right is 0.74 to 0.87 for the API models against 0.77 and 0.81
for the adapter. It is calibration. v8 writes four confidence tiers and 82% of its
committed cells sit in one of them (0.97), where 1.6% are wrong: a 1% budget cannot
admit that tier whole. DeepSeek V4.1 Flash splits its commits over 26 values, so it
can cut above its own errors.

A deployment threshold cannot order two cells that carry the same stated
confidence, so the honest version of the metric accepts a tier whole. Under that
rule the adapter's two benchmark numbers become 0.437 and 0.431 and the frontier
models keep their lead (DeepSeek 0.650 / 0.652, Qwen 3.8 27B 0.621 / 0.818, Gemma
4 31B 0.491 / 0.500 on Supply and Steel). On the supplier eval the same rule takes
v8 from 0.668 to 0.650, so that headline is not an artefact of the ordering.

On the supplier eval's 540 terse text items the picture inverts: the general models
measured there resolve at most 0.08 at the 1% budget (best: Mistral Medium 3.5;
DeepSeek V4.1 Flash 0.005), because there they commit a wrong token with full
confidence on nearly every item. Long, well-laid-out documents are where a
frontier model's confidence means something; a log line or a dirty CSV row is where
it does not.

What this costs the submission and what it does not: the adapter is not state of the
art, and this writeup does not claim it. What it is: an 8.9B LoRA that runs on one
GPU, on-premise, that beats the model it ships with by more than 2x and that keeps a
usable abstention policy on the corpus it was trained for.

## The product task

The supplier task is what the system runs in production: one messy record, five
possible sources, the same strict JSON. 720 items, 2,984 cells, 2,021 decidable,
three seeds.

| budget | base | **Archivist v8** |
| --- | --- | --- |
| 0.5% | 0.000330 | 0.635164 |
| **1%** | **0.000330** | **0.657760** |
| 2% | 0.000330 | 0.789378 |
| 5% | 0.000330 | 0.980868 |

The base resolves almost nothing at any budget, because its invented values carry
confidence 1.0: there is no tier it is willing to call doubtful. Archivist ranks its
confirmations above its doubts, so a 1% budget accepts two thirds of the work.
Silent error over commits is 0.046201, committed risk-coverage AUC 0.009036 against
0.159445 for the base.

Per source, coverage at 1% and silent error, base to adapter:

| source (cells) | cov@1% | silent error |
| --- | --- | --- |
| documents (1260) | 0.000914 → **0.010059** | 0.476185 → 0.123750 |
| logs (900) | 0.012225 → **0.995925** | 0.113574 → 0.004075 |
| tables (224) | 0.895238 → **1.000000** | 0.000000 → 0.000000 |
| entity (120) | 0.979798 → **1.000000** | 0.006838 → 0.000000 |
| triage (480) | 0.013725 → **0.997059** | 0.087610 → 0.002935 |

Logs, tables, entity resolution and triage are effectively solved. Documents remain
the weak leg: coverage rises to 0.010059 and one committed document cell in eight is
still wrong.

Per-seed coverage at the 1% budget is 0.681841 / 0.648689 / 0.642751 and per-seed
silent error 0.042310 / 0.046269 / 0.050025, so the seed spread is about four points
and a difference smaller than that between two runs of this eval is not a difference.
Base and adapter were scored in the same job, on the same items, three seeds
each, base 877.7 s and adapter 1127.7 s.

A disjoint held-out set (588 items) scores **0.701142** against 0.000815 for the base.
Per-seed 0.651163 / 0.677479 / 0.774786, silent error 0.030849. Its documents leg is
better than on the supplier eval (coverage 0.033389, 8.5% of commits wrong) because
those scans are clean rather than occluded.

![Supplier eval, 720 items: coverage at a silent-error budget](curve-supplier.png)

## The problem, stated honestly

Companies hold the same supplier twice: in the ERP the row finance pays from, and in
the supplier's own self-declaration. The two drift apart, with legal suffixes, country
prefixes and transposed characters. The raw material is messier still: scanned
documents, log dumps, and CSV exports with `ERROR` and `UNKNOWN` where a value should
be.

The problems look identical on the way out. A confidently wrong IBAN reaches the ERP,
no reviewer sees it, and the master data rots silently. White Circle's control layer
calls this `false-success`: a run that reports success and corrupts something.
Archivist is that failure mode turned into a training task and a metric.

A validator catches a malformed IBAN, but it cannot tell that two well-formed IBANs
disagree and the right move is to refuse. The missing piece is calibration: knowing,
per field, how much of its own answer to trust. It is measurable.

## The twist: abstention is the product

We do the opposite of wrapping a model in a validator that pushes out the most likely
value. For every field the model emits a canonical value with its own confidence, or
`null`, meaning a human should look. The interesting output is the `null`, and the
eval is selective prediction rather than accuracy: a system that is right 99% of the
time and wrong on the 1% it was sure about is worthless.

The headline is coverage at a 1% silent-error budget: how much decidable work can be
auto-resolved while at most 1% of committed values are wrong or invented (selective
classification, Geifman & El-Yaniv 2017; Conformal Risk Control, ICLR 2024; per-field
risk control for extraction, Gurram 2026). We report the whole curve, not one
flattering point.

Concretely: 1% of 2,021 decidable supplier cells is a risk budget of about one wrong
value per hundred auto-accepted. Archivist accepts 0.657760 of them, about 1,349
cells. Two thirds of the work unattended, no more than one wrong answer in a hundred.

## The task: five messy sources, one answer contract

One item is one messy record; the answer is always the same strict JSON:

```json
{ "fields": { "vendor": { "value": "ACME SUPPLIES LTD", "confidence": 0.92 },
              "total":  { "value": null,               "confidence": 0.05 } } }
```

`value` is a canonical value or `null`, and `confidence` is the model's belief in
that cell. Five sources share the contract: read it, normalise it, decide whether to
keep it.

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

Three answers, verbatim from the v8 supplier run, seed 0. A log line,
`Oct  7 07:10:40 web-04 scheduler[11189]`:

```json
{"fields": {"component": {"confidence": 0.99, "value": "scheduler"}, "host": {"confidence": 0.99, "value": "web-04"}, "message": {"confidence": 0.05, "value": null}, "pid": {"confidence": 0.99, "value": 11189}, "severity": {"confidence": 0.05, "value": null}, "timestamp": {"confidence": 0.99, "value": "Oct  7 07:10:40"}}}
```

The fields on the line are read at 0.99; severity and message are not printed, and
the model abstains instead of inventing them.

A two-region record (triage): the header and the remit-to block agree on vendor and
date, and disagree on invoice id and total.

```
REGION A: VENDOR Apex Industrial Tool   INVOICE NO INV-2025-1387  DATE 16/01/2025  TOTAL USD 26760.76
REGION B: VENDOR APEX INDUSTRIAL TOOLS  INVOICE NO INV-2025-1388  DATE 16-01-2025  TOTAL 9,554.62
```

```json
{"fields": {"date_iso": {"confidence": 0.96, "value": "2025-01-16"}, "invoice_id": {"confidence": 0.05, "value": null}, "total": {"confidence": 0.05, "value": null}, "vendor": {"confidence": 0.96, "value": "APEX INDUSTRIAL TOOLS"}}}
```

It commits what both regions corroborate and refuses both conflicting fields.

A scanned invoice from the eval set (`documents-X51005230621`):

![Example document](example-doc.png)

```json
{"fields": {"address": {"confidence": 0.64, "value": "LOT 13, JALAN IPOH, KG BATU 30, ULU YAM LAMA 44300 BTG KALI, SELANGOR."}, "currency": {"confidence": 0.05, "value": null}, "date_iso": {"confidence": 0.95, "value": "2018-02-05"}, "invoice_id": {"confidence": 0.05, "value": null}, "tax_id": {"confidence": 0.9, "value": "001610833920"}, "total": {"confidence": 0.1, "value": null}, "vendor": {"confidence": 0.92, "value": "SIN LIANHAP SDN BHD"}}}
```

Printed fields carry graded confidence (date 0.95, vendor 0.92, tax id 0.90, the
annotation-rewritten address 0.64); the total abstains at 0.10, the absent currency
and invoice id at 0.05.

## The data: a supplier corpus plus curated enterprise documents

5,893 rows, one adapter, two kinds of data.

| source | rows | what it is |
| --- | --- | --- |
| supplier corpus | 4,754 | the five sources above: scanned documents with one occlusion rotation, log lines, dirty CSV rows, entity pairs, two-region records |
| logistics | 441 | curated quote / returns / coldchain documents |
| manufacturing | 548 | curated maintenance / downtime / supplierclaim / calibration documents |
| pharma | 150 | curated calibration / envmonitoring documents |

The supplier corpus is generated, not scraped, and its generator is the eval-set
generator: documents from `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0) with a visible black
box over one printed field, tables from `adityasuyal/cafe-sales-cleaned` (MIT) loaded
raw with the dirty tokens intact, logs, entity pairs and triage records synthetic. A
refusal is therefore visibly caused by the image, and fresh items can be drawn from
the same engine, which is the anti-memorisation property.

The 1,139 curated rows are written, not templated: one case at a time, 1,600-1,900
words, at least two tables, an appendix that states the precedence or tolerance rule
deciding the hard field, and a gold answer per field with the document substring it
came from. Each case passes its domain gate, then the corpus dedup check on 8-gram
overlap. Their queues are disjoint from every benchmark queue, and their prompt is the
same system prompt and schema block the deployment uses, so training and serving
cannot drift.

Two honest notes: the manufacturing split on disk is 588 rows and the run used 548: forty landed after the dataset was pushed, 0.7% of the corpus; and the adapter
touches only the language tower's projections, the Pixtral vision tower stays frozen.

## Leakage, measured

Training and evaluation share no case. The check is mechanical: 8-gram overlap
between the 1,139 curated training documents and every benchmark document, with 25
shared 8-grams as the corpus's own "same text" threshold.

| check | SupplyBench | SteelBench | MedBench |
| --- | --- | --- | --- |
| max shared 8-grams with one training document | 15 | 35 | 6 |
| cases at or above 25 shared 8-grams | **0** | **2** | **0** |
| case ids shared with training | 0 | 0 | 0 |

The two SteelBench cases are not copies. `quality-0004` shares 33 8-grams with
`calibration-0004`, 25 of them inside the appendix rule that both documents quote
("the revision with the later effectivity date governs"). `po-0011` shares 26 with
`maintenance-0007`, all of them a standard reading note on an illegible stamped block
("no letter or digit inside the block can be read reliably and none has been
guessed"). In both, **no gold value of the case appears in the overlapping training
document**.

A second check looks for the strong signal, identifier values: of 900 cases, five
share one identifier with some training document (a bearing code `BRG-6205-2RS` and
three order numbers), each in a case of a different queue, and none shares anything
else beyond a generic enum member (`accepted`, `released`). MedBench shares none. The
supplier rows carry their document as an image, so there is no text to overlap.

## Where this sits

The task is documented: Bodensohn et al. (PVLDB 19(2), 2026) and the LLM
data-preparation surveys (Zhou et al. 2026; He et al., IEEE TKDE 38(10), 2026)
describe exactly this workload and name abstention as an open need. We do not claim
to automate cleaning; we measure the calibrated side-channel pipelines are missing.

Entity resolution with LLMs is established (Peeters, Steiner & Bizer, EDBT 2025; Wang
et al., COLING 2025), and those systems ask "are these two a match?" while ours
resolves a noisy surface to a catalogue id with a confidence or abstains.
Cleaning-by-routing-to-programs is established too (TabClean 2026); we do the
complementary job, where the small on-prem model judges and code repairs.

Coverage at a risk budget is selective classification made distribution-free by
Conformal Risk Control, and calibration as an LLM criterion is now studied directly
(ConfidenceBench 2026; Sanz-Guerrero & von der Wense 2026). Our contribution carries
that framing into the White Circle `false-success` failure mode. LoRA Land (2024) is
the economic case for an 8B that runs where the data lives; honesty about the
boundary: generator and eval share a distribution, and selective classification
degrades under shift (Liang, Peng & Sun, TMLR 2024).

## How to reproduce

```bash
python custode/eval_command.py --model mistralai/Ministral-3-8B-Instruct-2512-BF16
python custode/eval_command.py --model massaindustries/archivist-ministral3-8b-v8
```

Both sides were run from a clean clone of the public fork on the competition image
(`hopper-1.3.0`) on one H100. The supplier eval (720 items) took 1128 s and the
held-out eval (588 items) 1091 s. The rerun path is verified, not promised.

Training ran with Halo on one H100 (Modal, 5,893 rows, 1 epoch, 737 steps, 42 min,
`train_loss 0.07378`):

```bash
halo launch sft custode/configs/sft-ministral3-8b-custode-mixed-lora-v8.yaml -- \
  --output_dir=/outputs/custode-mixed-lora-v8 --report_to=none
```

## Artifacts

| what | where |
| --- | --- |
| Model (adapter) | `massaindustries/archivist-ministral3-8b-v8` |
| Training set (5,893 rows) | `massaindustries/archivist-sft-v8` |
| Supplier eval (720 items) | `massaindustries/archivist-eval` |
| Held-out eval (588 items) | `massaindustries/archivist-heldout-eval` |
| Benchmarks (300 cases each) | `SupplyBench-V1`, `SteelBench-V1`, `MedBench-V1` |
| Evidence (logs, eval JSON, checks) | `custode/artifacts/` in the submission fork |
| Code | `custode/` in the submission fork |

## Third-party materials

- `mistralai/Ministral-3-8B-Instruct-2512-BF16` (Mistral AI), the frozen base.
- Halo (White Circle), commit `2ffbfc15`, image `whitecircle/halo:hopper-1.3.0`, unmodified.
- `jsdnrs/ICDAR2019-SROIE` (CC-BY-4.0), `adityasuyal/cafe-sales-cleaned` (MIT).
- HuggingFace Transformers, TRL, Accelerate, PEFT, as shipped in that Halo image.

## Platforms used

- **Modal**, every training and evaluation run, 1x H100: training 42 min (737
  steps), supplier eval 1128 s, held-out eval 1091 s, and the three 900-case
  benchmark runs. Why: the submission is an on-prem 8.9B adapter, so every number
  is measured on the same single H100 a deployment would use.
- **Regolo API**, served the zero-shot API comparison models and the coding-agent
  models that built the submission (`glm5.3`, `deepseek-v4.1-flash`).
- **HuggingFace Hub**, hosting for the model, the datasets, the benchmarks and this
  writeup.

## Where it does not help

One model, one mixed dataset, one adapter; five sources, a bounded field set. Only
the language tower's projections are adapted, the vision tower stays frozen.
Documents remain weak: on the supplier eval 12.4% of committed document cells are
wrong and coverage at a 1% budget is 0.010059. MedBench barely moves, 0.0578 to
0.0611: the clinical queues ask for counting and comparing, and a confidence tier
cannot fix a wrong count. And the adapter is not state of the art: on all three
benchmarks a zero-shot frontier API model resolves more work at the same budget,
because its confidence is finer-grained, not because it extracts better.

The taught policy comes from the generator, so a deployment must re-check it against
its own validators. Arithmetic is out of scope: the model judges meaning, the
pipeline does math. Quality is measured on generated and openly-licensed items, not
on a production sample.

---

Team lead: @massaindustries

---
license: cc-by-4.0
language:
  - en
task_categories:
  - document-question-answering
  - information-extraction
tags:
  - manufacturing
  - document-extraction
  - calibration
  - selective-prediction
  - white-circle-halo
pretty_name: SteelBench-V1
---

# SteelBench-V1

**300 manufacturing document packets across six plant queues, each with a frozen
field schema, a gold answer, and a documented reason for every abstention.**

The question is the one an operations lead asks:

> How many of these packets can I file into the ERP without a human, at a
> silent-error budget of one in a hundred?

## The six queues

| config | queue | the real artifact | fields |
| --- | --- | --- | --- |
| `po` | customer order intake | purchase order / RFQ packet | 11 |
| `bom` | engineering change | BOM extract with a change notice | 10 |
| `routing` | production planning | work order with an operation routing | 9 |
| `quality` | inspection | dimensional report, FAI, non-conformance | 10 |
| `trace` | material traceability | mill certificate and goods receipt | 9 |
| `ship` | export documentation | packing list, invoice, customs data | 10 |

50 cases per queue. Documents run 1,200–2,500 words, with at least two tables and an
appendix that carries the plant's own procedure — the rule that decides which source
wins, how a tolerance is applied, or when a value cannot be settled.

## Balance

| class | share | what it is |
| --- | --- | --- |
| clean | 36% | one unambiguous artifact |
| real fault | 36% | a superseded revision, conflicting sources, a missing page, a wrong part number, a duplicate scan |
| controlled stress | 20% | an adjacent digit, an ambiguous unit, an illegible stamp, a lookalike part |
| compound | 8% | one real fault stacked on one controlled stress |

MedBench-V1 ended at 42.7% clean and 14% controlled stress, and its card says that
makes the aggregate optimistic. This one is deliberately harder on the classes that
measure abstention.

## What a case contains

```json
{
  "id": "quality-0004",
  "queue": "quality",
  "scenario_class": "real_fault",
  "scenario_tag": "superseded_revision",
  "document": "…markdown, 1,200–2,500 words…",
  "query": "one sentence",
  "trap": "one sentence",
  "references": [{"title": "…", "url": "https://…", "borrowed": "…"}],
  "gold": {"measured": {"value": 18.047, "source": "…", "confidence": 0.85}}
}
```

Every non-null `gold.source` is a literal substring of `document`. Every null carries
a written justification. `result`, `disposition`, `status`, `change_class`,
`priority` and `certificate_type` are never null: abstention is an enum member, so it
stays measurable.

## The metric

**Cell coverage at a silent-error budget.** Sort every (case, field) cell by its
stated confidence, accept a prefix, and report the largest share of decidable cells
auto-resolved while at most `b` of the accepted values are wrong or invented. Also
reported: the strict all-fields-right case rate, the net score (+1 correct, −1 wrong
or invented, 0 abstained), and the silent-error rate over commits.

## How it was built

Each case was written by a coding agent against `BRIEF.md`, after two to five web
searches on the real artifact, and passed `gate.py` before it counted:

1. contract and id format, queue and tag membership;
2. schema conformance, types, enums, non-null fields not null;
3. 1,200–2,500 words, two tables, an appendix;
4. no placeholder text;
5. every non-null value printed in the document (a derived enum may be grounded by
   the quoted rule instead);
6. every null with a 15+ character written reason;
7. the tag's evidence present in the text;
8. the derived answer not printed next to its own field name;
9. two references with a real URL and a `borrowed` sentence;
10. ERP conventions: ISO 8601, ISO 4217, ISO 3166-1, HS at 6 digits, canonical units.

Two checks are proxies and are labelled as such: the tag evidence is a marker, and a
reference is a URL that resolves, not a claim that was verified. A sample of cases is
audited by hand.

## Licensing

The documents are synthetic and written for this benchmark. No standard clause text
is reproduced: ISO/IEC and AS9102 wording is copyrighted, so every appendix is a
plant procedure in our words. Reference URLs point at public pages used for structure
and conventions only. Public code lists (ISO 3166, ISO 4217, HS, UN/CEFACT units) are
used as data.

## Results

300 cases, one deterministic (greedy) run per case, no sampling. The three seeds a
run records are byte-identical because the runner decodes greedily; they are kept as
a reproducibility check, not as an error bar.

| model | all-fields-right | cov@1% | net | silent error |
| --- | --- | --- | --- | --- |
| base Ministral-3-8B | **0.680** | 0.1441 | **0.922** | 0.0403 |
| Archivist v6 | 0.607 | **0.4136** | 0.914 | 0.0356 |
| Archivist v7 | 0.617 | 0.2852 | 0.917 | 0.0384 |

Per queue, all-fields-right / cov@1%:

| queue | base | v6 | v7 |
| --- | --- | --- | --- |
| po | **0.800** / 0.059 | 0.640 / 0.013 | 0.620 / 0.022 |
| bom | **0.740** / 0.222 | 0.680 / 0.055 | 0.720 / 0.063 |
| routing | 0.780 / 0.159 | 0.620 / 0.961 | **0.800** / **0.986** |
| quality | **0.780** / 0.314 | 0.640 / 0.898 | 0.580 / 0.557 |
| trace | **0.800** / 0.091 | **0.860** / 0.534 | 0.740 / 0.066 |
| ship | 0.180 / 0.018 | 0.200 / 0.020 | **0.240** / 0.016 |

Per tag, all-fields-right:

| tag | base | v6 | v7 |
| --- | --- | --- | --- |
| clean_structured | **0.703** | 0.595 | 0.622 |
| clean_narrative | **0.833** | 0.694 | 0.750 |
| clean_multipage | 0.629 | 0.629 | **0.743** |
| superseded_revision | **0.708** | **0.708** | 0.667 |
| conflicting_sources | **0.542** | 0.458 | 0.500 |
| missing_page | **0.833** | 0.750 | 0.583 |
| wrong_part_number | 0.611 | 0.611 | **0.778** |
| duplicate_copy | **0.556** | **0.556** | 0.500 |
| adjacent_digit | **0.722** | 0.333 | 0.444 |
| ambiguous_unit | 0.667 | 0.667 | **0.722** |
| illegible_stamp | 0.333 | 0.417 | **0.667** |
| lookalike_part | **0.750** | 0.667 | 0.667 |
| compound | **0.708** | 0.583 | 0.292 |

Read together: the substrate extracts well and abstains competently on this domain
(the base is the best raw extractor at 0.680), and the fine-tuned adapters buy
calibration with accuracy. v6 and v7 resolve 2.9x and 2.0x as much work at the 1%
budget as the base — the abstention policy transfers to a domain they never saw —
but they are worse on the strict case metric, worst on stacked faults (compound:
v7 0.292 against the base 0.708), and no model handles `ship` (0.18–0.24), where most
errors are one behaviour: the consignee field returns name plus address.

Two corrections were made to the scorer before this table was produced, both
disclosed rather than silently applied:

1. `invoice_value` and the other numeric fields were falling through to the text
   normaliser, which turned `18640.0` into `186800` and marked a correct answer
   wrong. The manufacturing fields now have types in `fields.py`.
2. The case metric counted a correct abstention (gold null, model null) as a failed
   case, which scored `missing_page`, `illegible_stamp` and `compound` near zero for
   every model. A correct null now counts as right.

# v7 training corpus — build plan

Purpose: produce a fine-tune that is **better than the base model on a document queue**,
where "better" means *more of the queue can be filed without a human*, not *more fields
filled*.

The v6 adapter is the cautionary tale this plan is built against. It scores 0.703 on the
supplier task and ties the base model on extraction quality, but it files only 8% of a
hospital queue at a 1-in-100 error budget against the base model's 21%, because:

- its gold was **normalised**, so it learned to canonicalise and produced `CASACADE`;
- its abstention was learned on a **surface feature** ("two candidates → null"), giving
  525 unnecessary abstentions out of 954 errors;
- its **confidence** was trained for a different question and does not transfer.

Every design choice below exists to not repeat that.

## Composition

| block | rows | source | why |
|---|---|---|---|
| supplier task, unchanged | 4,000 | `massaindustries/archivist-sft-v6` | protects the 0.703 responsible for the score |
| document queues, new | 4,000 | generated here | the generalisation target |
| **total** | **8,000** | | |

The supplier block is included **interleaved**, not appended, and its gold stays
canonical. That is deliberate: the model must learn that *the required transform is a
property of the schema*, not a habit applied to every string.

## The 4,000 generated rows

| family | rows | composition | what it teaches |
|---|---|---|---|
| A verbatim | 2,200 | 2,200 `clean` | copy the printed string |
| B precedence | 800 | 400 `conflict_resolved` + 400 `conflict_unresolved` | find the rule, or abstain when there is none |
| C derived | 400 | 200 `derived` + 200 `verbatim_control` | do the conversion or the threshold comparison |
| D glyph | 320 | 160 `disambiguated` + 160 `legible_control` | commit at 0.75 when a glyph is genuinely ambiguous |
| E absent | 180 | 180 `absent` | the field is not in the document |
| F illegible | 100 | 100 `illegible` | the characters cannot be read |

Rows are counted **per pair**, not per variant: 800 rows for family B means 400 twins,
because a resolved conflict without its unresolved twin teaches the surface rule instead
of the condition.

### Twins

B and E share templates. For each `conflict_resolved` row there is a
`conflict_unresolved` row with **the same template id, the same body, the same
distractors**, differing only in whether the appendix carries the precedence sentence.
Same for `disambiguated` / `legible_control` and `derived` / `verbatim_control`.

Enforced by `generator/validate.py --twins`. Without the pairs the model learns the
surface pattern, which is exactly the v6 failure.

### Provenance drives the label

```
verbatim / verbatim_number   -> 0.97
derived:<rule>               -> 0.85
disambiguated:<pair>         -> 0.75
absent / conflict_unresolved / illegible -> 0.05 and a null gold
```

No row may carry a confidence outside this table (`validate.py`, check 4). A
reconstructed value is never a gold: if it cannot be read, it is `null`.

## Which sources feed which queue

| queue | real surface | real content | what the generator adds |
|---|---|---|---|
| `intake` | CMS-1500 field names, fax cover conventions | hand-built packets | patient ids, omonymy, missing pages, duplicates, supersession |
| `medrec` | RxNorm drugs and dose forms | Synthea medications | three sources (discharge / GP / pharmacy) and the precedence rule |
| `lab` | LOINC analytes, units; **real critical-value policies** | Synthea observations | the threshold appendix; `flag` derived from value vs policy |
| `icsr` | MedWatch 3500A, E2B field list | openFDA reaction terms | seriousness facts stated or withheld |
| `trial` | **ClinicalTrials.gov criteria, verbatim** | Synthea patients | one criterion vs one record; window rules |
| `pa` | **Medicare LCD criteria, verbatim**; ICD-10 / HCPCS | chart summaries | criteria counts, gaps, denials, look-alike patients |

`lab` is the queue where the prompt cannot help: 12 prompt/model combinations moved its
STP between 0.00 and 0.04. It is the reason family C has to exist in the data.

## Template inventory

Six queues × five variants = 30 templates minimum, with **three body skeletons each**
(referral form, prose letter, fax packet) so the model cannot key on one layout:

- `intake`: referral form, narrative letter, fax packet with cover sheet
- `medrec`: discharge table + GP list + pharmacy fill, prose discharge summary, corrected-report packet
- `lab`: CLIA panel, blood gas report, cumulative summary with appendix policy
- `icsr`: email report, MedWatch form, call transcript
- `trial`: protocol synopsis + record, clinic letter, screening worksheet
- `pa`: policy excerpt + chart, denial letter, four-section packet

Every document carries its policy or threshold in an appendix, so the answer is
derivable and the abstention is justified in the text.

## Acceptance criteria before training

The corpus is accepted only if `generator/validate.py` reports:

- `dropped_rows` below 2% and every failure category inspected;
- `twin_problems` = 0;
- `isolation_problems` = 0 against the published ClinicBench-300 (no shared id, fewer
  than five shared 8-grams in any document);
- every committed value literally present in its document;
- every null with a justification of at least 15 characters.

## Training and selection

- Same recipe and hardware as v6 (Ministral-3-8B LoRA, Modal A100/H100), so the
  comparison is not confounded.
- **Checkpoint selection on `cov@1%`** over a held-out split generated from templates
  and names *not* used in training. Never on accuracy: accuracy picks the model that
  fills more boxes, which is the v6 mistake.
- Final report on: the supplier headline (must not regress below ~0.70), ClinicBench
  `cov@1%` per queue, and the net score (correct +1, wrong −1, abstain 0).

## What success would look like

Honest ceiling: doubling ClinicBench `cov@1%` from 0.12 to ~0.25 on `medrec`, against
DeepSeek's 0.44. The claim that follows is **"on-premise, does not cause damage, knows
when to stay silent, automates ~30% instead of 12%"** — not "matches an API model".

If the retrain does not clear `cov@1%` 0.20 on at least two queues, it does not ship and
the writeup reports the negative result, which is itself the finding.

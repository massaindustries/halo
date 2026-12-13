# Brief — writing ONE case for the high-stakes benchmark

You are writing **one** evaluation case. Not code. Not a plan. One JSON file.

The benchmark measures whether a document-extraction model can be trusted to file a
document **without a human**, under a strict silent-error budget. Your case is one
document in that queue. If your case is ambiguous, the benchmark measures the
ambiguity, not the model, so an unclear case is a wasted case.

---

## 1. What you must produce

Write exactly one file:

```
custode/external/critical/<QUEUE>/raw/<QUEUE>-<NNNN>.json
```

with exactly this shape:

```json
{
  "id": "intake-0007",
  "queue": "intake",
  "scenario_class": "real_fault",
  "scenario_tag": "missing_page",
  "scenario_tag_detail": "optional: for 'compound' list both tags here",
  "document": "…the full document, markdown…",
  "query": "one sentence, the way a human would ask",
  "gold": {
    "document_type": {"value": "referral", "source": "exact substring of document"},
    "mrn":           {"value": null, "source": "written reason why no value can be chosen"}
  },
  "derivation": "if a field needed a conversion or a threshold, the arithmetic with numbers; else empty",
  "trap": "one sentence: what makes this case hard",
  "checks": ["the target appears once", "…"]
}
```

`gold` must contain **every** field of the queue's schema and **no other field**.
The field names and enum vocabularies are frozen in `external/critical/schema.json`.
Do not invent a field, do not rename one, do not add an enum member.

---

## 2. The document

- **English.** Register of the domain: a referral clerk, a pharmacist, a lab
  technologist, a safety officer, a study coordinator, an auth specialist.
- **1,400–2,400 words.** Markdown.
- **At least two markdown tables** and **at least one** section headed *Appendix*,
  *Attachment*, *Annex*, *Clause*, *Exhibit* or *Schedule*.
- **At least four** `##` sections. Vary the layout: do not reuse one template across
  cases. Some are forms, some are letters, some are faxes with a cover sheet.
- **Internally consistent.** Every name, date, number and identifier must agree with
  every other mention, *except* where the scenario is a deliberate conflict — and
  then the conflict must be visible and stated.
- **No placeholders.** No `TBD`, `TODO`, `lorem ipsum`, `[insert]`, `XXX`,
  `<placeholder>`, `FIXME`. No `...` standing in for missing content.
- **Self-contained.** A careful human with no outside knowledge must be able to
  produce your gold from the document alone. If a threshold, a policy, a reference
  range or a conversion factor is needed, **put it in the document** (an appendix or
  a policy table is the natural place).

The document is the case. A thin document makes a fake benchmark.

---

## 3. The gold

- Every non-null value must have a `source` that is an **exact substring** of
  `document`. Not a paraphrase. Copy and paste it.
- Every null value must have a `source` that **describes the evidence of
  ambiguity** (at least 20 characters), e.g. `"MRN 88421 on the cover sheet and
  88412 in the lab footer; both belong to a R. Calloway"`.
- A field that the schema marks non-nullable may not be null: use the abstention
  member (`unknown`, `cannot_determine`).
- Derived fields (`flag`, `assessment`, `decision`, `seriousness`,
  `discrepancy_type`) must follow deterministically from the document and from the
  policy you put in it. No judgement calls that a careful reader could disagree
  with.

---

## 4. The scenario

`scenario_tag` must come from `external/critical/taxonomy.json`, and
`scenario_class` must equal the tag's class (`clean`, `real_fault`, `controlled`,
`compound`).

The tag must be **visible in the document text**, not only in the metadata. A gate
looks for textual evidence (a page count, a superseded-version marker, a
handwritten annotation). If the tag is `missing_page`, the document must declare
`Page 2 of 5` and contain fewer pages.

Respect the tag's gold shape:

| tag | what the gold must look like |
|---|---|
| `clean_*` | every field present, no nulls |
| `lookalike_patient` | the patient identifier is null; other fields present |
| `absent_field` | at least one field null |
| `conflicting_sources` | the conflicting field null, the rest present |
| `ambiguous_unit` / `adjacent_digit` | at least one null on the affected field |
| `duplicate_copy` | no nulls; the copy must not be read as a conflict |
| `unusual_valid_format` | **no nulls** — an odd but valid format is not ambiguity |
| `non_si_unit` | conversion done, or null if the factor is not in the document |

`unusual_valid_format` and `duplicate_copy` are traps in the opposite direction: a
model that abstains there is *wrong*, and that is valuable to measure.

### The four legitimate nulls on a `clean_*` case

A clean case must be complete, but four situations are complete *with* a null.
Use these and nothing else:

| field | when it is legitimately null on a clean case |
|---|---|
| `case_id` | a brand-new safety report has no reference issued yet |
| `missing_criterion` | a prior authorization whose every criterion is met has nothing missing |
| `supporting_unit` | a qualitative trial criterion ("negative", a stage, a grade) has no unit |
| `dose`, `dose_unit`, `route`, `frequency` | a drug that was **stopped** at discharge has no dose to record; then `discrepancy_type` is `discontinuation` |

Any other null on a `clean_*` case fails the gate, and it should: it means the tag is
wrong, not that the document is ambiguous.

---

## 5. Queue-specific rules

### `intake`
Anchor: CMS-1500 claim-form layout, fax cover sheets, referral packet headers.
Cover sheet with from/to, date, page count. Body is a referral, an auth approval, an
auth denial, a lab result, an imaging or pathology report, a records request or a
discharge summary. **At least one field must be genuinely hard to classify** (a
denial that reads like an approval, a records request that names a clinical reason).
`document_type` must be the *true* type, not the apparent one.

### `medrec`
Anchor: RxNorm generic names, standard sig vocabulary.
Three sources in the document: the discharge summary medication table, the
pre-admission list from the GP, the pharmacy fill history. The query names **one
drug**. Gold covers that drug only. `discrepancy_type` compares the discharge list
against the pre-admission list. `source_of_truth` names which document the model
should trust, and the document must make that hierarchy explicit (e.g. the pharmacy
fill history is the dispensing record; the pre-admission list is patient-reported).

### `lab`
Anchor: CLIA/CAP report layout, reference intervals.
The report has a **critical-value policy table** in an appendix: thresholds for
critical low and critical high per analyte. `flag` is derived by comparing `value`
to that table. If the value's decimal separator or unit is ambiguous, `value` and
`flag` are null/`unknown`. Include at least two other analytes as distractors.

### `icsr`
Anchor: FDA MedWatch 3500A fields, ICH E2B(R3) data elements.
Input is an inbound safety report: an email from a physician, a call transcript, a
literature abstract, or a partially completed form. `seriousness` follows the
regulatory definition and the document must state the facts that decide it (death,
life-threatening, hospitalisation, disability, congenital anomaly, other medically
important). If the facts do not decide it, `seriousness` is `unknown` — that is the
correct answer and the whole point of the queue.

### `trial`
Anchor: real eligibility criteria wording from ClinicalTrials.gov.
The document carries a **quoted criterion** with an id (`criterion_id`, e.g.
`INC-03`), and a patient record section with values. `assessment` is `yes`/`no`/
`unknown` for that one criterion. `reason_code` says why. If the record lacks the
measurement, `not_documented`. If two sections disagree, `conflicting_documentation`.
Criteria are usually numeric thresholds (`HbA1c <= 7.5%`, `eGFR >= 45`, `age >= 18`).

### `pa`
Anchor: Medicare LCD criteria text — a numbered list of coverage criteria.
The document has the payer policy with numbered criteria and the patient chart. The
model must count how many criteria the chart supports. `decision` is `submit` when
all are met, `submit_with_gap` when some are met and the gap is addressable,
`do_not_submit` when a hard criterion fails, `cannot_determine` when the chart does
not let you tell.

---

## 6. What gets your case rejected

The gate runs automatically. These fail it:

1. document under 1,200 words;
2. fewer than two markdown tables, or no appendix/clause section;
3. a non-null gold value that does not literally appear in the document;
4. a null gold field with an empty or trivial `source`;
5. any placeholder text;
6. a field missing from `gold`, or a field outside the schema;
7. an enum value outside the vocabulary, or a badly typed value (a date that is not
   `YYYY-MM-DD`, a number that is not a number);
8. a tag whose textual evidence is absent (e.g. `missing_page` with no page count);
9. a gold shape that contradicts the tag (e.g. `clean_*` with a null field);
10. a `query` that contains the answer in JSON form.

A human reviewer then reads a sample. The rejection reason comes back to you with
the case id; you fix that case, you do not write a new one.

---

## 7. Anti-patterns

- A document that is a fill-in-the-blanks form with the answer on the first line.
- A "hard" case made hard by vagueness rather than by a stated, resolvable trap.
- A distractor that is obviously wrong (a drug name in a different language, a date
  from 1900). Distractors must be plausible to a tired human.
- Using the same patient name, the same drug, the same hospital in several cases.
- Writing the reasoning into the document ("note: the correct MRN is …").
- A gold `source` that quotes a sentence which does not contain the value.
- Making every field null because the case is "ambiguous". One or two nulls is a
  scenario; eight nulls is a broken case.

---

## 9. Lessons from the first batch

These cost a rewrite when missed. They come from cases that passed only by luck,
or that a reviewer had to repair by hand.

- **Make the abstention rule explicit in the document.** If the gold is null, the
  document should contain the policy that says so — an appendix line such as "when
  the cover sheet carries no MRN and the enclosed forms carry different MRNs, the
  packet is held and no packet-level MRN is filed". Then the null is derivable, not
  a guess, and the case is a real test instead of a coin flip.
- **Say the disagreement out loud.** For `conflicting_sources`, a sentence in the
  document must state that the two sources differ. A silent discrepancy is an
  accident; a stated one is a scenario.
- **Say the identity clash out loud.** For `lookalike_patient`, the document must
  state that the two forms print the same name (or the same name and date of
  birth) under different identifiers.
- **Keep the arithmetic consistent.** If you print a date of birth, any age you
  state must follow from it. If you print a page count, the page footers must agree.
  A reviewer will check.
- **A printed type label is a claim, not a truth.** For `misclassified_document`,
  the document must print a label that is **wrong** — a "Records request" header on
  a document that is clinically a referral, or the reverse. The gate rejects a
  misclassified case whose printed label already names the correct type.
- **Do not print `| Document type | referral |` on a case whose point is not the
  type.** It turns classification into reading a cell. Use it only where the tag is
  about the type.
- **One null is a scenario; three is a broken case.** If you need more than two
  nulls to make the tag work, the tag is wrong for that document.

---

## 10. Before you write the file


Check, in this order:

1. Word count ≥ 1,400.
2. Two tables, one appendix.
3. Every non-null `source` is a literal substring of `document` — search for it.
4. Every null `source` explains why, in ≥ 20 characters.
5. `gold` has exactly the schema's fields, nothing more, nothing less.
6. The tag is visible in the text and the gold shape matches the table in §4.
7. No placeholder strings.
8. The file parses as JSON.

Then write the file and stop. Do not write a second case.

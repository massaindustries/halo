# v7 source acquisition — shared contract

You are harvesting **real public artifacts** that will supply the *surface* of the v7
training corpus (form layouts, vocabularies, thresholds, criteria text). You are not
building the corpus and not writing documents: you collect material and record where
it came from.

## Hard rules

1. **Never invent a row.** If a source is unreachable or gives nothing usable, write
   the file with zero rows and say so in your reply. An empty file is a valid result;
   a fabricated row is not.
2. **Record the licence and the URL on every row.**
3. **Do not redistribute a licensed dictionary.** If a field is MedDRA-coded or
   CPT-coded, extract only the plain strings you need and mark
   `"licence": "restricted-vocabulary"`. Never emit a code-to-term mapping table.
4. **Stay inside your file.** Write exactly one JSONL file at the path you are given.
   Do not modify anything else in the repository.
5. **Cap the volume.** A few hundred to a few thousand rows is enough. Stop at the
   cap you are given; do not loop until the disk fills.

## Row envelope

Every line of every file is one JSON object:

```json
{"kind": "<kind>", "data": {…}, "source_url": "https://…", "licence": "<licence>", "retrieved": "2026-12-12"}
```

`licence` is one of: `public-domain`, `public-open`, `attribution-required`,
`restricted-vocabulary`.

## Kinds you may emit

| kind | data fields |
|---|---|
| `trial_criterion` | `nct`, `phase`, `condition`, `criterion_type` (`inclusion`/`exclusion`), `criterion_text` (one criterion, verbatim), `quote` |
| `lcd_criterion` | `lcd_id`, `title`, `criterion_text` (one numbered criterion, verbatim), `codes` (list of HCPCS/ICD strings if present) |
| `drug` | `name`, `rxcui`, `ingredients` (list), `dose_forms` (list), `atc` if present |
| `lab_test` | `loinc`, `long_name`, `short_name`, `scale` (`Qn`/`Ord`), `example_unit` |
| `critical_threshold` | `analyte`, `unit`, `critical_low` (number or null), `critical_high` (number or null), `source_lab`, `policy_quote` |
| `icd10` | `code`, `description`, `chapter` |
| `reaction_term` | `term` (plain clinical string), `reports` (int if available) |

## What the corpus builder will do with it

- `trial_criterion` and `lcd_criterion` become the **quoted criterion** inside `trial`
  and `pa` documents, and the text the model must reason over.
- `drug` supplies `medrec` and `icsr` drug names and dose units.
- `lab_test` and `critical_threshold` supply the `lab` results table and the
  critical-value policy appendix. **These two together are what makes `flag` derivable**,
  so thresholds must carry their unit and the exact policy sentence.
- `icd10` supplies procedure/diagnosis codes for `pa`.
- `reaction_term` supplies `icsr` event vocabulary in plain clinical language.

## Report back

One short reply with, per file you wrote: the row count, the distinct values that
matter, the licence, and anything you had to skip and why.

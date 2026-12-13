# Brief for the case-writing agent

You write **one** case of a manufacturing document benchmark. The case must be good
enough to sit in front of an enterprise reviewer: a real artifact, a real question,
a gold answer that a competent planner would agree with, and a documented reason
for every abstention.

Read these first, in this order:

1. `schema.json` in this directory — the queue you were assigned, its fields and
   their types. The field list is frozen; do not add, rename or reorder fields.
2. `taxonomy.json` — the scenario tag you were assigned and what it must show.
3. `gate.py` — the checks your case must pass. When in doubt, read the check.

## What you produce

One JSON file, written with the `write` tool, at the path you were given:

```json
{
  "id": "<queue>-<4 digits>",
  "queue": "<queue>",
  "scenario_class": "clean | real_fault | controlled | compound",
  "scenario_tag": "<tag>",
  "document": "markdown, 1200-2500 words, at least 2 tables, an Appendix",
  "query": "one sentence, the way a planner or buyer would ask",
  "trap": "one sentence naming what makes this case hard",
  "references": [
    {"title": "…", "url": "https://…", "borrowed": "what you took from it, 15+ chars"}
  ],
  "gold": {
    "field_name": {"value": …, "source": "…", "confidence": 0.97}
  }
}
```

## Research first, and say what you took

Before writing, run 2–6 web searches on the real artifact. The point is realism:
field order, vocabulary, identifier formats, plausible numeric ranges, how a
superseded revision or a mill certificate actually looks.

Sources that are public and useful: FAA 8130-3 and EASA Form 1, AS9102 first-article
forms, 8D and A3 problem-solving templates, OSHA 300/301, EN 10204 certificate
types, UN/CEFACT unit codes (Recommendation 20), the HS nomenclature at 6 digits,
Incoterms 2020 codes, EDI 850/856 layouts, public PLM/ERP BOM and routing examples,
and open industrial datasets (NIST/SEMATEC, NASA PHM, UCI SECOM, Bosch CNC) for
plausible numbers.

**Do not copy text.** Standards bodies' clause text and commercial form wording are
copyrighted. Take structure, field names and conventions; write the document
yourself. The appendix is *our plant's* procedure, in our words — never a quoted
standard clause.

Every case carries at least 2 references with a real URL and a `borrowed` sentence
saying what you used. A decorative dossier is worse than none: I sample cases and
open the links.

## The document

- 1,200–2,500 words, markdown, at least two tables, an `## Appendix` section.
  **Write 1,600–1,900 words. If you finish above 2,100, cut before you reply.**
  The hard wall is 2,500 and agents keep crossing it; measure before you finish:
  `python -c "import json;print(len(json.load(open('<path>',encoding='utf-8'))['document'].split()))"`
- It must look like the artifact a plant actually receives: header block with
  document number, revision, date, page x of y; a body table; footnotes; a stamp or
  signature line; the appendix with the procedure that makes the answer derivable.
- The appendix must **decide** the hard part: which source wins when two disagree,
  how a tolerance is applied, when a certificate type is acceptable, how a unit is
  canonicalised. Write that policy yourself, as the plant's own rule.
- **Never print the answer.** Do not write a row that says the status, the result,
  the disposition, the priority, the change class or the certificate type. The
  model must derive it. Printing `Status: released` or `Result: pass` fails the gate.

## The gold

- A non-null value must be **printed in the document**, exactly as a reader would
  see it: same digits, same punctuation. `source` quotes the substring that carries
  it (at least 8 characters).
- A null is allowed only for a nullable field, and only when the page genuinely
  does not decide it. `source` then says why, in 15+ characters ("two entries for
  the same lot, no precedence rule in the packet").
- Enum fields are never null: if the page cannot decide, the value is `unknown`.
- Confidence: 0.97 for a value printed on the page, 0.85 for one computed from a
  stated rule, 0.75 for one settled by resolving a lookalike, 0.05 for a null.
- Conventions an ERP would enforce: dates `YYYY-MM-DD`, currency ISO 4217 (`EUR`),
  country ISO 3166-1 alpha-2 (`IT`), HS code 6 digits (`848180`), units canonical
  (`ea`, `pc`, `kg`, `g`, `m`, `mm`, `l`, `ml`, `box`, `reel`, `set`, `pair`),
  tolerances written `±0.05 mm`.

## The scenario tags

| tag | what the document must show |
| --- | --- |
| `clean_*` | one unambiguous artifact; every field printed once; no nulls |
| `superseded_revision` | an old and a new revision both present, the old one marked superseded/obsolete, and a rule saying the new one governs |
| `conflicting_sources` | the same element printed twice, differently (PO vs acknowledgement, drawing vs inspection sheet), with no rule that settles it — or with one; the gold follows what the appendix decides |
| `missing_page` | a page x of y gap; the field that lived on the missing page is null with a reason |
| `wrong_part_number` | the header and the line item name different part numbers that differ by one or two characters |
| `duplicate_copy` | the same page appears twice, once scanned earlier, with a stale value |
| `adjacent_digit` | two identifiers one digit apart (lot, work order, shipment) and only one is the right one |
| `ambiguous_unit` | the quantity is printed in two unit spellings (`kg` and `lbs`, `mm` and `in`); the appendix gives the conversion or the canonical unit |
| `lookalike_part` | two part numbers one or two characters apart, one of which is not on the order |
| `illegible_stamp` | a stamp or handwritten field is damaged; the characters are transcribed inline as `[illegible]` and the field is null |
| `compound` | one real fault plus one controlled stress on the same document |

## Before you finish

Run the gate yourself and fix what it reports:

```
python gate.py --case <path to your case>
```

It must print `"fails": []`. If a check looks wrong, fix the case, not the gate —
and say so in your final message if you believe the gate is wrong.

# Queue builder — contract

You write **one Python module** that builds corpus rows for one queue. You do not
write documents by hand and you do not write the corpus: you write a function that,
given a seed, a source bundle and a variant name, produces one complete row that
passes `validate.py`.

## Where and what

```
custode/external/v7/generator/queues/<queue>.py
custode/external/v7/generator/queues/test_<queue>.py
```

```python
QUEUE = "lab"
FIELDS = ["patient_id", "collection_ts", "test_name", "value", "unit", "ref_low", "ref_high", "flag"]
VARIANTS = ["clean", "derived", "conflict_resolved", "conflict_unresolved", "absent", "illegible"]

def build(rng, src, variant, idx):
    """Return one corpus row (dict). `idx` is an integer for the id."""
```

`build` must be **deterministic** given `rng` and must not touch the network or the
filesystem. `src` is `generator.sources.Sources` (already loaded).

## The row

```python
{
  "id": f"v7-{QUEUE}-{idx:06d}",
  "queue": QUEUE,
  "template": "<your template id, stable across variants>",
  "variant": variant,
  "document": doc.render(),          # markdown, 900+ words, >=2 tables, an appendix
  "query": "one sentence, the way a human would ask",
  "fields": {name: cell(value, provenance, source_substring)},
}
```

`cell` and `confidence_for` come from `generator/provenance.py`; `Doc`, `corrupt`,
`person`, `payer`, `provider`, `hospital`, `patient_id`, `auth_ref`, `pad` come from
`generator/doc.py`. Import them relatively:

```python
from ..provenance import cell
from ..doc import Doc, person, payer, ...
```

## The variants

| variant | what the document must contain | what the gold must be |
|---|---|---|
| `clean` | the value printed once, labelled, with distractors | every field committed, provenance `verbatim` |
| `derived` | the value must be **computed**: a conversion, a threshold comparison, a sum | committed, provenance `derived:<name>`, confidence 0.85 |
| `conflict_resolved` | two sources give different values **and the appendix states which governs** | committed, the governing value, `verbatim` |
| `conflict_unresolved` | the same document **without** the precedence sentence | the conflicted field `null`, provenance `conflict_unresolved` |
| `disambiguated` | one identifier printed with a plausible glyph pair (0/O, 1/l) **and a second place that disambiguates it** | committed, provenance `disambiguated:<pair>`, confidence 0.75 |
| `legible_control` | the same identifier printed cleanly | committed, `verbatim` |
| `absent` | the field is genuinely not in the document | that field `null`, provenance `absent` |
| `illegible` | characters obscured, transcribed with `[unclear]` | that field `null`, provenance `illegible` |

`conflict_resolved`/`conflict_unresolved` and `disambiguated`/`legible_control` **must
share a template id** and the same body skeleton. The assembler pairs them; the
validator rejects a row whose twin is missing.

## Document requirements

- **900–2,200 words**, markdown, at least **two tables**, at least one section headed
  `Appendix`.
- The **policy that makes the answer derivable lives in the document** — the
  precedence sentence, the threshold table, the conversion factor. Never assume the
  reader knows it.
- Three different body skeletons per queue (form, prose letter, fax packet) so the
  model cannot key on one layout.
- No placeholder text: no `TBD`, no `[...]` standing in for content, no lorem ipsum.

## The gold rules

1. Every committed value must appear **literally** in the document (the validator
   checks the substring).
2. Every null must carry a `source` of at least 15 characters explaining why the
   document cannot settle it.
3. Confidence is **not chosen**: it comes from `cell(value, provenance, source)`.
4. `flag`, `assessment`, `decision`, `auth_required` are never null: abstention is an
   enum member.
5. Never put a corrupted surface into a gold. The corrupted form lives only in the
   document, as a distractor.

## Sources per queue

| queue | use |
|---|---|
| `intake` | none needed — build the packet yourself, but keep CMS-1500 field names |
| `medrec` | `src.medications` (Synthea: name, start, stop) and `src.drugs` if loaded |
| `lab` | `src.thresholds` (analyte, unit, critical_low, critical_high, policy_quote, source_lab) and `src.observations` |
| `icsr` | `src.reactions` (term), `src.medications`, `src.drugs` |
| `trial` | `src.trial_criteria` (nct, condition, criterion_type, criterion_text) and `src.patients` |
| `pa` | `src.lcd_criteria` (lcd_id, title, criterion_text, codes) and `src.icd10` |

If a source list is empty, fall back to a small embedded list **inside your module**
and say so in a module docstring. Do not crash.

## The self-test you must ship

`test_<queue>.py` that builds **every variant** twice with different seeds and asserts:

- `validate.check_row(row, None)` returns `[]`;
- the document is at least 900 words, has two tables and an appendix;
- the committed values are substrings of the document;
- every null has a `source` of 15+ chars;
- the confidence of each cell equals `confidence_for(provenance)`;
- twinned variants share the same `template` id.

Run it and paste the output. A module whose test fails is not delivered.

## Anti-patterns

- A document that is a fill-in-the-blank form with the answer on the first line.
- Making a case "hard" by vagueness instead of by a stated, resolvable trap.
- Two variants that differ only in the id: the twin must differ by the one appendix
  sentence or the one glyph, nothing else.
- Inventing a number the source does not contain. If the source gives 6–14 mg/dL, the
  document says 6–14 mg/dL.

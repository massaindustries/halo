# MfgBench — a manufacturing document benchmark

Six queues of plant paperwork, 50 cases each, 300 total. Every case is one document
packet, one question a planner would actually ask, and a gold answer with a written
reason for every abstention.

The question is the one an operations lead asks: **how many of these packets can I
file without a human, at a silent-error budget of one in a hundred?** Not "how many
fields did it get right".

## The six queues

| queue | the real artifact | fields |
| --- | --- | --- |
| `po` | customer purchase order / RFQ packet | 11 |
| `bom` | BOM extract with an engineering change notice | 10 |
| `routing` | work order with an operation routing | 9 |
| `quality` | dimensional inspection report, FAI, non-conformance | 10 |
| `trace` | mill certificate and lot genealogy | 9 |
| `ship` | packing list, invoice and customs data | 10 |

Fields and types are frozen in `schema.json`. One case is one JSON file under
`cases/<queue>/`.

## What a case contains

```json
{
  "id": "quality-0004",
  "queue": "quality",
  "scenario_class": "real_fault",
  "scenario_tag": "superseded_revision",
  "document": "…markdown, 1,200–2,500 words, ≥2 tables, an appendix…",
  "query": "one sentence",
  "trap": "one sentence",
  "references": [{"title": "…", "url": "https://…", "borrowed": "…"}],
  "gold": {"measured": {"value": 18.047, "source": "…", "confidence": 0.85}}
}
```

Every non-null value is a literal substring of the document. Every null carries the
reason no value can be chosen. Enum fields are never null: abstention is an enum
member, so it stays measurable.

## Balance

50 cases per queue: 18 clean, 18 with a real fault, 10 controlled stress, 4 compound.
That is 36% clean against ClinicBench-V1's 42.7%, because that benchmark's own card
says its clean-heavy mix flatters every model on the abstention classes.

## The gate

`gate.py` is the acceptance test. It checks, per case:

1. contract and id format, queue and tag membership;
2. exact schema conformance, types, enum membership, non-null fields not null;
3. 1,200–2,500 words, at least two tables, an appendix;
4. no placeholder text;
5. every non-null value printed in the document (enums may instead be grounded by
   the quoted rule that derives them);
6. every null with a written reason of 15+ characters;
7. the tag's required evidence — a superseded marker, a page gap, two conflicting
   values, a one-character part-number pair, an illegible marker;
8. the derived answer (status, result, disposition, change class, priority,
   certificate type) not printed next to its own field name;
9. at least two references, each a real URL with a `borrowed` sentence;
10. ERP conventions: ISO 8601 dates, ISO 4217 currency, ISO 3166-1 country, HS code
    at 6 digits, canonical units.

Checks 7 and 9 are proxies: they see that a marker or a URL exists, not that the
citation supports the case. A sample is audited by hand and the URLs are fetched.

## Running it

```
python gate.py --dir cases --stats          # accept/reject every case
python run_local.py --model <hub id> --queues po,bom,routing,quality,trace,ship
python report.py --models <slug>:<label>    # per queue, three seeds
```

Metrics follow the clinical benchmark: cell-level coverage at a 1% silent-error
budget, the strict all-fields-right case rate, the net score (+1 correct, −1 wrong
or invented, 0 abstained, over decidable cells) and the silent-error rate over
commits.

## Licensing

The documents are synthetic and written for this benchmark. No standard clause text
is reproduced: ISO/IEC and AS9102 wording is copyrighted, so the appendices are the
plant's own procedure, in our words. Reference URLs point at public pages used for
structure and conventions only. Code lists (ISO 3166, ISO 4217, HS, UN/CEFACT units)
are used as data.

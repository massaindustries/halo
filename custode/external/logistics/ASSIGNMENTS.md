# Logistics case-agent brief — read this, then do your batch

Authoritative files to read first, in this order (all in this dir):
1. `BRIEF.md` — document shape, references, gold rules, scenario tags, "never print the answer".
2. `schema.json` — queue field order and enums (the gate enforces these).
3. `taxonomy.json` — scenario_class / scenario_tag vocabulary.
4. `gate.py` — the machine check your case must pass.
5. `cases/bol/bol-0001.json` — an accepted case, for style.

For each assigned case:
- Websearch / webfetch 2-6 REAL sources on the artifact. Take structure, field names and conventions only; never copy sentences. The `## Appendix` must be the plant's own rule, written in your own words.
- Write exactly ONE JSON file at the given path, with keys exactly:
  `id, queue, scenario_class, scenario_tag, document, query, trap, references, gold`.
- `document`: markdown, 1600-1900 words (hard wall 2500), >=2 markdown tables, and an `## Appendix` stating the precedence / tolerance / unit rule that decides the hard part. NEVER print the answer: no `status:` / `result:` / `disposition:` / `change class:` next to its field name.
- `gold`: every schema field in schema order; each `{value, source, confidence}`. A non-null `source` must be an exact substring printed in the document (>=8 chars). Null only if the field is nullable and genuinely undecided, with a >=15-char reason. Enums are never null — use the schema's abstention member. Confidence: 0.97 printed / 0.85 derived-by-stated-rule / 0.75 disambiguated / 0.05 null.
- Conventions: dates YYYY-MM-DD, currency ISO 4217, country ISO 3166-1 alpha-2, HS 6 digits, canonical units.
- `references`: >=2 entries, real https URLs, each with a `borrowed` sentence (>=15 chars). `query`: one sentence (>=6 words). `trap`: one sentence (>=8 words).
- Verify each case: from this dir run `python gate.py --case <path>` and fix until it prints `"fails": []`.

Reply with exactly one line per case: `<id> PASS` or `<id> FAIL <reason>`.

Total missing in logistics: 52  |  Batches: 18

## Batches

### Batch 1
- `cases/customs/customs-0006.json`  queue=customs  class=real_fault  tag=missing_page
- `cases/customs/customs-0007.json`  queue=customs  class=real_fault  tag=wrong_part_number
- `cases/customs/customs-0008.json`  queue=customs  class=real_fault  tag=duplicate_copy

### Batch 2
- `cases/customs/customs-0009.json`  queue=customs  class=controlled  tag=adjacent_digit
- `cases/customs/customs-0010.json`  queue=customs  class=controlled  tag=ambiguous_unit
- `cases/customs/customs-0015.json`  queue=customs  class=clean  tag=clean_narrative

### Batch 3
- `cases/customs/customs-0017.json`  queue=customs  class=real_fault  tag=superseded_revision
- `cases/customs/customs-0018.json`  queue=customs  class=real_fault  tag=conflicting_sources
- `cases/customs/customs-0019.json`  queue=customs  class=real_fault  tag=missing_page

### Batch 4
- `cases/customs/customs-0020.json`  queue=customs  class=real_fault  tag=wrong_part_number
- `cases/customs/customs-0022.json`  queue=customs  class=controlled  tag=adjacent_digit
- `cases/customs/customs-0023.json`  queue=customs  class=controlled  tag=ambiguous_unit

### Batch 5
- `cases/customs/customs-0024.json`  queue=customs  class=controlled  tag=illegible_stamp
- `cases/customs/customs-0025.json`  queue=customs  class=controlled  tag=lookalike_part
- `cases/customs/customs-0026.json`  queue=customs  class=compound  tag=compound

### Batch 6
- `cases/customs/customs-0028.json`  queue=customs  class=clean  tag=clean_narrative
- `cases/customs/customs-0029.json`  queue=customs  class=clean  tag=clean_multipage
- `cases/customs/customs-0030.json`  queue=customs  class=real_fault  tag=superseded_revision

### Batch 7
- `cases/customs/customs-0032.json`  queue=customs  class=real_fault  tag=missing_page
- `cases/customs/customs-0033.json`  queue=customs  class=real_fault  tag=wrong_part_number
- `cases/customs/customs-0034.json`  queue=customs  class=real_fault  tag=duplicate_copy

### Batch 8
- `cases/customs/customs-0035.json`  queue=customs  class=controlled  tag=adjacent_digit
- `cases/customs/customs-0037.json`  queue=customs  class=compound  tag=compound
- `cases/customs/customs-0038.json`  queue=customs  class=clean  tag=clean_structured

### Batch 9
- `cases/customs/customs-0039.json`  queue=customs  class=clean  tag=clean_narrative
- `cases/customs/customs-0040.json`  queue=customs  class=clean  tag=clean_multipage
- `cases/customs/customs-0047.json`  queue=customs  class=clean  tag=clean_multipage

### Batch 10
- `cases/customs/customs-0048.json`  queue=customs  class=clean  tag=clean_structured
- `cases/customs/customs-0049.json`  queue=customs  class=clean  tag=clean_narrative
- `cases/customs/customs-0050.json`  queue=customs  class=clean  tag=clean_multipage

### Batch 11
- `cases/pod/pod-0007.json`  queue=pod  class=real_fault  tag=wrong_part_number
- `cases/pod/pod-0008.json`  queue=pod  class=real_fault  tag=duplicate_copy
- `cases/pod/pod-0009.json`  queue=pod  class=controlled  tag=adjacent_digit

### Batch 12
- `cases/pod/pod-0010.json`  queue=pod  class=controlled  tag=ambiguous_unit
- `cases/pod/pod-0012.json`  queue=pod  class=controlled  tag=lookalike_part
- `cases/pod/pod-0013.json`  queue=pod  class=compound  tag=compound

### Batch 13
- `cases/pod/pod-0014.json`  queue=pod  class=clean  tag=clean_structured
- `cases/pod/pod-0015.json`  queue=pod  class=clean  tag=clean_narrative
- `cases/pod/pod-0018.json`  queue=pod  class=real_fault  tag=conflicting_sources

### Batch 14
- `cases/pod/pod-0019.json`  queue=pod  class=real_fault  tag=missing_page
- `cases/pod/pod-0020.json`  queue=pod  class=real_fault  tag=wrong_part_number
- `cases/pod/pod-0044.json`  queue=pod  class=compound  tag=compound

### Batch 15
- `cases/pod/pod-0045.json`  queue=pod  class=clean  tag=clean_structured
- `cases/warehouse/warehouse-0018.json`  queue=warehouse  class=real_fault  tag=conflicting_sources
- `cases/warehouse/warehouse-0019.json`  queue=warehouse  class=real_fault  tag=missing_page

### Batch 16
- `cases/warehouse/warehouse-0020.json`  queue=warehouse  class=real_fault  tag=wrong_part_number
- `cases/warehouse/warehouse-0038.json`  queue=warehouse  class=clean  tag=clean_structured
- `cases/warehouse/warehouse-0039.json`  queue=warehouse  class=clean  tag=clean_narrative

### Batch 17
- `cases/warehouse/warehouse-0040.json`  queue=warehouse  class=clean  tag=clean_multipage
- `cases/warehouse/warehouse-0048.json`  queue=warehouse  class=clean  tag=clean_structured
- `cases/warehouse/warehouse-0049.json`  queue=warehouse  class=clean  tag=clean_narrative

### Batch 18
- `cases/warehouse/warehouse-0050.json`  queue=warehouse  class=clean  tag=clean_multipage

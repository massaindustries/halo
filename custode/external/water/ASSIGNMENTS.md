# water case-agent brief — read this, then do your batch

Authoritative files to read first, in this order (all in this dir):
1. `BRIEF.md` — document shape, references, gold rules, scenario tags, "never print the answer".
2. `schema.json` — queue field order and enums (the gate enforces these).
3. `taxonomy.json` — scenario_class / scenario_tag vocabulary.
4. `gate.py` — the machine check your case must pass.
5. The first accepted case you can find under `cases/` — for style.

For each assigned case:
- Websearch / webfetch 2-6 REAL sources on the artifact. Take structure, field names and conventions only; never copy sentences. The `## Appendix` must be the plant's own rule, written in your own words.
- Write exactly ONE JSON file at the given path, with keys exactly:
  `id, queue, scenario_class, scenario_tag, document, query, trap, references, gold`.
- `document`: markdown, 1600-1900 words (hard wall 2500), >=2 markdown tables, and an `## Appendix` stating the precedence / tolerance / unit rule that decides the hard part. NEVER print the answer: no `status:` / `result:` / `disposition:` / `change class:` next to its field name.
- `gold`: every schema field in schema order; each `{value, source, confidence}`. A non-null `source` must be an exact substring printed in the document (>=8 chars). Null only if the field is nullable and genuinely undecided, with a >=15-char reason. Enums are never null — use the schema's abstention member. Confidence: 0.97 printed / 0.85 derived-by-stated-rule / 0.75 disambiguated / 0.05 null.
- Conventions: dates YYYY-MM-DD, currency ISO 4217, country ISO 3166-1 alpha-2, canonical units. Match the conventions of the accepted cases in this domain.
- `references`: >=2 entries, real https URLs, each with a `borrowed` sentence (>=15 chars). `query`: one sentence (>=6 words). `trap`: one sentence (>=8 words).
- Verify each case: from this dir run `python gate.py --case <path>` and fix until it prints `"fails": []`.

Reply with exactly one line per case: `<id> PASS` or `<id> FAIL <reason>`.

Total missing in water: 286  |  Batches: 96

## Batches

### Batch 1
- `cases/compliance/compliance-0001.json`  queue=compliance  class=clean  tag=clean_structured
- `cases/compliance/compliance-0002.json`  queue=compliance  class=clean  tag=clean_narrative
- `cases/compliance/compliance-0003.json`  queue=compliance  class=clean  tag=clean_multipage

### Batch 2
- `cases/compliance/compliance-0004.json`  queue=compliance  class=real_fault  tag=superseded_revision
- `cases/compliance/compliance-0005.json`  queue=compliance  class=real_fault  tag=conflicting_sources
- `cases/compliance/compliance-0006.json`  queue=compliance  class=real_fault  tag=missing_page

### Batch 3
- `cases/compliance/compliance-0007.json`  queue=compliance  class=real_fault  tag=wrong_part_number
- `cases/compliance/compliance-0008.json`  queue=compliance  class=real_fault  tag=duplicate_copy
- `cases/compliance/compliance-0009.json`  queue=compliance  class=controlled  tag=adjacent_digit

### Batch 4
- `cases/compliance/compliance-0010.json`  queue=compliance  class=controlled  tag=ambiguous_unit
- `cases/compliance/compliance-0011.json`  queue=compliance  class=controlled  tag=illegible_stamp
- `cases/compliance/compliance-0012.json`  queue=compliance  class=controlled  tag=lookalike_part

### Batch 5
- `cases/compliance/compliance-0013.json`  queue=compliance  class=compound  tag=compound
- `cases/compliance/compliance-0014.json`  queue=compliance  class=clean  tag=clean_structured
- `cases/compliance/compliance-0015.json`  queue=compliance  class=clean  tag=clean_narrative

### Batch 6
- `cases/compliance/compliance-0016.json`  queue=compliance  class=clean  tag=clean_multipage
- `cases/compliance/compliance-0017.json`  queue=compliance  class=real_fault  tag=superseded_revision
- `cases/compliance/compliance-0018.json`  queue=compliance  class=real_fault  tag=conflicting_sources

### Batch 7
- `cases/compliance/compliance-0019.json`  queue=compliance  class=real_fault  tag=missing_page
- `cases/compliance/compliance-0020.json`  queue=compliance  class=real_fault  tag=wrong_part_number
- `cases/compliance/compliance-0021.json`  queue=compliance  class=real_fault  tag=duplicate_copy

### Batch 8
- `cases/compliance/compliance-0022.json`  queue=compliance  class=controlled  tag=adjacent_digit
- `cases/compliance/compliance-0023.json`  queue=compliance  class=controlled  tag=ambiguous_unit
- `cases/compliance/compliance-0024.json`  queue=compliance  class=controlled  tag=illegible_stamp

### Batch 9
- `cases/compliance/compliance-0025.json`  queue=compliance  class=controlled  tag=lookalike_part
- `cases/compliance/compliance-0026.json`  queue=compliance  class=compound  tag=compound
- `cases/compliance/compliance-0027.json`  queue=compliance  class=clean  tag=clean_structured

### Batch 10
- `cases/compliance/compliance-0028.json`  queue=compliance  class=clean  tag=clean_narrative
- `cases/compliance/compliance-0029.json`  queue=compliance  class=clean  tag=clean_multipage
- `cases/compliance/compliance-0030.json`  queue=compliance  class=real_fault  tag=superseded_revision

### Batch 11
- `cases/compliance/compliance-0032.json`  queue=compliance  class=real_fault  tag=missing_page
- `cases/compliance/compliance-0033.json`  queue=compliance  class=real_fault  tag=wrong_part_number
- `cases/compliance/compliance-0034.json`  queue=compliance  class=real_fault  tag=duplicate_copy

### Batch 12
- `cases/compliance/compliance-0035.json`  queue=compliance  class=controlled  tag=adjacent_digit
- `cases/compliance/compliance-0036.json`  queue=compliance  class=controlled  tag=ambiguous_unit
- `cases/compliance/compliance-0037.json`  queue=compliance  class=compound  tag=compound

### Batch 13
- `cases/compliance/compliance-0038.json`  queue=compliance  class=clean  tag=clean_structured
- `cases/compliance/compliance-0039.json`  queue=compliance  class=clean  tag=clean_narrative
- `cases/compliance/compliance-0040.json`  queue=compliance  class=clean  tag=clean_multipage

### Batch 14
- `cases/compliance/compliance-0041.json`  queue=compliance  class=real_fault  tag=superseded_revision
- `cases/compliance/compliance-0042.json`  queue=compliance  class=real_fault  tag=conflicting_sources
- `cases/compliance/compliance-0043.json`  queue=compliance  class=real_fault  tag=missing_page

### Batch 15
- `cases/compliance/compliance-0044.json`  queue=compliance  class=compound  tag=compound
- `cases/compliance/compliance-0045.json`  queue=compliance  class=clean  tag=clean_structured
- `cases/compliance/compliance-0046.json`  queue=compliance  class=clean  tag=clean_narrative

### Batch 16
- `cases/compliance/compliance-0047.json`  queue=compliance  class=clean  tag=clean_multipage
- `cases/compliance/compliance-0048.json`  queue=compliance  class=clean  tag=clean_structured
- `cases/compliance/compliance-0049.json`  queue=compliance  class=clean  tag=clean_narrative

### Batch 17
- `cases/compliance/compliance-0050.json`  queue=compliance  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0001.json`  queue=discharge  class=clean  tag=clean_structured
- `cases/discharge/discharge-0002.json`  queue=discharge  class=clean  tag=clean_narrative

### Batch 18
- `cases/discharge/discharge-0003.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0004.json`  queue=discharge  class=real_fault  tag=superseded_revision
- `cases/discharge/discharge-0005.json`  queue=discharge  class=real_fault  tag=conflicting_sources

### Batch 19
- `cases/discharge/discharge-0006.json`  queue=discharge  class=real_fault  tag=missing_page
- `cases/discharge/discharge-0007.json`  queue=discharge  class=real_fault  tag=wrong_part_number
- `cases/discharge/discharge-0008.json`  queue=discharge  class=real_fault  tag=duplicate_copy

### Batch 20
- `cases/discharge/discharge-0009.json`  queue=discharge  class=controlled  tag=adjacent_digit
- `cases/discharge/discharge-0010.json`  queue=discharge  class=controlled  tag=ambiguous_unit
- `cases/discharge/discharge-0011.json`  queue=discharge  class=controlled  tag=illegible_stamp

### Batch 21
- `cases/discharge/discharge-0012.json`  queue=discharge  class=controlled  tag=lookalike_part
- `cases/discharge/discharge-0013.json`  queue=discharge  class=compound  tag=compound
- `cases/discharge/discharge-0014.json`  queue=discharge  class=clean  tag=clean_structured

### Batch 22
- `cases/discharge/discharge-0015.json`  queue=discharge  class=clean  tag=clean_narrative
- `cases/discharge/discharge-0016.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0017.json`  queue=discharge  class=real_fault  tag=superseded_revision

### Batch 23
- `cases/discharge/discharge-0018.json`  queue=discharge  class=real_fault  tag=conflicting_sources
- `cases/discharge/discharge-0019.json`  queue=discharge  class=real_fault  tag=missing_page
- `cases/discharge/discharge-0020.json`  queue=discharge  class=real_fault  tag=wrong_part_number

### Batch 24
- `cases/discharge/discharge-0021.json`  queue=discharge  class=real_fault  tag=duplicate_copy
- `cases/discharge/discharge-0022.json`  queue=discharge  class=controlled  tag=adjacent_digit
- `cases/discharge/discharge-0023.json`  queue=discharge  class=controlled  tag=ambiguous_unit

### Batch 25
- `cases/discharge/discharge-0024.json`  queue=discharge  class=controlled  tag=illegible_stamp
- `cases/discharge/discharge-0025.json`  queue=discharge  class=controlled  tag=lookalike_part
- `cases/discharge/discharge-0027.json`  queue=discharge  class=clean  tag=clean_structured

### Batch 26
- `cases/discharge/discharge-0028.json`  queue=discharge  class=clean  tag=clean_narrative
- `cases/discharge/discharge-0029.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0030.json`  queue=discharge  class=real_fault  tag=superseded_revision

### Batch 27
- `cases/discharge/discharge-0031.json`  queue=discharge  class=real_fault  tag=conflicting_sources
- `cases/discharge/discharge-0032.json`  queue=discharge  class=real_fault  tag=missing_page
- `cases/discharge/discharge-0033.json`  queue=discharge  class=real_fault  tag=wrong_part_number

### Batch 28
- `cases/discharge/discharge-0034.json`  queue=discharge  class=real_fault  tag=duplicate_copy
- `cases/discharge/discharge-0035.json`  queue=discharge  class=controlled  tag=adjacent_digit
- `cases/discharge/discharge-0036.json`  queue=discharge  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases/discharge/discharge-0037.json`  queue=discharge  class=compound  tag=compound
- `cases/discharge/discharge-0038.json`  queue=discharge  class=clean  tag=clean_structured
- `cases/discharge/discharge-0039.json`  queue=discharge  class=clean  tag=clean_narrative

### Batch 30
- `cases/discharge/discharge-0040.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0041.json`  queue=discharge  class=real_fault  tag=superseded_revision
- `cases/discharge/discharge-0042.json`  queue=discharge  class=real_fault  tag=conflicting_sources

### Batch 31
- `cases/discharge/discharge-0043.json`  queue=discharge  class=real_fault  tag=missing_page
- `cases/discharge/discharge-0044.json`  queue=discharge  class=compound  tag=compound
- `cases/discharge/discharge-0045.json`  queue=discharge  class=clean  tag=clean_structured

### Batch 32
- `cases/discharge/discharge-0046.json`  queue=discharge  class=clean  tag=clean_narrative
- `cases/discharge/discharge-0047.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/discharge/discharge-0048.json`  queue=discharge  class=clean  tag=clean_structured

### Batch 33
- `cases/discharge/discharge-0049.json`  queue=discharge  class=clean  tag=clean_narrative
- `cases/discharge/discharge-0050.json`  queue=discharge  class=clean  tag=clean_multipage
- `cases/dosing/dosing-0001.json`  queue=dosing  class=clean  tag=clean_structured

### Batch 34
- `cases/dosing/dosing-0002.json`  queue=dosing  class=clean  tag=clean_narrative
- `cases/dosing/dosing-0003.json`  queue=dosing  class=clean  tag=clean_multipage
- `cases/dosing/dosing-0004.json`  queue=dosing  class=real_fault  tag=superseded_revision

### Batch 35
- `cases/dosing/dosing-0005.json`  queue=dosing  class=real_fault  tag=conflicting_sources
- `cases/dosing/dosing-0006.json`  queue=dosing  class=real_fault  tag=missing_page
- `cases/dosing/dosing-0007.json`  queue=dosing  class=real_fault  tag=wrong_part_number

### Batch 36
- `cases/dosing/dosing-0008.json`  queue=dosing  class=real_fault  tag=duplicate_copy
- `cases/dosing/dosing-0009.json`  queue=dosing  class=controlled  tag=adjacent_digit
- `cases/dosing/dosing-0010.json`  queue=dosing  class=controlled  tag=ambiguous_unit

### Batch 37
- `cases/dosing/dosing-0011.json`  queue=dosing  class=controlled  tag=illegible_stamp
- `cases/dosing/dosing-0012.json`  queue=dosing  class=controlled  tag=lookalike_part
- `cases/dosing/dosing-0013.json`  queue=dosing  class=compound  tag=compound

### Batch 38
- `cases/dosing/dosing-0014.json`  queue=dosing  class=clean  tag=clean_structured
- `cases/dosing/dosing-0015.json`  queue=dosing  class=clean  tag=clean_narrative
- `cases/dosing/dosing-0016.json`  queue=dosing  class=clean  tag=clean_multipage

### Batch 39
- `cases/dosing/dosing-0017.json`  queue=dosing  class=real_fault  tag=superseded_revision
- `cases/dosing/dosing-0018.json`  queue=dosing  class=real_fault  tag=conflicting_sources
- `cases/dosing/dosing-0019.json`  queue=dosing  class=real_fault  tag=missing_page

### Batch 40
- `cases/dosing/dosing-0020.json`  queue=dosing  class=real_fault  tag=wrong_part_number
- `cases/dosing/dosing-0021.json`  queue=dosing  class=real_fault  tag=duplicate_copy
- `cases/dosing/dosing-0022.json`  queue=dosing  class=controlled  tag=adjacent_digit

### Batch 41
- `cases/dosing/dosing-0023.json`  queue=dosing  class=controlled  tag=ambiguous_unit
- `cases/dosing/dosing-0024.json`  queue=dosing  class=controlled  tag=illegible_stamp
- `cases/dosing/dosing-0025.json`  queue=dosing  class=controlled  tag=lookalike_part

### Batch 42
- `cases/dosing/dosing-0026.json`  queue=dosing  class=compound  tag=compound
- `cases/dosing/dosing-0027.json`  queue=dosing  class=clean  tag=clean_structured
- `cases/dosing/dosing-0028.json`  queue=dosing  class=clean  tag=clean_narrative

### Batch 43
- `cases/dosing/dosing-0029.json`  queue=dosing  class=clean  tag=clean_multipage
- `cases/dosing/dosing-0030.json`  queue=dosing  class=real_fault  tag=superseded_revision
- `cases/dosing/dosing-0031.json`  queue=dosing  class=real_fault  tag=conflicting_sources

### Batch 44
- `cases/dosing/dosing-0032.json`  queue=dosing  class=real_fault  tag=missing_page
- `cases/dosing/dosing-0033.json`  queue=dosing  class=real_fault  tag=wrong_part_number
- `cases/dosing/dosing-0034.json`  queue=dosing  class=real_fault  tag=duplicate_copy

### Batch 45
- `cases/dosing/dosing-0035.json`  queue=dosing  class=controlled  tag=adjacent_digit
- `cases/dosing/dosing-0036.json`  queue=dosing  class=controlled  tag=ambiguous_unit
- `cases/dosing/dosing-0037.json`  queue=dosing  class=compound  tag=compound

### Batch 46
- `cases/dosing/dosing-0038.json`  queue=dosing  class=clean  tag=clean_structured
- `cases/dosing/dosing-0039.json`  queue=dosing  class=clean  tag=clean_narrative
- `cases/dosing/dosing-0040.json`  queue=dosing  class=clean  tag=clean_multipage

### Batch 47
- `cases/dosing/dosing-0041.json`  queue=dosing  class=real_fault  tag=superseded_revision
- `cases/dosing/dosing-0042.json`  queue=dosing  class=real_fault  tag=conflicting_sources
- `cases/dosing/dosing-0043.json`  queue=dosing  class=real_fault  tag=missing_page

### Batch 48
- `cases/dosing/dosing-0044.json`  queue=dosing  class=compound  tag=compound
- `cases/dosing/dosing-0045.json`  queue=dosing  class=clean  tag=clean_structured
- `cases/dosing/dosing-0046.json`  queue=dosing  class=clean  tag=clean_narrative

### Batch 49
- `cases/dosing/dosing-0047.json`  queue=dosing  class=clean  tag=clean_multipage
- `cases/dosing/dosing-0048.json`  queue=dosing  class=clean  tag=clean_structured
- `cases/dosing/dosing-0049.json`  queue=dosing  class=clean  tag=clean_narrative

### Batch 50
- `cases/dosing/dosing-0050.json`  queue=dosing  class=clean  tag=clean_multipage
- `cases/leak/leak-0001.json`  queue=leak  class=clean  tag=clean_structured
- `cases/leak/leak-0002.json`  queue=leak  class=clean  tag=clean_narrative

### Batch 51
- `cases/leak/leak-0003.json`  queue=leak  class=clean  tag=clean_multipage
- `cases/leak/leak-0004.json`  queue=leak  class=real_fault  tag=superseded_revision
- `cases/leak/leak-0005.json`  queue=leak  class=real_fault  tag=conflicting_sources

### Batch 52
- `cases/leak/leak-0006.json`  queue=leak  class=real_fault  tag=missing_page
- `cases/leak/leak-0007.json`  queue=leak  class=real_fault  tag=wrong_part_number
- `cases/leak/leak-0008.json`  queue=leak  class=real_fault  tag=duplicate_copy

### Batch 53
- `cases/leak/leak-0009.json`  queue=leak  class=controlled  tag=adjacent_digit
- `cases/leak/leak-0010.json`  queue=leak  class=controlled  tag=ambiguous_unit
- `cases/leak/leak-0011.json`  queue=leak  class=controlled  tag=illegible_stamp

### Batch 54
- `cases/leak/leak-0012.json`  queue=leak  class=controlled  tag=lookalike_part
- `cases/leak/leak-0013.json`  queue=leak  class=compound  tag=compound
- `cases/leak/leak-0014.json`  queue=leak  class=clean  tag=clean_structured

### Batch 55
- `cases/leak/leak-0015.json`  queue=leak  class=clean  tag=clean_narrative
- `cases/leak/leak-0016.json`  queue=leak  class=clean  tag=clean_multipage
- `cases/leak/leak-0017.json`  queue=leak  class=real_fault  tag=superseded_revision

### Batch 56
- `cases/leak/leak-0018.json`  queue=leak  class=real_fault  tag=conflicting_sources
- `cases/leak/leak-0019.json`  queue=leak  class=real_fault  tag=missing_page
- `cases/leak/leak-0020.json`  queue=leak  class=real_fault  tag=wrong_part_number

### Batch 57
- `cases/leak/leak-0021.json`  queue=leak  class=real_fault  tag=duplicate_copy
- `cases/leak/leak-0022.json`  queue=leak  class=controlled  tag=adjacent_digit
- `cases/leak/leak-0023.json`  queue=leak  class=controlled  tag=ambiguous_unit

### Batch 58
- `cases/leak/leak-0024.json`  queue=leak  class=controlled  tag=illegible_stamp
- `cases/leak/leak-0025.json`  queue=leak  class=controlled  tag=lookalike_part
- `cases/leak/leak-0026.json`  queue=leak  class=compound  tag=compound

### Batch 59
- `cases/leak/leak-0027.json`  queue=leak  class=clean  tag=clean_structured
- `cases/leak/leak-0028.json`  queue=leak  class=clean  tag=clean_narrative
- `cases/leak/leak-0029.json`  queue=leak  class=clean  tag=clean_multipage

### Batch 60
- `cases/leak/leak-0030.json`  queue=leak  class=real_fault  tag=superseded_revision
- `cases/leak/leak-0031.json`  queue=leak  class=real_fault  tag=conflicting_sources
- `cases/leak/leak-0032.json`  queue=leak  class=real_fault  tag=missing_page

### Batch 61
- `cases/leak/leak-0033.json`  queue=leak  class=real_fault  tag=wrong_part_number
- `cases/leak/leak-0034.json`  queue=leak  class=real_fault  tag=duplicate_copy
- `cases/leak/leak-0035.json`  queue=leak  class=controlled  tag=adjacent_digit

### Batch 62
- `cases/leak/leak-0036.json`  queue=leak  class=controlled  tag=ambiguous_unit
- `cases/leak/leak-0037.json`  queue=leak  class=compound  tag=compound
- `cases/leak/leak-0038.json`  queue=leak  class=clean  tag=clean_structured

### Batch 63
- `cases/leak/leak-0039.json`  queue=leak  class=clean  tag=clean_narrative
- `cases/leak/leak-0040.json`  queue=leak  class=clean  tag=clean_multipage
- `cases/leak/leak-0041.json`  queue=leak  class=real_fault  tag=superseded_revision

### Batch 64
- `cases/leak/leak-0042.json`  queue=leak  class=real_fault  tag=conflicting_sources
- `cases/leak/leak-0043.json`  queue=leak  class=real_fault  tag=missing_page
- `cases/leak/leak-0044.json`  queue=leak  class=compound  tag=compound

### Batch 65
- `cases/leak/leak-0045.json`  queue=leak  class=clean  tag=clean_structured
- `cases/leak/leak-0046.json`  queue=leak  class=clean  tag=clean_narrative
- `cases/leak/leak-0047.json`  queue=leak  class=clean  tag=clean_multipage

### Batch 66
- `cases/leak/leak-0048.json`  queue=leak  class=clean  tag=clean_structured
- `cases/leak/leak-0049.json`  queue=leak  class=clean  tag=clean_narrative
- `cases/leak/leak-0050.json`  queue=leak  class=clean  tag=clean_multipage

### Batch 67
- `cases/plantlog/plantlog-0001.json`  queue=plantlog  class=clean  tag=clean_structured
- `cases/plantlog/plantlog-0002.json`  queue=plantlog  class=clean  tag=clean_narrative
- `cases/plantlog/plantlog-0003.json`  queue=plantlog  class=clean  tag=clean_multipage

### Batch 68
- `cases/plantlog/plantlog-0004.json`  queue=plantlog  class=real_fault  tag=superseded_revision
- `cases/plantlog/plantlog-0005.json`  queue=plantlog  class=real_fault  tag=conflicting_sources
- `cases/plantlog/plantlog-0006.json`  queue=plantlog  class=real_fault  tag=missing_page

### Batch 69
- `cases/plantlog/plantlog-0007.json`  queue=plantlog  class=real_fault  tag=wrong_part_number
- `cases/plantlog/plantlog-0008.json`  queue=plantlog  class=real_fault  tag=duplicate_copy
- `cases/plantlog/plantlog-0009.json`  queue=plantlog  class=controlled  tag=adjacent_digit

### Batch 70
- `cases/plantlog/plantlog-0010.json`  queue=plantlog  class=controlled  tag=ambiguous_unit
- `cases/plantlog/plantlog-0011.json`  queue=plantlog  class=controlled  tag=illegible_stamp
- `cases/plantlog/plantlog-0012.json`  queue=plantlog  class=controlled  tag=lookalike_part

### Batch 71
- `cases/plantlog/plantlog-0013.json`  queue=plantlog  class=compound  tag=compound
- `cases/plantlog/plantlog-0014.json`  queue=plantlog  class=clean  tag=clean_structured
- `cases/plantlog/plantlog-0015.json`  queue=plantlog  class=clean  tag=clean_narrative

### Batch 72
- `cases/plantlog/plantlog-0016.json`  queue=plantlog  class=clean  tag=clean_multipage
- `cases/plantlog/plantlog-0017.json`  queue=plantlog  class=real_fault  tag=superseded_revision
- `cases/plantlog/plantlog-0018.json`  queue=plantlog  class=real_fault  tag=conflicting_sources

### Batch 73
- `cases/plantlog/plantlog-0019.json`  queue=plantlog  class=real_fault  tag=missing_page
- `cases/plantlog/plantlog-0020.json`  queue=plantlog  class=real_fault  tag=wrong_part_number
- `cases/plantlog/plantlog-0021.json`  queue=plantlog  class=real_fault  tag=duplicate_copy

### Batch 74
- `cases/plantlog/plantlog-0022.json`  queue=plantlog  class=controlled  tag=adjacent_digit
- `cases/plantlog/plantlog-0023.json`  queue=plantlog  class=controlled  tag=ambiguous_unit
- `cases/plantlog/plantlog-0024.json`  queue=plantlog  class=controlled  tag=illegible_stamp

### Batch 75
- `cases/plantlog/plantlog-0025.json`  queue=plantlog  class=controlled  tag=lookalike_part
- `cases/plantlog/plantlog-0026.json`  queue=plantlog  class=compound  tag=compound
- `cases/plantlog/plantlog-0027.json`  queue=plantlog  class=clean  tag=clean_structured

### Batch 76
- `cases/plantlog/plantlog-0028.json`  queue=plantlog  class=clean  tag=clean_narrative
- `cases/plantlog/plantlog-0029.json`  queue=plantlog  class=clean  tag=clean_multipage
- `cases/plantlog/plantlog-0030.json`  queue=plantlog  class=real_fault  tag=superseded_revision

### Batch 77
- `cases/plantlog/plantlog-0031.json`  queue=plantlog  class=real_fault  tag=conflicting_sources
- `cases/plantlog/plantlog-0032.json`  queue=plantlog  class=real_fault  tag=missing_page
- `cases/plantlog/plantlog-0033.json`  queue=plantlog  class=real_fault  tag=wrong_part_number

### Batch 78
- `cases/plantlog/plantlog-0034.json`  queue=plantlog  class=real_fault  tag=duplicate_copy
- `cases/plantlog/plantlog-0035.json`  queue=plantlog  class=controlled  tag=adjacent_digit
- `cases/plantlog/plantlog-0040.json`  queue=plantlog  class=clean  tag=clean_multipage

### Batch 79
- `cases/plantlog/plantlog-0042.json`  queue=plantlog  class=real_fault  tag=conflicting_sources
- `cases/plantlog/plantlog-0043.json`  queue=plantlog  class=real_fault  tag=missing_page
- `cases/plantlog/plantlog-0044.json`  queue=plantlog  class=compound  tag=compound

### Batch 80
- `cases/plantlog/plantlog-0045.json`  queue=plantlog  class=clean  tag=clean_structured
- `cases/plantlog/plantlog-0047.json`  queue=plantlog  class=clean  tag=clean_multipage
- `cases/plantlog/plantlog-0048.json`  queue=plantlog  class=clean  tag=clean_structured

### Batch 81
- `cases/plantlog/plantlog-0049.json`  queue=plantlog  class=clean  tag=clean_narrative
- `cases/plantlog/plantlog-0050.json`  queue=plantlog  class=clean  tag=clean_multipage
- `cases/quality/quality-0002.json`  queue=quality  class=clean  tag=clean_narrative

### Batch 82
- `cases/quality/quality-0003.json`  queue=quality  class=clean  tag=clean_multipage
- `cases/quality/quality-0004.json`  queue=quality  class=real_fault  tag=superseded_revision
- `cases/quality/quality-0005.json`  queue=quality  class=real_fault  tag=conflicting_sources

### Batch 83
- `cases/quality/quality-0007.json`  queue=quality  class=real_fault  tag=wrong_part_number
- `cases/quality/quality-0008.json`  queue=quality  class=real_fault  tag=duplicate_copy
- `cases/quality/quality-0009.json`  queue=quality  class=controlled  tag=adjacent_digit

### Batch 84
- `cases/quality/quality-0010.json`  queue=quality  class=controlled  tag=ambiguous_unit
- `cases/quality/quality-0011.json`  queue=quality  class=controlled  tag=illegible_stamp
- `cases/quality/quality-0012.json`  queue=quality  class=controlled  tag=lookalike_part

### Batch 85
- `cases/quality/quality-0013.json`  queue=quality  class=compound  tag=compound
- `cases/quality/quality-0014.json`  queue=quality  class=clean  tag=clean_structured
- `cases/quality/quality-0015.json`  queue=quality  class=clean  tag=clean_narrative

### Batch 86
- `cases/quality/quality-0016.json`  queue=quality  class=clean  tag=clean_multipage
- `cases/quality/quality-0017.json`  queue=quality  class=real_fault  tag=superseded_revision
- `cases/quality/quality-0018.json`  queue=quality  class=real_fault  tag=conflicting_sources

### Batch 87
- `cases/quality/quality-0019.json`  queue=quality  class=real_fault  tag=missing_page
- `cases/quality/quality-0020.json`  queue=quality  class=real_fault  tag=wrong_part_number
- `cases/quality/quality-0022.json`  queue=quality  class=controlled  tag=adjacent_digit

### Batch 88
- `cases/quality/quality-0023.json`  queue=quality  class=controlled  tag=ambiguous_unit
- `cases/quality/quality-0024.json`  queue=quality  class=controlled  tag=illegible_stamp
- `cases/quality/quality-0025.json`  queue=quality  class=controlled  tag=lookalike_part

### Batch 89
- `cases/quality/quality-0027.json`  queue=quality  class=clean  tag=clean_structured
- `cases/quality/quality-0028.json`  queue=quality  class=clean  tag=clean_narrative
- `cases/quality/quality-0029.json`  queue=quality  class=clean  tag=clean_multipage

### Batch 90
- `cases/quality/quality-0030.json`  queue=quality  class=real_fault  tag=superseded_revision
- `cases/quality/quality-0032.json`  queue=quality  class=real_fault  tag=missing_page
- `cases/quality/quality-0033.json`  queue=quality  class=real_fault  tag=wrong_part_number

### Batch 91
- `cases/quality/quality-0034.json`  queue=quality  class=real_fault  tag=duplicate_copy
- `cases/quality/quality-0035.json`  queue=quality  class=controlled  tag=adjacent_digit
- `cases/quality/quality-0037.json`  queue=quality  class=compound  tag=compound

### Batch 92
- `cases/quality/quality-0038.json`  queue=quality  class=clean  tag=clean_structured
- `cases/quality/quality-0039.json`  queue=quality  class=clean  tag=clean_narrative
- `cases/quality/quality-0040.json`  queue=quality  class=clean  tag=clean_multipage

### Batch 93
- `cases/quality/quality-0041.json`  queue=quality  class=real_fault  tag=superseded_revision
- `cases/quality/quality-0042.json`  queue=quality  class=real_fault  tag=conflicting_sources
- `cases/quality/quality-0043.json`  queue=quality  class=real_fault  tag=missing_page

### Batch 94
- `cases/quality/quality-0044.json`  queue=quality  class=compound  tag=compound
- `cases/quality/quality-0045.json`  queue=quality  class=clean  tag=clean_structured
- `cases/quality/quality-0046.json`  queue=quality  class=clean  tag=clean_narrative

### Batch 95
- `cases/quality/quality-0047.json`  queue=quality  class=clean  tag=clean_multipage
- `cases/quality/quality-0048.json`  queue=quality  class=clean  tag=clean_structured
- `cases/quality/quality-0049.json`  queue=quality  class=clean  tag=clean_narrative

### Batch 96
- `cases/quality/quality-0050.json`  queue=quality  class=clean  tag=clean_multipage

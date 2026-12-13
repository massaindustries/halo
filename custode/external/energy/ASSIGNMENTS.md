# energy case-agent brief — read this, then do your batch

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

Total missing in energy: 250  |  Batches: 84

## Batches

### Batch 1
- `cases/alarm/alarm-0001.json`  queue=alarm  class=clean  tag=clean_structured
- `cases/alarm/alarm-0002.json`  queue=alarm  class=clean  tag=clean_narrative
- `cases/alarm/alarm-0003.json`  queue=alarm  class=clean  tag=clean_multipage

### Batch 2
- `cases/alarm/alarm-0004.json`  queue=alarm  class=real_fault  tag=superseded_revision
- `cases/alarm/alarm-0005.json`  queue=alarm  class=real_fault  tag=conflicting_sources
- `cases/alarm/alarm-0006.json`  queue=alarm  class=real_fault  tag=missing_page

### Batch 3
- `cases/alarm/alarm-0007.json`  queue=alarm  class=real_fault  tag=wrong_part_number
- `cases/alarm/alarm-0008.json`  queue=alarm  class=real_fault  tag=duplicate_copy
- `cases/alarm/alarm-0009.json`  queue=alarm  class=controlled  tag=adjacent_digit

### Batch 4
- `cases/alarm/alarm-0010.json`  queue=alarm  class=controlled  tag=ambiguous_unit
- `cases/alarm/alarm-0011.json`  queue=alarm  class=controlled  tag=illegible_stamp
- `cases/alarm/alarm-0012.json`  queue=alarm  class=controlled  tag=lookalike_part

### Batch 5
- `cases/alarm/alarm-0013.json`  queue=alarm  class=compound  tag=compound
- `cases/alarm/alarm-0014.json`  queue=alarm  class=clean  tag=clean_structured
- `cases/alarm/alarm-0015.json`  queue=alarm  class=clean  tag=clean_narrative

### Batch 6
- `cases/alarm/alarm-0016.json`  queue=alarm  class=clean  tag=clean_multipage
- `cases/alarm/alarm-0017.json`  queue=alarm  class=real_fault  tag=superseded_revision
- `cases/alarm/alarm-0018.json`  queue=alarm  class=real_fault  tag=conflicting_sources

### Batch 7
- `cases/alarm/alarm-0019.json`  queue=alarm  class=real_fault  tag=missing_page
- `cases/alarm/alarm-0020.json`  queue=alarm  class=real_fault  tag=wrong_part_number
- `cases/alarm/alarm-0021.json`  queue=alarm  class=real_fault  tag=duplicate_copy

### Batch 8
- `cases/alarm/alarm-0022.json`  queue=alarm  class=controlled  tag=adjacent_digit
- `cases/alarm/alarm-0023.json`  queue=alarm  class=controlled  tag=ambiguous_unit
- `cases/alarm/alarm-0024.json`  queue=alarm  class=controlled  tag=illegible_stamp

### Batch 9
- `cases/alarm/alarm-0025.json`  queue=alarm  class=controlled  tag=lookalike_part
- `cases/alarm/alarm-0026.json`  queue=alarm  class=compound  tag=compound
- `cases/alarm/alarm-0027.json`  queue=alarm  class=clean  tag=clean_structured

### Batch 10
- `cases/alarm/alarm-0028.json`  queue=alarm  class=clean  tag=clean_narrative
- `cases/alarm/alarm-0029.json`  queue=alarm  class=clean  tag=clean_multipage
- `cases/alarm/alarm-0030.json`  queue=alarm  class=real_fault  tag=superseded_revision

### Batch 11
- `cases/alarm/alarm-0031.json`  queue=alarm  class=real_fault  tag=conflicting_sources
- `cases/alarm/alarm-0032.json`  queue=alarm  class=real_fault  tag=missing_page
- `cases/alarm/alarm-0033.json`  queue=alarm  class=real_fault  tag=wrong_part_number

### Batch 12
- `cases/alarm/alarm-0034.json`  queue=alarm  class=real_fault  tag=duplicate_copy
- `cases/alarm/alarm-0035.json`  queue=alarm  class=controlled  tag=adjacent_digit
- `cases/alarm/alarm-0036.json`  queue=alarm  class=controlled  tag=ambiguous_unit

### Batch 13
- `cases/alarm/alarm-0037.json`  queue=alarm  class=compound  tag=compound
- `cases/alarm/alarm-0038.json`  queue=alarm  class=clean  tag=clean_structured
- `cases/alarm/alarm-0039.json`  queue=alarm  class=clean  tag=clean_narrative

### Batch 14
- `cases/alarm/alarm-0040.json`  queue=alarm  class=clean  tag=clean_multipage
- `cases/alarm/alarm-0041.json`  queue=alarm  class=real_fault  tag=superseded_revision
- `cases/alarm/alarm-0042.json`  queue=alarm  class=real_fault  tag=conflicting_sources

### Batch 15
- `cases/alarm/alarm-0043.json`  queue=alarm  class=real_fault  tag=missing_page
- `cases/alarm/alarm-0044.json`  queue=alarm  class=compound  tag=compound
- `cases/alarm/alarm-0045.json`  queue=alarm  class=clean  tag=clean_structured

### Batch 16
- `cases/alarm/alarm-0046.json`  queue=alarm  class=clean  tag=clean_narrative
- `cases/alarm/alarm-0047.json`  queue=alarm  class=clean  tag=clean_multipage
- `cases/alarm/alarm-0048.json`  queue=alarm  class=clean  tag=clean_structured

### Batch 17
- `cases/alarm/alarm-0049.json`  queue=alarm  class=clean  tag=clean_narrative
- `cases/alarm/alarm-0050.json`  queue=alarm  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0001.json`  queue=emissions  class=clean  tag=clean_structured

### Batch 18
- `cases/emissions/emissions-0002.json`  queue=emissions  class=clean  tag=clean_narrative
- `cases/emissions/emissions-0003.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0004.json`  queue=emissions  class=real_fault  tag=superseded_revision

### Batch 19
- `cases/emissions/emissions-0005.json`  queue=emissions  class=real_fault  tag=conflicting_sources
- `cases/emissions/emissions-0006.json`  queue=emissions  class=real_fault  tag=missing_page
- `cases/emissions/emissions-0007.json`  queue=emissions  class=real_fault  tag=wrong_part_number

### Batch 20
- `cases/emissions/emissions-0008.json`  queue=emissions  class=real_fault  tag=duplicate_copy
- `cases/emissions/emissions-0009.json`  queue=emissions  class=controlled  tag=adjacent_digit
- `cases/emissions/emissions-0010.json`  queue=emissions  class=controlled  tag=ambiguous_unit

### Batch 21
- `cases/emissions/emissions-0012.json`  queue=emissions  class=controlled  tag=lookalike_part
- `cases/emissions/emissions-0013.json`  queue=emissions  class=compound  tag=compound
- `cases/emissions/emissions-0014.json`  queue=emissions  class=clean  tag=clean_structured

### Batch 22
- `cases/emissions/emissions-0015.json`  queue=emissions  class=clean  tag=clean_narrative
- `cases/emissions/emissions-0016.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0017.json`  queue=emissions  class=real_fault  tag=superseded_revision

### Batch 23
- `cases/emissions/emissions-0018.json`  queue=emissions  class=real_fault  tag=conflicting_sources
- `cases/emissions/emissions-0019.json`  queue=emissions  class=real_fault  tag=missing_page
- `cases/emissions/emissions-0020.json`  queue=emissions  class=real_fault  tag=wrong_part_number

### Batch 24
- `cases/emissions/emissions-0021.json`  queue=emissions  class=real_fault  tag=duplicate_copy
- `cases/emissions/emissions-0022.json`  queue=emissions  class=controlled  tag=adjacent_digit
- `cases/emissions/emissions-0023.json`  queue=emissions  class=controlled  tag=ambiguous_unit

### Batch 25
- `cases/emissions/emissions-0024.json`  queue=emissions  class=controlled  tag=illegible_stamp
- `cases/emissions/emissions-0025.json`  queue=emissions  class=controlled  tag=lookalike_part
- `cases/emissions/emissions-0028.json`  queue=emissions  class=clean  tag=clean_narrative

### Batch 26
- `cases/emissions/emissions-0029.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0030.json`  queue=emissions  class=real_fault  tag=superseded_revision
- `cases/emissions/emissions-0033.json`  queue=emissions  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases/emissions/emissions-0034.json`  queue=emissions  class=real_fault  tag=duplicate_copy
- `cases/emissions/emissions-0035.json`  queue=emissions  class=controlled  tag=adjacent_digit
- `cases/emissions/emissions-0036.json`  queue=emissions  class=controlled  tag=ambiguous_unit

### Batch 28
- `cases/emissions/emissions-0037.json`  queue=emissions  class=compound  tag=compound
- `cases/emissions/emissions-0038.json`  queue=emissions  class=clean  tag=clean_structured
- `cases/emissions/emissions-0039.json`  queue=emissions  class=clean  tag=clean_narrative

### Batch 29
- `cases/emissions/emissions-0040.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0042.json`  queue=emissions  class=real_fault  tag=conflicting_sources
- `cases/emissions/emissions-0043.json`  queue=emissions  class=real_fault  tag=missing_page

### Batch 30
- `cases/emissions/emissions-0044.json`  queue=emissions  class=compound  tag=compound
- `cases/emissions/emissions-0045.json`  queue=emissions  class=clean  tag=clean_structured
- `cases/emissions/emissions-0046.json`  queue=emissions  class=clean  tag=clean_narrative

### Batch 31
- `cases/emissions/emissions-0047.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/emissions/emissions-0048.json`  queue=emissions  class=clean  tag=clean_structured
- `cases/emissions/emissions-0049.json`  queue=emissions  class=clean  tag=clean_narrative

### Batch 32
- `cases/emissions/emissions-0050.json`  queue=emissions  class=clean  tag=clean_multipage
- `cases/meter/meter-0001.json`  queue=meter  class=clean  tag=clean_structured
- `cases/meter/meter-0002.json`  queue=meter  class=clean  tag=clean_narrative

### Batch 33
- `cases/meter/meter-0003.json`  queue=meter  class=clean  tag=clean_multipage
- `cases/meter/meter-0004.json`  queue=meter  class=real_fault  tag=superseded_revision
- `cases/meter/meter-0005.json`  queue=meter  class=real_fault  tag=conflicting_sources

### Batch 34
- `cases/meter/meter-0011.json`  queue=meter  class=controlled  tag=illegible_stamp
- `cases/meter/meter-0012.json`  queue=meter  class=controlled  tag=lookalike_part
- `cases/meter/meter-0013.json`  queue=meter  class=compound  tag=compound

### Batch 35
- `cases/meter/meter-0014.json`  queue=meter  class=clean  tag=clean_structured
- `cases/meter/meter-0015.json`  queue=meter  class=clean  tag=clean_narrative
- `cases/meter/meter-0017.json`  queue=meter  class=real_fault  tag=superseded_revision

### Batch 36
- `cases/meter/meter-0018.json`  queue=meter  class=real_fault  tag=conflicting_sources
- `cases/meter/meter-0019.json`  queue=meter  class=real_fault  tag=missing_page
- `cases/meter/meter-0020.json`  queue=meter  class=real_fault  tag=wrong_part_number

### Batch 37
- `cases/meter/meter-0024.json`  queue=meter  class=controlled  tag=illegible_stamp
- `cases/meter/meter-0025.json`  queue=meter  class=controlled  tag=lookalike_part
- `cases/meter/meter-0027.json`  queue=meter  class=clean  tag=clean_structured

### Batch 38
- `cases/meter/meter-0028.json`  queue=meter  class=clean  tag=clean_narrative
- `cases/meter/meter-0029.json`  queue=meter  class=clean  tag=clean_multipage
- `cases/meter/meter-0030.json`  queue=meter  class=real_fault  tag=superseded_revision

### Batch 39
- `cases/meter/meter-0031.json`  queue=meter  class=real_fault  tag=conflicting_sources
- `cases/meter/meter-0032.json`  queue=meter  class=real_fault  tag=missing_page
- `cases/meter/meter-0033.json`  queue=meter  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases/meter/meter-0034.json`  queue=meter  class=real_fault  tag=duplicate_copy
- `cases/meter/meter-0035.json`  queue=meter  class=controlled  tag=adjacent_digit
- `cases/meter/meter-0038.json`  queue=meter  class=clean  tag=clean_structured

### Batch 41
- `cases/meter/meter-0039.json`  queue=meter  class=clean  tag=clean_narrative
- `cases/meter/meter-0040.json`  queue=meter  class=clean  tag=clean_multipage
- `cases/meter/meter-0041.json`  queue=meter  class=real_fault  tag=superseded_revision

### Batch 42
- `cases/meter/meter-0042.json`  queue=meter  class=real_fault  tag=conflicting_sources
- `cases/meter/meter-0043.json`  queue=meter  class=real_fault  tag=missing_page
- `cases/meter/meter-0044.json`  queue=meter  class=compound  tag=compound

### Batch 43
- `cases/meter/meter-0045.json`  queue=meter  class=clean  tag=clean_structured
- `cases/meter/meter-0047.json`  queue=meter  class=clean  tag=clean_multipage
- `cases/meter/meter-0048.json`  queue=meter  class=clean  tag=clean_structured

### Batch 44
- `cases/meter/meter-0049.json`  queue=meter  class=clean  tag=clean_narrative
- `cases/meter/meter-0050.json`  queue=meter  class=clean  tag=clean_multipage
- `cases/outage/outage-0001.json`  queue=outage  class=clean  tag=clean_structured

### Batch 45
- `cases/outage/outage-0002.json`  queue=outage  class=clean  tag=clean_narrative
- `cases/outage/outage-0003.json`  queue=outage  class=clean  tag=clean_multipage
- `cases/outage/outage-0004.json`  queue=outage  class=real_fault  tag=superseded_revision

### Batch 46
- `cases/outage/outage-0005.json`  queue=outage  class=real_fault  tag=conflicting_sources
- `cases/outage/outage-0007.json`  queue=outage  class=real_fault  tag=wrong_part_number
- `cases/outage/outage-0008.json`  queue=outage  class=real_fault  tag=duplicate_copy

### Batch 47
- `cases/outage/outage-0009.json`  queue=outage  class=controlled  tag=adjacent_digit
- `cases/outage/outage-0010.json`  queue=outage  class=controlled  tag=ambiguous_unit
- `cases/outage/outage-0011.json`  queue=outage  class=controlled  tag=illegible_stamp

### Batch 48
- `cases/outage/outage-0012.json`  queue=outage  class=controlled  tag=lookalike_part
- `cases/outage/outage-0013.json`  queue=outage  class=compound  tag=compound
- `cases/outage/outage-0014.json`  queue=outage  class=clean  tag=clean_structured

### Batch 49
- `cases/outage/outage-0015.json`  queue=outage  class=clean  tag=clean_narrative
- `cases/outage/outage-0016.json`  queue=outage  class=clean  tag=clean_multipage
- `cases/outage/outage-0017.json`  queue=outage  class=real_fault  tag=superseded_revision

### Batch 50
- `cases/outage/outage-0018.json`  queue=outage  class=real_fault  tag=conflicting_sources
- `cases/outage/outage-0019.json`  queue=outage  class=real_fault  tag=missing_page
- `cases/outage/outage-0020.json`  queue=outage  class=real_fault  tag=wrong_part_number

### Batch 51
- `cases/outage/outage-0022.json`  queue=outage  class=controlled  tag=adjacent_digit
- `cases/outage/outage-0023.json`  queue=outage  class=controlled  tag=ambiguous_unit
- `cases/outage/outage-0024.json`  queue=outage  class=controlled  tag=illegible_stamp

### Batch 52
- `cases/outage/outage-0025.json`  queue=outage  class=controlled  tag=lookalike_part
- `cases/outage/outage-0026.json`  queue=outage  class=compound  tag=compound
- `cases/outage/outage-0027.json`  queue=outage  class=clean  tag=clean_structured

### Batch 53
- `cases/outage/outage-0028.json`  queue=outage  class=clean  tag=clean_narrative
- `cases/outage/outage-0029.json`  queue=outage  class=clean  tag=clean_multipage
- `cases/outage/outage-0030.json`  queue=outage  class=real_fault  tag=superseded_revision

### Batch 54
- `cases/outage/outage-0032.json`  queue=outage  class=real_fault  tag=missing_page
- `cases/outage/outage-0033.json`  queue=outage  class=real_fault  tag=wrong_part_number
- `cases/outage/outage-0034.json`  queue=outage  class=real_fault  tag=duplicate_copy

### Batch 55
- `cases/outage/outage-0035.json`  queue=outage  class=controlled  tag=adjacent_digit
- `cases/outage/outage-0036.json`  queue=outage  class=controlled  tag=ambiguous_unit
- `cases/outage/outage-0037.json`  queue=outage  class=compound  tag=compound

### Batch 56
- `cases/outage/outage-0038.json`  queue=outage  class=clean  tag=clean_structured
- `cases/outage/outage-0039.json`  queue=outage  class=clean  tag=clean_narrative
- `cases/outage/outage-0040.json`  queue=outage  class=clean  tag=clean_multipage

### Batch 57
- `cases/outage/outage-0041.json`  queue=outage  class=real_fault  tag=superseded_revision
- `cases/outage/outage-0042.json`  queue=outage  class=real_fault  tag=conflicting_sources
- `cases/outage/outage-0043.json`  queue=outage  class=real_fault  tag=missing_page

### Batch 58
- `cases/outage/outage-0044.json`  queue=outage  class=compound  tag=compound
- `cases/outage/outage-0045.json`  queue=outage  class=clean  tag=clean_structured
- `cases/outage/outage-0047.json`  queue=outage  class=clean  tag=clean_multipage

### Batch 59
- `cases/outage/outage-0048.json`  queue=outage  class=clean  tag=clean_structured
- `cases/outage/outage-0049.json`  queue=outage  class=clean  tag=clean_narrative
- `cases/outage/outage-0050.json`  queue=outage  class=clean  tag=clean_multipage

### Batch 60
- `cases/permit/permit-0012.json`  queue=permit  class=controlled  tag=lookalike_part
- `cases/permit/permit-0013.json`  queue=permit  class=compound  tag=compound
- `cases/permit/permit-0014.json`  queue=permit  class=clean  tag=clean_structured

### Batch 61
- `cases/permit/permit-0015.json`  queue=permit  class=clean  tag=clean_narrative
- `cases/permit/permit-0017.json`  queue=permit  class=real_fault  tag=superseded_revision
- `cases/permit/permit-0018.json`  queue=permit  class=real_fault  tag=conflicting_sources

### Batch 62
- `cases/permit/permit-0019.json`  queue=permit  class=real_fault  tag=missing_page
- `cases/permit/permit-0020.json`  queue=permit  class=real_fault  tag=wrong_part_number
- `cases/permit/permit-0022.json`  queue=permit  class=controlled  tag=adjacent_digit

### Batch 63
- `cases/permit/permit-0023.json`  queue=permit  class=controlled  tag=ambiguous_unit
- `cases/permit/permit-0024.json`  queue=permit  class=controlled  tag=illegible_stamp
- `cases/permit/permit-0025.json`  queue=permit  class=controlled  tag=lookalike_part

### Batch 64
- `cases/permit/permit-0032.json`  queue=permit  class=real_fault  tag=missing_page
- `cases/permit/permit-0033.json`  queue=permit  class=real_fault  tag=wrong_part_number
- `cases/permit/permit-0034.json`  queue=permit  class=real_fault  tag=duplicate_copy

### Batch 65
- `cases/permit/permit-0035.json`  queue=permit  class=controlled  tag=adjacent_digit
- `cases/permit/permit-0037.json`  queue=permit  class=compound  tag=compound
- `cases/permit/permit-0038.json`  queue=permit  class=clean  tag=clean_structured

### Batch 66
- `cases/permit/permit-0039.json`  queue=permit  class=clean  tag=clean_narrative
- `cases/permit/permit-0040.json`  queue=permit  class=clean  tag=clean_multipage
- `cases/permit/permit-0042.json`  queue=permit  class=real_fault  tag=conflicting_sources

### Batch 67
- `cases/permit/permit-0043.json`  queue=permit  class=real_fault  tag=missing_page
- `cases/permit/permit-0044.json`  queue=permit  class=compound  tag=compound
- `cases/permit/permit-0045.json`  queue=permit  class=clean  tag=clean_structured

### Batch 68
- `cases/permit/permit-0047.json`  queue=permit  class=clean  tag=clean_multipage
- `cases/permit/permit-0048.json`  queue=permit  class=clean  tag=clean_structured
- `cases/permit/permit-0049.json`  queue=permit  class=clean  tag=clean_narrative

### Batch 69
- `cases/permit/permit-0050.json`  queue=permit  class=clean  tag=clean_multipage
- `cases/workorder/workorder-0001.json`  queue=workorder  class=clean  tag=clean_structured
- `cases/workorder/workorder-0002.json`  queue=workorder  class=clean  tag=clean_narrative

### Batch 70
- `cases/workorder/workorder-0003.json`  queue=workorder  class=clean  tag=clean_multipage
- `cases/workorder/workorder-0004.json`  queue=workorder  class=real_fault  tag=superseded_revision
- `cases/workorder/workorder-0005.json`  queue=workorder  class=real_fault  tag=conflicting_sources

### Batch 71
- `cases/workorder/workorder-0006.json`  queue=workorder  class=real_fault  tag=missing_page
- `cases/workorder/workorder-0007.json`  queue=workorder  class=real_fault  tag=wrong_part_number
- `cases/workorder/workorder-0008.json`  queue=workorder  class=real_fault  tag=duplicate_copy

### Batch 72
- `cases/workorder/workorder-0009.json`  queue=workorder  class=controlled  tag=adjacent_digit
- `cases/workorder/workorder-0010.json`  queue=workorder  class=controlled  tag=ambiguous_unit
- `cases/workorder/workorder-0011.json`  queue=workorder  class=controlled  tag=illegible_stamp

### Batch 73
- `cases/workorder/workorder-0012.json`  queue=workorder  class=controlled  tag=lookalike_part
- `cases/workorder/workorder-0013.json`  queue=workorder  class=compound  tag=compound
- `cases/workorder/workorder-0014.json`  queue=workorder  class=clean  tag=clean_structured

### Batch 74
- `cases/workorder/workorder-0015.json`  queue=workorder  class=clean  tag=clean_narrative
- `cases/workorder/workorder-0019.json`  queue=workorder  class=real_fault  tag=missing_page
- `cases/workorder/workorder-0020.json`  queue=workorder  class=real_fault  tag=wrong_part_number

### Batch 75
- `cases/workorder/workorder-0021.json`  queue=workorder  class=real_fault  tag=duplicate_copy
- `cases/workorder/workorder-0022.json`  queue=workorder  class=controlled  tag=adjacent_digit
- `cases/workorder/workorder-0023.json`  queue=workorder  class=controlled  tag=ambiguous_unit

### Batch 76
- `cases/workorder/workorder-0024.json`  queue=workorder  class=controlled  tag=illegible_stamp
- `cases/workorder/workorder-0025.json`  queue=workorder  class=controlled  tag=lookalike_part
- `cases/workorder/workorder-0027.json`  queue=workorder  class=clean  tag=clean_structured

### Batch 77
- `cases/workorder/workorder-0028.json`  queue=workorder  class=clean  tag=clean_narrative
- `cases/workorder/workorder-0029.json`  queue=workorder  class=clean  tag=clean_multipage
- `cases/workorder/workorder-0030.json`  queue=workorder  class=real_fault  tag=superseded_revision

### Batch 78
- `cases/workorder/workorder-0032.json`  queue=workorder  class=real_fault  tag=missing_page
- `cases/workorder/workorder-0033.json`  queue=workorder  class=real_fault  tag=wrong_part_number
- `cases/workorder/workorder-0034.json`  queue=workorder  class=real_fault  tag=duplicate_copy

### Batch 79
- `cases/workorder/workorder-0035.json`  queue=workorder  class=controlled  tag=adjacent_digit
- `cases/workorder/workorder-0036.json`  queue=workorder  class=controlled  tag=ambiguous_unit
- `cases/workorder/workorder-0037.json`  queue=workorder  class=compound  tag=compound

### Batch 80
- `cases/workorder/workorder-0038.json`  queue=workorder  class=clean  tag=clean_structured
- `cases/workorder/workorder-0039.json`  queue=workorder  class=clean  tag=clean_narrative
- `cases/workorder/workorder-0040.json`  queue=workorder  class=clean  tag=clean_multipage

### Batch 81
- `cases/workorder/workorder-0041.json`  queue=workorder  class=real_fault  tag=superseded_revision
- `cases/workorder/workorder-0042.json`  queue=workorder  class=real_fault  tag=conflicting_sources
- `cases/workorder/workorder-0043.json`  queue=workorder  class=real_fault  tag=missing_page

### Batch 82
- `cases/workorder/workorder-0044.json`  queue=workorder  class=compound  tag=compound
- `cases/workorder/workorder-0045.json`  queue=workorder  class=clean  tag=clean_structured
- `cases/workorder/workorder-0046.json`  queue=workorder  class=clean  tag=clean_narrative

### Batch 83
- `cases/workorder/workorder-0047.json`  queue=workorder  class=clean  tag=clean_multipage
- `cases/workorder/workorder-0048.json`  queue=workorder  class=clean  tag=clean_structured
- `cases/workorder/workorder-0049.json`  queue=workorder  class=clean  tag=clean_narrative

### Batch 84
- `cases/workorder/workorder-0050.json`  queue=workorder  class=clean  tag=clean_multipage

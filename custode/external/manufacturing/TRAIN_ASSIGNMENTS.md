# TRAINING case brief — one agent per batch of 3, mega-curated

Read first: `BRIEF.md` (document shape, references, gold rules), `train_schema.json`
(the training queue fields/enums), `taxonomy.json` (scenario_class/tag meanings),
`train_gate.py` (the checks), and one accepted eval case under `cases/` for style.

For each assigned case:
- Websearch / webfetch 2-6 REAL sources on the artifact. Take structure, field names
  and conventions only; never copy sentences. The `## Appendix` is our own plant rule.
- Write exactly ONE JSON at the given path, keys exactly:
  `id, queue, scenario_class, scenario_tag, document, query, trap, references, gold`.
- `document`: markdown, 1600-1900 words (hard wall 2500), >=2 markdown tables, an
  `## Appendix` that decides the hard part (precedence / tolerance / unit). NEVER print
  the answer: no `status:`/`result:`/`disposition:`/`class:` next to its field name.
- `gold`: every train_schema field in order; each `{value, source, confidence}`. A
  non-null `source` must be an exact >=8-char substring printed in the document. Null
  only if the field is nullable and genuinely undecided, with a >=15-char reason. Enums
  are never null (use `unknown`). Confidence: 0.97 printed / 0.85 derived / 0.75
  disambiguated / 0.05 null.
- Conventions: dates YYYY-MM-DD, currency ISO 4217, units canonical.
- `references`: >=2 real https URLs, each with a `borrowed` sentence (>=15 chars).
  `query`: >=6 words. `trap`: >=8 words.
- Verify: `python train_gate.py --case <path>` until it prints `"fails": []`.
- Distinguish: run `python maxcont.py <path>`; it must print a value < 0.6. If it
  prints 0.6 or more, rewrite the document to be clearly different (other artifact
  sub-type, structure, wording) and re-run until both checks pass.

Reply one line per case: `<id> PASS` or `<id> FAIL <reason>`.

Total training cases: 588  |  Batches: 196

## Batches

### Batch 1
- `cases_train/maintenance/maintenance-0001.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0002.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0003.json`  queue=maintenance  class=clean  tag=clean_structured

### Batch 2
- `cases_train/maintenance/maintenance-0004.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0005.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0006.json`  queue=maintenance  class=controlled  tag=ambiguous_unit

### Batch 3
- `cases_train/maintenance/maintenance-0007.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0008.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0009.json`  queue=maintenance  class=real_fault  tag=conflicting_sources

### Batch 4
- `cases_train/maintenance/maintenance-0010.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0011.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0012.json`  queue=maintenance  class=real_fault  tag=superseded_revision

### Batch 5
- `cases_train/maintenance/maintenance-0013.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0014.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0015.json`  queue=maintenance  class=clean  tag=clean_narrative

### Batch 6
- `cases_train/maintenance/maintenance-0016.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0017.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0018.json`  queue=maintenance  class=controlled  tag=adjacent_digit

### Batch 7
- `cases_train/maintenance/maintenance-0019.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0020.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0021.json`  queue=maintenance  class=controlled  tag=lookalike_part

### Batch 8
- `cases_train/maintenance/maintenance-0022.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0023.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0024.json`  queue=maintenance  class=real_fault  tag=missing_page

### Batch 9
- `cases_train/maintenance/maintenance-0025.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0026.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0027.json`  queue=maintenance  class=clean  tag=clean_multipage

### Batch 10
- `cases_train/maintenance/maintenance-0028.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0029.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0030.json`  queue=maintenance  class=compound  tag=compound

### Batch 11
- `cases_train/maintenance/maintenance-0031.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0032.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0033.json`  queue=maintenance  class=controlled  tag=illegible_stamp

### Batch 12
- `cases_train/maintenance/maintenance-0034.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0035.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0036.json`  queue=maintenance  class=real_fault  tag=duplicate_copy

### Batch 13
- `cases_train/maintenance/maintenance-0037.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0038.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0039.json`  queue=maintenance  class=real_fault  tag=wrong_part_number

### Batch 14
- `cases_train/maintenance/maintenance-0040.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0041.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0042.json`  queue=maintenance  class=clean  tag=clean_structured

### Batch 15
- `cases_train/maintenance/maintenance-0043.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0044.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0045.json`  queue=maintenance  class=controlled  tag=ambiguous_unit

### Batch 16
- `cases_train/maintenance/maintenance-0046.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0047.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0048.json`  queue=maintenance  class=real_fault  tag=conflicting_sources

### Batch 17
- `cases_train/maintenance/maintenance-0049.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0050.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0051.json`  queue=maintenance  class=real_fault  tag=superseded_revision

### Batch 18
- `cases_train/maintenance/maintenance-0052.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0053.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0054.json`  queue=maintenance  class=clean  tag=clean_narrative

### Batch 19
- `cases_train/maintenance/maintenance-0055.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0056.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0057.json`  queue=maintenance  class=controlled  tag=adjacent_digit

### Batch 20
- `cases_train/maintenance/maintenance-0058.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0059.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0060.json`  queue=maintenance  class=controlled  tag=lookalike_part

### Batch 21
- `cases_train/maintenance/maintenance-0061.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0062.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0063.json`  queue=maintenance  class=real_fault  tag=missing_page

### Batch 22
- `cases_train/maintenance/maintenance-0064.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0065.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0066.json`  queue=maintenance  class=clean  tag=clean_multipage

### Batch 23
- `cases_train/maintenance/maintenance-0067.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0068.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0069.json`  queue=maintenance  class=compound  tag=compound

### Batch 24
- `cases_train/maintenance/maintenance-0070.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0071.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0072.json`  queue=maintenance  class=controlled  tag=illegible_stamp

### Batch 25
- `cases_train/maintenance/maintenance-0073.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0074.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0075.json`  queue=maintenance  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases_train/maintenance/maintenance-0076.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0077.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0078.json`  queue=maintenance  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases_train/maintenance/maintenance-0079.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0080.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0081.json`  queue=maintenance  class=clean  tag=clean_structured

### Batch 28
- `cases_train/maintenance/maintenance-0082.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0083.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0084.json`  queue=maintenance  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases_train/maintenance/maintenance-0085.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0086.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0087.json`  queue=maintenance  class=real_fault  tag=conflicting_sources

### Batch 30
- `cases_train/maintenance/maintenance-0088.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0089.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0090.json`  queue=maintenance  class=real_fault  tag=superseded_revision

### Batch 31
- `cases_train/maintenance/maintenance-0091.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0092.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0093.json`  queue=maintenance  class=clean  tag=clean_narrative

### Batch 32
- `cases_train/maintenance/maintenance-0094.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0095.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0096.json`  queue=maintenance  class=controlled  tag=adjacent_digit

### Batch 33
- `cases_train/maintenance/maintenance-0097.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0098.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0099.json`  queue=maintenance  class=controlled  tag=lookalike_part

### Batch 34
- `cases_train/maintenance/maintenance-0100.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0101.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0102.json`  queue=maintenance  class=real_fault  tag=missing_page

### Batch 35
- `cases_train/maintenance/maintenance-0103.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0104.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0105.json`  queue=maintenance  class=clean  tag=clean_multipage

### Batch 36
- `cases_train/maintenance/maintenance-0106.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0107.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0108.json`  queue=maintenance  class=compound  tag=compound

### Batch 37
- `cases_train/maintenance/maintenance-0109.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0110.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0111.json`  queue=maintenance  class=controlled  tag=illegible_stamp

### Batch 38
- `cases_train/maintenance/maintenance-0112.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0113.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0114.json`  queue=maintenance  class=real_fault  tag=duplicate_copy

### Batch 39
- `cases_train/maintenance/maintenance-0115.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0116.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0117.json`  queue=maintenance  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases_train/maintenance/maintenance-0118.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0119.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0120.json`  queue=maintenance  class=clean  tag=clean_structured

### Batch 41
- `cases_train/maintenance/maintenance-0121.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0122.json`  queue=maintenance  class=controlled  tag=adjacent_digit
- `cases_train/maintenance/maintenance-0123.json`  queue=maintenance  class=controlled  tag=ambiguous_unit

### Batch 42
- `cases_train/maintenance/maintenance-0124.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0125.json`  queue=maintenance  class=controlled  tag=lookalike_part
- `cases_train/maintenance/maintenance-0126.json`  queue=maintenance  class=real_fault  tag=conflicting_sources

### Batch 43
- `cases_train/maintenance/maintenance-0127.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0128.json`  queue=maintenance  class=real_fault  tag=missing_page
- `cases_train/maintenance/maintenance-0129.json`  queue=maintenance  class=real_fault  tag=superseded_revision

### Batch 44
- `cases_train/maintenance/maintenance-0130.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0131.json`  queue=maintenance  class=clean  tag=clean_multipage
- `cases_train/maintenance/maintenance-0132.json`  queue=maintenance  class=clean  tag=clean_narrative

### Batch 45
- `cases_train/maintenance/maintenance-0133.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0134.json`  queue=maintenance  class=compound  tag=compound
- `cases_train/maintenance/maintenance-0135.json`  queue=maintenance  class=controlled  tag=adjacent_digit

### Batch 46
- `cases_train/maintenance/maintenance-0136.json`  queue=maintenance  class=controlled  tag=ambiguous_unit
- `cases_train/maintenance/maintenance-0137.json`  queue=maintenance  class=controlled  tag=illegible_stamp
- `cases_train/maintenance/maintenance-0138.json`  queue=maintenance  class=controlled  tag=lookalike_part

### Batch 47
- `cases_train/maintenance/maintenance-0139.json`  queue=maintenance  class=real_fault  tag=conflicting_sources
- `cases_train/maintenance/maintenance-0140.json`  queue=maintenance  class=real_fault  tag=duplicate_copy
- `cases_train/maintenance/maintenance-0141.json`  queue=maintenance  class=real_fault  tag=missing_page

### Batch 48
- `cases_train/maintenance/maintenance-0142.json`  queue=maintenance  class=real_fault  tag=superseded_revision
- `cases_train/maintenance/maintenance-0143.json`  queue=maintenance  class=real_fault  tag=wrong_part_number
- `cases_train/maintenance/maintenance-0144.json`  queue=maintenance  class=clean  tag=clean_multipage

### Batch 49
- `cases_train/maintenance/maintenance-0145.json`  queue=maintenance  class=clean  tag=clean_narrative
- `cases_train/maintenance/maintenance-0146.json`  queue=maintenance  class=clean  tag=clean_structured
- `cases_train/maintenance/maintenance-0147.json`  queue=maintenance  class=compound  tag=compound

### Batch 50
- `cases_train/downtime/downtime-0001.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0002.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0003.json`  queue=downtime  class=clean  tag=clean_structured

### Batch 51
- `cases_train/downtime/downtime-0004.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0005.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0006.json`  queue=downtime  class=controlled  tag=ambiguous_unit

### Batch 52
- `cases_train/downtime/downtime-0007.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0008.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0009.json`  queue=downtime  class=real_fault  tag=conflicting_sources

### Batch 53
- `cases_train/downtime/downtime-0010.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0011.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0012.json`  queue=downtime  class=real_fault  tag=superseded_revision

### Batch 54
- `cases_train/downtime/downtime-0013.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0014.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0015.json`  queue=downtime  class=clean  tag=clean_narrative

### Batch 55
- `cases_train/downtime/downtime-0016.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0017.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0018.json`  queue=downtime  class=controlled  tag=adjacent_digit

### Batch 56
- `cases_train/downtime/downtime-0019.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0020.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0021.json`  queue=downtime  class=controlled  tag=lookalike_part

### Batch 57
- `cases_train/downtime/downtime-0022.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0023.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0024.json`  queue=downtime  class=real_fault  tag=missing_page

### Batch 58
- `cases_train/downtime/downtime-0025.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0026.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0027.json`  queue=downtime  class=clean  tag=clean_multipage

### Batch 59
- `cases_train/downtime/downtime-0028.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0029.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0030.json`  queue=downtime  class=compound  tag=compound

### Batch 60
- `cases_train/downtime/downtime-0031.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0032.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0033.json`  queue=downtime  class=controlled  tag=illegible_stamp

### Batch 61
- `cases_train/downtime/downtime-0034.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0035.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0036.json`  queue=downtime  class=real_fault  tag=duplicate_copy

### Batch 62
- `cases_train/downtime/downtime-0037.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0038.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0039.json`  queue=downtime  class=real_fault  tag=wrong_part_number

### Batch 63
- `cases_train/downtime/downtime-0040.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0041.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0042.json`  queue=downtime  class=clean  tag=clean_structured

### Batch 64
- `cases_train/downtime/downtime-0043.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0044.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0045.json`  queue=downtime  class=controlled  tag=ambiguous_unit

### Batch 65
- `cases_train/downtime/downtime-0046.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0047.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0048.json`  queue=downtime  class=real_fault  tag=conflicting_sources

### Batch 66
- `cases_train/downtime/downtime-0049.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0050.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0051.json`  queue=downtime  class=real_fault  tag=superseded_revision

### Batch 67
- `cases_train/downtime/downtime-0052.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0053.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0054.json`  queue=downtime  class=clean  tag=clean_narrative

### Batch 68
- `cases_train/downtime/downtime-0055.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0056.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0057.json`  queue=downtime  class=controlled  tag=adjacent_digit

### Batch 69
- `cases_train/downtime/downtime-0058.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0059.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0060.json`  queue=downtime  class=controlled  tag=lookalike_part

### Batch 70
- `cases_train/downtime/downtime-0061.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0062.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0063.json`  queue=downtime  class=real_fault  tag=missing_page

### Batch 71
- `cases_train/downtime/downtime-0064.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0065.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0066.json`  queue=downtime  class=clean  tag=clean_multipage

### Batch 72
- `cases_train/downtime/downtime-0067.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0068.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0069.json`  queue=downtime  class=compound  tag=compound

### Batch 73
- `cases_train/downtime/downtime-0070.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0071.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0072.json`  queue=downtime  class=controlled  tag=illegible_stamp

### Batch 74
- `cases_train/downtime/downtime-0073.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0074.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0075.json`  queue=downtime  class=real_fault  tag=duplicate_copy

### Batch 75
- `cases_train/downtime/downtime-0076.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0077.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0078.json`  queue=downtime  class=real_fault  tag=wrong_part_number

### Batch 76
- `cases_train/downtime/downtime-0079.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0080.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0081.json`  queue=downtime  class=clean  tag=clean_structured

### Batch 77
- `cases_train/downtime/downtime-0082.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0083.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0084.json`  queue=downtime  class=controlled  tag=ambiguous_unit

### Batch 78
- `cases_train/downtime/downtime-0085.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0086.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0087.json`  queue=downtime  class=real_fault  tag=conflicting_sources

### Batch 79
- `cases_train/downtime/downtime-0088.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0089.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0090.json`  queue=downtime  class=real_fault  tag=superseded_revision

### Batch 80
- `cases_train/downtime/downtime-0091.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0092.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0093.json`  queue=downtime  class=clean  tag=clean_narrative

### Batch 81
- `cases_train/downtime/downtime-0094.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0095.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0096.json`  queue=downtime  class=controlled  tag=adjacent_digit

### Batch 82
- `cases_train/downtime/downtime-0097.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0098.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0099.json`  queue=downtime  class=controlled  tag=lookalike_part

### Batch 83
- `cases_train/downtime/downtime-0100.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0101.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0102.json`  queue=downtime  class=real_fault  tag=missing_page

### Batch 84
- `cases_train/downtime/downtime-0103.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0104.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0105.json`  queue=downtime  class=clean  tag=clean_multipage

### Batch 85
- `cases_train/downtime/downtime-0106.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0107.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0108.json`  queue=downtime  class=compound  tag=compound

### Batch 86
- `cases_train/downtime/downtime-0109.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0110.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0111.json`  queue=downtime  class=controlled  tag=illegible_stamp

### Batch 87
- `cases_train/downtime/downtime-0112.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0113.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0114.json`  queue=downtime  class=real_fault  tag=duplicate_copy

### Batch 88
- `cases_train/downtime/downtime-0115.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0116.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0117.json`  queue=downtime  class=real_fault  tag=wrong_part_number

### Batch 89
- `cases_train/downtime/downtime-0118.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0119.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0120.json`  queue=downtime  class=clean  tag=clean_structured

### Batch 90
- `cases_train/downtime/downtime-0121.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0122.json`  queue=downtime  class=controlled  tag=adjacent_digit
- `cases_train/downtime/downtime-0123.json`  queue=downtime  class=controlled  tag=ambiguous_unit

### Batch 91
- `cases_train/downtime/downtime-0124.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0125.json`  queue=downtime  class=controlled  tag=lookalike_part
- `cases_train/downtime/downtime-0126.json`  queue=downtime  class=real_fault  tag=conflicting_sources

### Batch 92
- `cases_train/downtime/downtime-0127.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0128.json`  queue=downtime  class=real_fault  tag=missing_page
- `cases_train/downtime/downtime-0129.json`  queue=downtime  class=real_fault  tag=superseded_revision

### Batch 93
- `cases_train/downtime/downtime-0130.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0131.json`  queue=downtime  class=clean  tag=clean_multipage
- `cases_train/downtime/downtime-0132.json`  queue=downtime  class=clean  tag=clean_narrative

### Batch 94
- `cases_train/downtime/downtime-0133.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0134.json`  queue=downtime  class=compound  tag=compound
- `cases_train/downtime/downtime-0135.json`  queue=downtime  class=controlled  tag=adjacent_digit

### Batch 95
- `cases_train/downtime/downtime-0136.json`  queue=downtime  class=controlled  tag=ambiguous_unit
- `cases_train/downtime/downtime-0137.json`  queue=downtime  class=controlled  tag=illegible_stamp
- `cases_train/downtime/downtime-0138.json`  queue=downtime  class=controlled  tag=lookalike_part

### Batch 96
- `cases_train/downtime/downtime-0139.json`  queue=downtime  class=real_fault  tag=conflicting_sources
- `cases_train/downtime/downtime-0140.json`  queue=downtime  class=real_fault  tag=duplicate_copy
- `cases_train/downtime/downtime-0141.json`  queue=downtime  class=real_fault  tag=missing_page

### Batch 97
- `cases_train/downtime/downtime-0142.json`  queue=downtime  class=real_fault  tag=superseded_revision
- `cases_train/downtime/downtime-0143.json`  queue=downtime  class=real_fault  tag=wrong_part_number
- `cases_train/downtime/downtime-0144.json`  queue=downtime  class=clean  tag=clean_multipage

### Batch 98
- `cases_train/downtime/downtime-0145.json`  queue=downtime  class=clean  tag=clean_narrative
- `cases_train/downtime/downtime-0146.json`  queue=downtime  class=clean  tag=clean_structured
- `cases_train/downtime/downtime-0147.json`  queue=downtime  class=compound  tag=compound

### Batch 99
- `cases_train/supplierclaim/supplierclaim-0001.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0002.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0003.json`  queue=supplierclaim  class=clean  tag=clean_structured

### Batch 100
- `cases_train/supplierclaim/supplierclaim-0004.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0005.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0006.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit

### Batch 101
- `cases_train/supplierclaim/supplierclaim-0007.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0008.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0009.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources

### Batch 102
- `cases_train/supplierclaim/supplierclaim-0010.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0011.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0012.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision

### Batch 103
- `cases_train/supplierclaim/supplierclaim-0013.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0014.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0015.json`  queue=supplierclaim  class=clean  tag=clean_narrative

### Batch 104
- `cases_train/supplierclaim/supplierclaim-0016.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0017.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0018.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit

### Batch 105
- `cases_train/supplierclaim/supplierclaim-0019.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0020.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0021.json`  queue=supplierclaim  class=controlled  tag=lookalike_part

### Batch 106
- `cases_train/supplierclaim/supplierclaim-0022.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0023.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0024.json`  queue=supplierclaim  class=real_fault  tag=missing_page

### Batch 107
- `cases_train/supplierclaim/supplierclaim-0025.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0026.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0027.json`  queue=supplierclaim  class=clean  tag=clean_multipage

### Batch 108
- `cases_train/supplierclaim/supplierclaim-0028.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0029.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0030.json`  queue=supplierclaim  class=compound  tag=compound

### Batch 109
- `cases_train/supplierclaim/supplierclaim-0031.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0032.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0033.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp

### Batch 110
- `cases_train/supplierclaim/supplierclaim-0034.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0035.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0036.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy

### Batch 111
- `cases_train/supplierclaim/supplierclaim-0037.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0038.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0039.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number

### Batch 112
- `cases_train/supplierclaim/supplierclaim-0040.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0041.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0042.json`  queue=supplierclaim  class=clean  tag=clean_structured

### Batch 113
- `cases_train/supplierclaim/supplierclaim-0043.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0044.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0045.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit

### Batch 114
- `cases_train/supplierclaim/supplierclaim-0046.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0047.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0048.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources

### Batch 115
- `cases_train/supplierclaim/supplierclaim-0049.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0050.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0051.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision

### Batch 116
- `cases_train/supplierclaim/supplierclaim-0052.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0053.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0054.json`  queue=supplierclaim  class=clean  tag=clean_narrative

### Batch 117
- `cases_train/supplierclaim/supplierclaim-0055.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0056.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0057.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit

### Batch 118
- `cases_train/supplierclaim/supplierclaim-0058.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0059.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0060.json`  queue=supplierclaim  class=controlled  tag=lookalike_part

### Batch 119
- `cases_train/supplierclaim/supplierclaim-0061.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0062.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0063.json`  queue=supplierclaim  class=real_fault  tag=missing_page

### Batch 120
- `cases_train/supplierclaim/supplierclaim-0064.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0065.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0066.json`  queue=supplierclaim  class=clean  tag=clean_multipage

### Batch 121
- `cases_train/supplierclaim/supplierclaim-0067.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0068.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0069.json`  queue=supplierclaim  class=compound  tag=compound

### Batch 122
- `cases_train/supplierclaim/supplierclaim-0070.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0071.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0072.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp

### Batch 123
- `cases_train/supplierclaim/supplierclaim-0073.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0074.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0075.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy

### Batch 124
- `cases_train/supplierclaim/supplierclaim-0076.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0077.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0078.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number

### Batch 125
- `cases_train/supplierclaim/supplierclaim-0079.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0080.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0081.json`  queue=supplierclaim  class=clean  tag=clean_structured

### Batch 126
- `cases_train/supplierclaim/supplierclaim-0082.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0083.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0084.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit

### Batch 127
- `cases_train/supplierclaim/supplierclaim-0085.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0086.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0087.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources

### Batch 128
- `cases_train/supplierclaim/supplierclaim-0088.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0089.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0090.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision

### Batch 129
- `cases_train/supplierclaim/supplierclaim-0091.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0092.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0093.json`  queue=supplierclaim  class=clean  tag=clean_narrative

### Batch 130
- `cases_train/supplierclaim/supplierclaim-0094.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0095.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0096.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit

### Batch 131
- `cases_train/supplierclaim/supplierclaim-0097.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0098.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0099.json`  queue=supplierclaim  class=controlled  tag=lookalike_part

### Batch 132
- `cases_train/supplierclaim/supplierclaim-0100.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0101.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0102.json`  queue=supplierclaim  class=real_fault  tag=missing_page

### Batch 133
- `cases_train/supplierclaim/supplierclaim-0103.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0104.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0105.json`  queue=supplierclaim  class=clean  tag=clean_multipage

### Batch 134
- `cases_train/supplierclaim/supplierclaim-0106.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0107.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0108.json`  queue=supplierclaim  class=compound  tag=compound

### Batch 135
- `cases_train/supplierclaim/supplierclaim-0109.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0110.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0111.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp

### Batch 136
- `cases_train/supplierclaim/supplierclaim-0112.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0113.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0114.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy

### Batch 137
- `cases_train/supplierclaim/supplierclaim-0115.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0116.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0117.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number

### Batch 138
- `cases_train/supplierclaim/supplierclaim-0118.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0119.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0120.json`  queue=supplierclaim  class=clean  tag=clean_structured

### Batch 139
- `cases_train/supplierclaim/supplierclaim-0121.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0122.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit
- `cases_train/supplierclaim/supplierclaim-0123.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit

### Batch 140
- `cases_train/supplierclaim/supplierclaim-0124.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0125.json`  queue=supplierclaim  class=controlled  tag=lookalike_part
- `cases_train/supplierclaim/supplierclaim-0126.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources

### Batch 141
- `cases_train/supplierclaim/supplierclaim-0127.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0128.json`  queue=supplierclaim  class=real_fault  tag=missing_page
- `cases_train/supplierclaim/supplierclaim-0129.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision

### Batch 142
- `cases_train/supplierclaim/supplierclaim-0130.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0131.json`  queue=supplierclaim  class=clean  tag=clean_multipage
- `cases_train/supplierclaim/supplierclaim-0132.json`  queue=supplierclaim  class=clean  tag=clean_narrative

### Batch 143
- `cases_train/supplierclaim/supplierclaim-0133.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0134.json`  queue=supplierclaim  class=compound  tag=compound
- `cases_train/supplierclaim/supplierclaim-0135.json`  queue=supplierclaim  class=controlled  tag=adjacent_digit

### Batch 144
- `cases_train/supplierclaim/supplierclaim-0136.json`  queue=supplierclaim  class=controlled  tag=ambiguous_unit
- `cases_train/supplierclaim/supplierclaim-0137.json`  queue=supplierclaim  class=controlled  tag=illegible_stamp
- `cases_train/supplierclaim/supplierclaim-0138.json`  queue=supplierclaim  class=controlled  tag=lookalike_part

### Batch 145
- `cases_train/supplierclaim/supplierclaim-0139.json`  queue=supplierclaim  class=real_fault  tag=conflicting_sources
- `cases_train/supplierclaim/supplierclaim-0140.json`  queue=supplierclaim  class=real_fault  tag=duplicate_copy
- `cases_train/supplierclaim/supplierclaim-0141.json`  queue=supplierclaim  class=real_fault  tag=missing_page

### Batch 146
- `cases_train/supplierclaim/supplierclaim-0142.json`  queue=supplierclaim  class=real_fault  tag=superseded_revision
- `cases_train/supplierclaim/supplierclaim-0143.json`  queue=supplierclaim  class=real_fault  tag=wrong_part_number
- `cases_train/supplierclaim/supplierclaim-0144.json`  queue=supplierclaim  class=clean  tag=clean_multipage

### Batch 147
- `cases_train/supplierclaim/supplierclaim-0145.json`  queue=supplierclaim  class=clean  tag=clean_narrative
- `cases_train/supplierclaim/supplierclaim-0146.json`  queue=supplierclaim  class=clean  tag=clean_structured
- `cases_train/supplierclaim/supplierclaim-0147.json`  queue=supplierclaim  class=compound  tag=compound

### Batch 148
- `cases_train/calibration/calibration-0001.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0002.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0003.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 149
- `cases_train/calibration/calibration-0004.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0005.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0006.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 150
- `cases_train/calibration/calibration-0007.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0008.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0009.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 151
- `cases_train/calibration/calibration-0010.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0011.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0012.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 152
- `cases_train/calibration/calibration-0013.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0014.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0015.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 153
- `cases_train/calibration/calibration-0016.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0017.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0018.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 154
- `cases_train/calibration/calibration-0019.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0020.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0021.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 155
- `cases_train/calibration/calibration-0022.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0023.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0024.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 156
- `cases_train/calibration/calibration-0025.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0026.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0027.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 157
- `cases_train/calibration/calibration-0028.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0029.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0030.json`  queue=calibration  class=compound  tag=compound

### Batch 158
- `cases_train/calibration/calibration-0031.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0032.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0033.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 159
- `cases_train/calibration/calibration-0034.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0035.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0036.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 160
- `cases_train/calibration/calibration-0037.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0038.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0039.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 161
- `cases_train/calibration/calibration-0040.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0041.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0042.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 162
- `cases_train/calibration/calibration-0043.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0044.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0045.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 163
- `cases_train/calibration/calibration-0046.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0047.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0048.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 164
- `cases_train/calibration/calibration-0049.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0050.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0051.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 165
- `cases_train/calibration/calibration-0052.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0053.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0054.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 166
- `cases_train/calibration/calibration-0055.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0056.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0057.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 167
- `cases_train/calibration/calibration-0058.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0059.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0060.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 168
- `cases_train/calibration/calibration-0061.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0062.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0063.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 169
- `cases_train/calibration/calibration-0064.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0065.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0066.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 170
- `cases_train/calibration/calibration-0067.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0068.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0069.json`  queue=calibration  class=compound  tag=compound

### Batch 171
- `cases_train/calibration/calibration-0070.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0071.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0072.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 172
- `cases_train/calibration/calibration-0073.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0074.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0075.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 173
- `cases_train/calibration/calibration-0076.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0077.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0078.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 174
- `cases_train/calibration/calibration-0079.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0080.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0081.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 175
- `cases_train/calibration/calibration-0082.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0083.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0084.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 176
- `cases_train/calibration/calibration-0085.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0086.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0087.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 177
- `cases_train/calibration/calibration-0088.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0089.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0090.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 178
- `cases_train/calibration/calibration-0091.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0092.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0093.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 179
- `cases_train/calibration/calibration-0094.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0095.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0096.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 180
- `cases_train/calibration/calibration-0097.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0098.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0099.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 181
- `cases_train/calibration/calibration-0100.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0101.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0102.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 182
- `cases_train/calibration/calibration-0103.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0104.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0105.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 183
- `cases_train/calibration/calibration-0106.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0107.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0108.json`  queue=calibration  class=compound  tag=compound

### Batch 184
- `cases_train/calibration/calibration-0109.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0110.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0111.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 185
- `cases_train/calibration/calibration-0112.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0113.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0114.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 186
- `cases_train/calibration/calibration-0115.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0116.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0117.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 187
- `cases_train/calibration/calibration-0118.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0119.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0120.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 188
- `cases_train/calibration/calibration-0121.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0122.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0123.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 189
- `cases_train/calibration/calibration-0124.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0125.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0126.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 190
- `cases_train/calibration/calibration-0127.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0128.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0129.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 191
- `cases_train/calibration/calibration-0130.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0131.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0132.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 192
- `cases_train/calibration/calibration-0133.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0134.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0135.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 193
- `cases_train/calibration/calibration-0136.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0137.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0138.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 194
- `cases_train/calibration/calibration-0139.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0140.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0141.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 195
- `cases_train/calibration/calibration-0142.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0143.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0144.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 196
- `cases_train/calibration/calibration-0145.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0146.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0147.json`  queue=calibration  class=compound  tag=compound

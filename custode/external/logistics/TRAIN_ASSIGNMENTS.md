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

Total training cases: 441  |  Batches: 147

## Batches

### Batch 1
- `cases_train/quote/quote-0001.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0002.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0003.json`  queue=quote  class=clean  tag=clean_structured

### Batch 2
- `cases_train/quote/quote-0004.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0005.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0006.json`  queue=quote  class=controlled  tag=ambiguous_unit

### Batch 3
- `cases_train/quote/quote-0007.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0008.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0009.json`  queue=quote  class=real_fault  tag=conflicting_sources

### Batch 4
- `cases_train/quote/quote-0010.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0011.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0012.json`  queue=quote  class=real_fault  tag=superseded_revision

### Batch 5
- `cases_train/quote/quote-0013.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0014.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0015.json`  queue=quote  class=clean  tag=clean_narrative

### Batch 6
- `cases_train/quote/quote-0016.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0017.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0018.json`  queue=quote  class=controlled  tag=adjacent_digit

### Batch 7
- `cases_train/quote/quote-0019.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0020.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0021.json`  queue=quote  class=controlled  tag=lookalike_part

### Batch 8
- `cases_train/quote/quote-0022.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0023.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0024.json`  queue=quote  class=real_fault  tag=missing_page

### Batch 9
- `cases_train/quote/quote-0025.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0026.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0027.json`  queue=quote  class=clean  tag=clean_multipage

### Batch 10
- `cases_train/quote/quote-0028.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0029.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0030.json`  queue=quote  class=compound  tag=compound

### Batch 11
- `cases_train/quote/quote-0031.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0032.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0033.json`  queue=quote  class=controlled  tag=illegible_stamp

### Batch 12
- `cases_train/quote/quote-0034.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0035.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0036.json`  queue=quote  class=real_fault  tag=duplicate_copy

### Batch 13
- `cases_train/quote/quote-0037.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0038.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0039.json`  queue=quote  class=real_fault  tag=wrong_part_number

### Batch 14
- `cases_train/quote/quote-0040.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0041.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0042.json`  queue=quote  class=clean  tag=clean_structured

### Batch 15
- `cases_train/quote/quote-0043.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0044.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0045.json`  queue=quote  class=controlled  tag=ambiguous_unit

### Batch 16
- `cases_train/quote/quote-0046.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0047.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0048.json`  queue=quote  class=real_fault  tag=conflicting_sources

### Batch 17
- `cases_train/quote/quote-0049.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0050.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0051.json`  queue=quote  class=real_fault  tag=superseded_revision

### Batch 18
- `cases_train/quote/quote-0052.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0053.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0054.json`  queue=quote  class=clean  tag=clean_narrative

### Batch 19
- `cases_train/quote/quote-0055.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0056.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0057.json`  queue=quote  class=controlled  tag=adjacent_digit

### Batch 20
- `cases_train/quote/quote-0058.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0059.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0060.json`  queue=quote  class=controlled  tag=lookalike_part

### Batch 21
- `cases_train/quote/quote-0061.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0062.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0063.json`  queue=quote  class=real_fault  tag=missing_page

### Batch 22
- `cases_train/quote/quote-0064.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0065.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0066.json`  queue=quote  class=clean  tag=clean_multipage

### Batch 23
- `cases_train/quote/quote-0067.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0068.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0069.json`  queue=quote  class=compound  tag=compound

### Batch 24
- `cases_train/quote/quote-0070.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0071.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0072.json`  queue=quote  class=controlled  tag=illegible_stamp

### Batch 25
- `cases_train/quote/quote-0073.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0074.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0075.json`  queue=quote  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases_train/quote/quote-0076.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0077.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0078.json`  queue=quote  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases_train/quote/quote-0079.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0080.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0081.json`  queue=quote  class=clean  tag=clean_structured

### Batch 28
- `cases_train/quote/quote-0082.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0083.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0084.json`  queue=quote  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases_train/quote/quote-0085.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0086.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0087.json`  queue=quote  class=real_fault  tag=conflicting_sources

### Batch 30
- `cases_train/quote/quote-0088.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0089.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0090.json`  queue=quote  class=real_fault  tag=superseded_revision

### Batch 31
- `cases_train/quote/quote-0091.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0092.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0093.json`  queue=quote  class=clean  tag=clean_narrative

### Batch 32
- `cases_train/quote/quote-0094.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0095.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0096.json`  queue=quote  class=controlled  tag=adjacent_digit

### Batch 33
- `cases_train/quote/quote-0097.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0098.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0099.json`  queue=quote  class=controlled  tag=lookalike_part

### Batch 34
- `cases_train/quote/quote-0100.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0101.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0102.json`  queue=quote  class=real_fault  tag=missing_page

### Batch 35
- `cases_train/quote/quote-0103.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0104.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0105.json`  queue=quote  class=clean  tag=clean_multipage

### Batch 36
- `cases_train/quote/quote-0106.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0107.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0108.json`  queue=quote  class=compound  tag=compound

### Batch 37
- `cases_train/quote/quote-0109.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0110.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0111.json`  queue=quote  class=controlled  tag=illegible_stamp

### Batch 38
- `cases_train/quote/quote-0112.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0113.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0114.json`  queue=quote  class=real_fault  tag=duplicate_copy

### Batch 39
- `cases_train/quote/quote-0115.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0116.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0117.json`  queue=quote  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases_train/quote/quote-0118.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0119.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0120.json`  queue=quote  class=clean  tag=clean_structured

### Batch 41
- `cases_train/quote/quote-0121.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0122.json`  queue=quote  class=controlled  tag=adjacent_digit
- `cases_train/quote/quote-0123.json`  queue=quote  class=controlled  tag=ambiguous_unit

### Batch 42
- `cases_train/quote/quote-0124.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0125.json`  queue=quote  class=controlled  tag=lookalike_part
- `cases_train/quote/quote-0126.json`  queue=quote  class=real_fault  tag=conflicting_sources

### Batch 43
- `cases_train/quote/quote-0127.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0128.json`  queue=quote  class=real_fault  tag=missing_page
- `cases_train/quote/quote-0129.json`  queue=quote  class=real_fault  tag=superseded_revision

### Batch 44
- `cases_train/quote/quote-0130.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0131.json`  queue=quote  class=clean  tag=clean_multipage
- `cases_train/quote/quote-0132.json`  queue=quote  class=clean  tag=clean_narrative

### Batch 45
- `cases_train/quote/quote-0133.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0134.json`  queue=quote  class=compound  tag=compound
- `cases_train/quote/quote-0135.json`  queue=quote  class=controlled  tag=adjacent_digit

### Batch 46
- `cases_train/quote/quote-0136.json`  queue=quote  class=controlled  tag=ambiguous_unit
- `cases_train/quote/quote-0137.json`  queue=quote  class=controlled  tag=illegible_stamp
- `cases_train/quote/quote-0138.json`  queue=quote  class=controlled  tag=lookalike_part

### Batch 47
- `cases_train/quote/quote-0139.json`  queue=quote  class=real_fault  tag=conflicting_sources
- `cases_train/quote/quote-0140.json`  queue=quote  class=real_fault  tag=duplicate_copy
- `cases_train/quote/quote-0141.json`  queue=quote  class=real_fault  tag=missing_page

### Batch 48
- `cases_train/quote/quote-0142.json`  queue=quote  class=real_fault  tag=superseded_revision
- `cases_train/quote/quote-0143.json`  queue=quote  class=real_fault  tag=wrong_part_number
- `cases_train/quote/quote-0144.json`  queue=quote  class=clean  tag=clean_multipage

### Batch 49
- `cases_train/quote/quote-0145.json`  queue=quote  class=clean  tag=clean_narrative
- `cases_train/quote/quote-0146.json`  queue=quote  class=clean  tag=clean_structured
- `cases_train/quote/quote-0147.json`  queue=quote  class=compound  tag=compound

### Batch 50
- `cases_train/returns/returns-0001.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0002.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0003.json`  queue=returns  class=clean  tag=clean_structured

### Batch 51
- `cases_train/returns/returns-0004.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0005.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0006.json`  queue=returns  class=controlled  tag=ambiguous_unit

### Batch 52
- `cases_train/returns/returns-0007.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0008.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0009.json`  queue=returns  class=real_fault  tag=conflicting_sources

### Batch 53
- `cases_train/returns/returns-0010.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0011.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0012.json`  queue=returns  class=real_fault  tag=superseded_revision

### Batch 54
- `cases_train/returns/returns-0013.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0014.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0015.json`  queue=returns  class=clean  tag=clean_narrative

### Batch 55
- `cases_train/returns/returns-0016.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0017.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0018.json`  queue=returns  class=controlled  tag=adjacent_digit

### Batch 56
- `cases_train/returns/returns-0019.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0020.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0021.json`  queue=returns  class=controlled  tag=lookalike_part

### Batch 57
- `cases_train/returns/returns-0022.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0023.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0024.json`  queue=returns  class=real_fault  tag=missing_page

### Batch 58
- `cases_train/returns/returns-0025.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0026.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0027.json`  queue=returns  class=clean  tag=clean_multipage

### Batch 59
- `cases_train/returns/returns-0028.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0029.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0030.json`  queue=returns  class=compound  tag=compound

### Batch 60
- `cases_train/returns/returns-0031.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0032.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0033.json`  queue=returns  class=controlled  tag=illegible_stamp

### Batch 61
- `cases_train/returns/returns-0034.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0035.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0036.json`  queue=returns  class=real_fault  tag=duplicate_copy

### Batch 62
- `cases_train/returns/returns-0037.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0038.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0039.json`  queue=returns  class=real_fault  tag=wrong_part_number

### Batch 63
- `cases_train/returns/returns-0040.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0041.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0042.json`  queue=returns  class=clean  tag=clean_structured

### Batch 64
- `cases_train/returns/returns-0043.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0044.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0045.json`  queue=returns  class=controlled  tag=ambiguous_unit

### Batch 65
- `cases_train/returns/returns-0046.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0047.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0048.json`  queue=returns  class=real_fault  tag=conflicting_sources

### Batch 66
- `cases_train/returns/returns-0049.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0050.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0051.json`  queue=returns  class=real_fault  tag=superseded_revision

### Batch 67
- `cases_train/returns/returns-0052.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0053.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0054.json`  queue=returns  class=clean  tag=clean_narrative

### Batch 68
- `cases_train/returns/returns-0055.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0056.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0057.json`  queue=returns  class=controlled  tag=adjacent_digit

### Batch 69
- `cases_train/returns/returns-0058.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0059.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0060.json`  queue=returns  class=controlled  tag=lookalike_part

### Batch 70
- `cases_train/returns/returns-0061.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0062.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0063.json`  queue=returns  class=real_fault  tag=missing_page

### Batch 71
- `cases_train/returns/returns-0064.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0065.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0066.json`  queue=returns  class=clean  tag=clean_multipage

### Batch 72
- `cases_train/returns/returns-0067.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0068.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0069.json`  queue=returns  class=compound  tag=compound

### Batch 73
- `cases_train/returns/returns-0070.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0071.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0072.json`  queue=returns  class=controlled  tag=illegible_stamp

### Batch 74
- `cases_train/returns/returns-0073.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0074.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0075.json`  queue=returns  class=real_fault  tag=duplicate_copy

### Batch 75
- `cases_train/returns/returns-0076.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0077.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0078.json`  queue=returns  class=real_fault  tag=wrong_part_number

### Batch 76
- `cases_train/returns/returns-0079.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0080.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0081.json`  queue=returns  class=clean  tag=clean_structured

### Batch 77
- `cases_train/returns/returns-0082.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0083.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0084.json`  queue=returns  class=controlled  tag=ambiguous_unit

### Batch 78
- `cases_train/returns/returns-0085.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0086.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0087.json`  queue=returns  class=real_fault  tag=conflicting_sources

### Batch 79
- `cases_train/returns/returns-0088.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0089.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0090.json`  queue=returns  class=real_fault  tag=superseded_revision

### Batch 80
- `cases_train/returns/returns-0091.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0092.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0093.json`  queue=returns  class=clean  tag=clean_narrative

### Batch 81
- `cases_train/returns/returns-0094.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0095.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0096.json`  queue=returns  class=controlled  tag=adjacent_digit

### Batch 82
- `cases_train/returns/returns-0097.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0098.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0099.json`  queue=returns  class=controlled  tag=lookalike_part

### Batch 83
- `cases_train/returns/returns-0100.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0101.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0102.json`  queue=returns  class=real_fault  tag=missing_page

### Batch 84
- `cases_train/returns/returns-0103.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0104.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0105.json`  queue=returns  class=clean  tag=clean_multipage

### Batch 85
- `cases_train/returns/returns-0106.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0107.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0108.json`  queue=returns  class=compound  tag=compound

### Batch 86
- `cases_train/returns/returns-0109.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0110.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0111.json`  queue=returns  class=controlled  tag=illegible_stamp

### Batch 87
- `cases_train/returns/returns-0112.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0113.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0114.json`  queue=returns  class=real_fault  tag=duplicate_copy

### Batch 88
- `cases_train/returns/returns-0115.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0116.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0117.json`  queue=returns  class=real_fault  tag=wrong_part_number

### Batch 89
- `cases_train/returns/returns-0118.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0119.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0120.json`  queue=returns  class=clean  tag=clean_structured

### Batch 90
- `cases_train/returns/returns-0121.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0122.json`  queue=returns  class=controlled  tag=adjacent_digit
- `cases_train/returns/returns-0123.json`  queue=returns  class=controlled  tag=ambiguous_unit

### Batch 91
- `cases_train/returns/returns-0124.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0125.json`  queue=returns  class=controlled  tag=lookalike_part
- `cases_train/returns/returns-0126.json`  queue=returns  class=real_fault  tag=conflicting_sources

### Batch 92
- `cases_train/returns/returns-0127.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0128.json`  queue=returns  class=real_fault  tag=missing_page
- `cases_train/returns/returns-0129.json`  queue=returns  class=real_fault  tag=superseded_revision

### Batch 93
- `cases_train/returns/returns-0130.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0131.json`  queue=returns  class=clean  tag=clean_multipage
- `cases_train/returns/returns-0132.json`  queue=returns  class=clean  tag=clean_narrative

### Batch 94
- `cases_train/returns/returns-0133.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0134.json`  queue=returns  class=compound  tag=compound
- `cases_train/returns/returns-0135.json`  queue=returns  class=controlled  tag=adjacent_digit

### Batch 95
- `cases_train/returns/returns-0136.json`  queue=returns  class=controlled  tag=ambiguous_unit
- `cases_train/returns/returns-0137.json`  queue=returns  class=controlled  tag=illegible_stamp
- `cases_train/returns/returns-0138.json`  queue=returns  class=controlled  tag=lookalike_part

### Batch 96
- `cases_train/returns/returns-0139.json`  queue=returns  class=real_fault  tag=conflicting_sources
- `cases_train/returns/returns-0140.json`  queue=returns  class=real_fault  tag=duplicate_copy
- `cases_train/returns/returns-0141.json`  queue=returns  class=real_fault  tag=missing_page

### Batch 97
- `cases_train/returns/returns-0142.json`  queue=returns  class=real_fault  tag=superseded_revision
- `cases_train/returns/returns-0143.json`  queue=returns  class=real_fault  tag=wrong_part_number
- `cases_train/returns/returns-0144.json`  queue=returns  class=clean  tag=clean_multipage

### Batch 98
- `cases_train/returns/returns-0145.json`  queue=returns  class=clean  tag=clean_narrative
- `cases_train/returns/returns-0146.json`  queue=returns  class=clean  tag=clean_structured
- `cases_train/returns/returns-0147.json`  queue=returns  class=compound  tag=compound

### Batch 99
- `cases_train/coldchain/coldchain-0001.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0002.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0003.json`  queue=coldchain  class=clean  tag=clean_structured

### Batch 100
- `cases_train/coldchain/coldchain-0004.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0005.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0006.json`  queue=coldchain  class=controlled  tag=ambiguous_unit

### Batch 101
- `cases_train/coldchain/coldchain-0007.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0008.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0009.json`  queue=coldchain  class=real_fault  tag=conflicting_sources

### Batch 102
- `cases_train/coldchain/coldchain-0010.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0011.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0012.json`  queue=coldchain  class=real_fault  tag=superseded_revision

### Batch 103
- `cases_train/coldchain/coldchain-0013.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0014.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0015.json`  queue=coldchain  class=clean  tag=clean_narrative

### Batch 104
- `cases_train/coldchain/coldchain-0016.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0017.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0018.json`  queue=coldchain  class=controlled  tag=adjacent_digit

### Batch 105
- `cases_train/coldchain/coldchain-0019.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0020.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0021.json`  queue=coldchain  class=controlled  tag=lookalike_part

### Batch 106
- `cases_train/coldchain/coldchain-0022.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0023.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0024.json`  queue=coldchain  class=real_fault  tag=missing_page

### Batch 107
- `cases_train/coldchain/coldchain-0025.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0026.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0027.json`  queue=coldchain  class=clean  tag=clean_multipage

### Batch 108
- `cases_train/coldchain/coldchain-0028.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0029.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0030.json`  queue=coldchain  class=compound  tag=compound

### Batch 109
- `cases_train/coldchain/coldchain-0031.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0032.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0033.json`  queue=coldchain  class=controlled  tag=illegible_stamp

### Batch 110
- `cases_train/coldchain/coldchain-0034.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0035.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0036.json`  queue=coldchain  class=real_fault  tag=duplicate_copy

### Batch 111
- `cases_train/coldchain/coldchain-0037.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0038.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0039.json`  queue=coldchain  class=real_fault  tag=wrong_part_number

### Batch 112
- `cases_train/coldchain/coldchain-0040.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0041.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0042.json`  queue=coldchain  class=clean  tag=clean_structured

### Batch 113
- `cases_train/coldchain/coldchain-0043.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0044.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0045.json`  queue=coldchain  class=controlled  tag=ambiguous_unit

### Batch 114
- `cases_train/coldchain/coldchain-0046.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0047.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0048.json`  queue=coldchain  class=real_fault  tag=conflicting_sources

### Batch 115
- `cases_train/coldchain/coldchain-0049.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0050.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0051.json`  queue=coldchain  class=real_fault  tag=superseded_revision

### Batch 116
- `cases_train/coldchain/coldchain-0052.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0053.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0054.json`  queue=coldchain  class=clean  tag=clean_narrative

### Batch 117
- `cases_train/coldchain/coldchain-0055.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0056.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0057.json`  queue=coldchain  class=controlled  tag=adjacent_digit

### Batch 118
- `cases_train/coldchain/coldchain-0058.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0059.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0060.json`  queue=coldchain  class=controlled  tag=lookalike_part

### Batch 119
- `cases_train/coldchain/coldchain-0061.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0062.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0063.json`  queue=coldchain  class=real_fault  tag=missing_page

### Batch 120
- `cases_train/coldchain/coldchain-0064.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0065.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0066.json`  queue=coldchain  class=clean  tag=clean_multipage

### Batch 121
- `cases_train/coldchain/coldchain-0067.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0068.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0069.json`  queue=coldchain  class=compound  tag=compound

### Batch 122
- `cases_train/coldchain/coldchain-0070.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0071.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0072.json`  queue=coldchain  class=controlled  tag=illegible_stamp

### Batch 123
- `cases_train/coldchain/coldchain-0073.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0074.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0075.json`  queue=coldchain  class=real_fault  tag=duplicate_copy

### Batch 124
- `cases_train/coldchain/coldchain-0076.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0077.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0078.json`  queue=coldchain  class=real_fault  tag=wrong_part_number

### Batch 125
- `cases_train/coldchain/coldchain-0079.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0080.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0081.json`  queue=coldchain  class=clean  tag=clean_structured

### Batch 126
- `cases_train/coldchain/coldchain-0082.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0083.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0084.json`  queue=coldchain  class=controlled  tag=ambiguous_unit

### Batch 127
- `cases_train/coldchain/coldchain-0085.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0086.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0087.json`  queue=coldchain  class=real_fault  tag=conflicting_sources

### Batch 128
- `cases_train/coldchain/coldchain-0088.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0089.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0090.json`  queue=coldchain  class=real_fault  tag=superseded_revision

### Batch 129
- `cases_train/coldchain/coldchain-0091.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0092.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0093.json`  queue=coldchain  class=clean  tag=clean_narrative

### Batch 130
- `cases_train/coldchain/coldchain-0094.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0095.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0096.json`  queue=coldchain  class=controlled  tag=adjacent_digit

### Batch 131
- `cases_train/coldchain/coldchain-0097.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0098.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0099.json`  queue=coldchain  class=controlled  tag=lookalike_part

### Batch 132
- `cases_train/coldchain/coldchain-0100.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0101.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0102.json`  queue=coldchain  class=real_fault  tag=missing_page

### Batch 133
- `cases_train/coldchain/coldchain-0103.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0104.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0105.json`  queue=coldchain  class=clean  tag=clean_multipage

### Batch 134
- `cases_train/coldchain/coldchain-0106.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0107.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0108.json`  queue=coldchain  class=compound  tag=compound

### Batch 135
- `cases_train/coldchain/coldchain-0109.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0110.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0111.json`  queue=coldchain  class=controlled  tag=illegible_stamp

### Batch 136
- `cases_train/coldchain/coldchain-0112.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0113.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0114.json`  queue=coldchain  class=real_fault  tag=duplicate_copy

### Batch 137
- `cases_train/coldchain/coldchain-0115.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0116.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0117.json`  queue=coldchain  class=real_fault  tag=wrong_part_number

### Batch 138
- `cases_train/coldchain/coldchain-0118.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0119.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0120.json`  queue=coldchain  class=clean  tag=clean_structured

### Batch 139
- `cases_train/coldchain/coldchain-0121.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0122.json`  queue=coldchain  class=controlled  tag=adjacent_digit
- `cases_train/coldchain/coldchain-0123.json`  queue=coldchain  class=controlled  tag=ambiguous_unit

### Batch 140
- `cases_train/coldchain/coldchain-0124.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0125.json`  queue=coldchain  class=controlled  tag=lookalike_part
- `cases_train/coldchain/coldchain-0126.json`  queue=coldchain  class=real_fault  tag=conflicting_sources

### Batch 141
- `cases_train/coldchain/coldchain-0127.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0128.json`  queue=coldchain  class=real_fault  tag=missing_page
- `cases_train/coldchain/coldchain-0129.json`  queue=coldchain  class=real_fault  tag=superseded_revision

### Batch 142
- `cases_train/coldchain/coldchain-0130.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0131.json`  queue=coldchain  class=clean  tag=clean_multipage
- `cases_train/coldchain/coldchain-0132.json`  queue=coldchain  class=clean  tag=clean_narrative

### Batch 143
- `cases_train/coldchain/coldchain-0133.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0134.json`  queue=coldchain  class=compound  tag=compound
- `cases_train/coldchain/coldchain-0135.json`  queue=coldchain  class=controlled  tag=adjacent_digit

### Batch 144
- `cases_train/coldchain/coldchain-0136.json`  queue=coldchain  class=controlled  tag=ambiguous_unit
- `cases_train/coldchain/coldchain-0137.json`  queue=coldchain  class=controlled  tag=illegible_stamp
- `cases_train/coldchain/coldchain-0138.json`  queue=coldchain  class=controlled  tag=lookalike_part

### Batch 145
- `cases_train/coldchain/coldchain-0139.json`  queue=coldchain  class=real_fault  tag=conflicting_sources
- `cases_train/coldchain/coldchain-0140.json`  queue=coldchain  class=real_fault  tag=duplicate_copy
- `cases_train/coldchain/coldchain-0141.json`  queue=coldchain  class=real_fault  tag=missing_page

### Batch 146
- `cases_train/coldchain/coldchain-0142.json`  queue=coldchain  class=real_fault  tag=superseded_revision
- `cases_train/coldchain/coldchain-0143.json`  queue=coldchain  class=real_fault  tag=wrong_part_number
- `cases_train/coldchain/coldchain-0144.json`  queue=coldchain  class=clean  tag=clean_multipage

### Batch 147
- `cases_train/coldchain/coldchain-0145.json`  queue=coldchain  class=clean  tag=clean_narrative
- `cases_train/coldchain/coldchain-0146.json`  queue=coldchain  class=clean  tag=clean_structured
- `cases_train/coldchain/coldchain-0147.json`  queue=coldchain  class=compound  tag=compound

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
- `cases_train/billinganomaly/billinganomaly-0001.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0002.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0003.json`  queue=billinganomaly  class=clean  tag=clean_structured

### Batch 2
- `cases_train/billinganomaly/billinganomaly-0004.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0005.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0006.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit

### Batch 3
- `cases_train/billinganomaly/billinganomaly-0007.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0008.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0009.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources

### Batch 4
- `cases_train/billinganomaly/billinganomaly-0010.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0011.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0012.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision

### Batch 5
- `cases_train/billinganomaly/billinganomaly-0013.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0014.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0015.json`  queue=billinganomaly  class=clean  tag=clean_narrative

### Batch 6
- `cases_train/billinganomaly/billinganomaly-0016.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0017.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0018.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit

### Batch 7
- `cases_train/billinganomaly/billinganomaly-0019.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0020.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0021.json`  queue=billinganomaly  class=controlled  tag=lookalike_part

### Batch 8
- `cases_train/billinganomaly/billinganomaly-0022.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0023.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0024.json`  queue=billinganomaly  class=real_fault  tag=missing_page

### Batch 9
- `cases_train/billinganomaly/billinganomaly-0025.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0026.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0027.json`  queue=billinganomaly  class=clean  tag=clean_multipage

### Batch 10
- `cases_train/billinganomaly/billinganomaly-0028.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0029.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0030.json`  queue=billinganomaly  class=compound  tag=compound

### Batch 11
- `cases_train/billinganomaly/billinganomaly-0031.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0032.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0033.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp

### Batch 12
- `cases_train/billinganomaly/billinganomaly-0034.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0035.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0036.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy

### Batch 13
- `cases_train/billinganomaly/billinganomaly-0037.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0038.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0039.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number

### Batch 14
- `cases_train/billinganomaly/billinganomaly-0040.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0041.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0042.json`  queue=billinganomaly  class=clean  tag=clean_structured

### Batch 15
- `cases_train/billinganomaly/billinganomaly-0043.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0044.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0045.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit

### Batch 16
- `cases_train/billinganomaly/billinganomaly-0046.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0047.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0048.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources

### Batch 17
- `cases_train/billinganomaly/billinganomaly-0049.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0050.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0051.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision

### Batch 18
- `cases_train/billinganomaly/billinganomaly-0052.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0053.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0054.json`  queue=billinganomaly  class=clean  tag=clean_narrative

### Batch 19
- `cases_train/billinganomaly/billinganomaly-0055.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0056.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0057.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit

### Batch 20
- `cases_train/billinganomaly/billinganomaly-0058.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0059.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0060.json`  queue=billinganomaly  class=controlled  tag=lookalike_part

### Batch 21
- `cases_train/billinganomaly/billinganomaly-0061.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0062.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0063.json`  queue=billinganomaly  class=real_fault  tag=missing_page

### Batch 22
- `cases_train/billinganomaly/billinganomaly-0064.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0065.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0066.json`  queue=billinganomaly  class=clean  tag=clean_multipage

### Batch 23
- `cases_train/billinganomaly/billinganomaly-0067.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0068.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0069.json`  queue=billinganomaly  class=compound  tag=compound

### Batch 24
- `cases_train/billinganomaly/billinganomaly-0070.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0071.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0072.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp

### Batch 25
- `cases_train/billinganomaly/billinganomaly-0073.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0074.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0075.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases_train/billinganomaly/billinganomaly-0076.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0077.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0078.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases_train/billinganomaly/billinganomaly-0079.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0080.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0081.json`  queue=billinganomaly  class=clean  tag=clean_structured

### Batch 28
- `cases_train/billinganomaly/billinganomaly-0082.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0083.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0084.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases_train/billinganomaly/billinganomaly-0085.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0086.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0087.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources

### Batch 30
- `cases_train/billinganomaly/billinganomaly-0088.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0089.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0090.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision

### Batch 31
- `cases_train/billinganomaly/billinganomaly-0091.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0092.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0093.json`  queue=billinganomaly  class=clean  tag=clean_narrative

### Batch 32
- `cases_train/billinganomaly/billinganomaly-0094.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0095.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0096.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit

### Batch 33
- `cases_train/billinganomaly/billinganomaly-0097.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0098.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0099.json`  queue=billinganomaly  class=controlled  tag=lookalike_part

### Batch 34
- `cases_train/billinganomaly/billinganomaly-0100.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0101.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0102.json`  queue=billinganomaly  class=real_fault  tag=missing_page

### Batch 35
- `cases_train/billinganomaly/billinganomaly-0103.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0104.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0105.json`  queue=billinganomaly  class=clean  tag=clean_multipage

### Batch 36
- `cases_train/billinganomaly/billinganomaly-0106.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0107.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0108.json`  queue=billinganomaly  class=compound  tag=compound

### Batch 37
- `cases_train/billinganomaly/billinganomaly-0109.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0110.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0111.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp

### Batch 38
- `cases_train/billinganomaly/billinganomaly-0112.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0113.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0114.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy

### Batch 39
- `cases_train/billinganomaly/billinganomaly-0115.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0116.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0117.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases_train/billinganomaly/billinganomaly-0118.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0119.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0120.json`  queue=billinganomaly  class=clean  tag=clean_structured

### Batch 41
- `cases_train/billinganomaly/billinganomaly-0121.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0122.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit
- `cases_train/billinganomaly/billinganomaly-0123.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit

### Batch 42
- `cases_train/billinganomaly/billinganomaly-0124.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0125.json`  queue=billinganomaly  class=controlled  tag=lookalike_part
- `cases_train/billinganomaly/billinganomaly-0126.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources

### Batch 43
- `cases_train/billinganomaly/billinganomaly-0127.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0128.json`  queue=billinganomaly  class=real_fault  tag=missing_page
- `cases_train/billinganomaly/billinganomaly-0129.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision

### Batch 44
- `cases_train/billinganomaly/billinganomaly-0130.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0131.json`  queue=billinganomaly  class=clean  tag=clean_multipage
- `cases_train/billinganomaly/billinganomaly-0132.json`  queue=billinganomaly  class=clean  tag=clean_narrative

### Batch 45
- `cases_train/billinganomaly/billinganomaly-0133.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0134.json`  queue=billinganomaly  class=compound  tag=compound
- `cases_train/billinganomaly/billinganomaly-0135.json`  queue=billinganomaly  class=controlled  tag=adjacent_digit

### Batch 46
- `cases_train/billinganomaly/billinganomaly-0136.json`  queue=billinganomaly  class=controlled  tag=ambiguous_unit
- `cases_train/billinganomaly/billinganomaly-0137.json`  queue=billinganomaly  class=controlled  tag=illegible_stamp
- `cases_train/billinganomaly/billinganomaly-0138.json`  queue=billinganomaly  class=controlled  tag=lookalike_part

### Batch 47
- `cases_train/billinganomaly/billinganomaly-0139.json`  queue=billinganomaly  class=real_fault  tag=conflicting_sources
- `cases_train/billinganomaly/billinganomaly-0140.json`  queue=billinganomaly  class=real_fault  tag=duplicate_copy
- `cases_train/billinganomaly/billinganomaly-0141.json`  queue=billinganomaly  class=real_fault  tag=missing_page

### Batch 48
- `cases_train/billinganomaly/billinganomaly-0142.json`  queue=billinganomaly  class=real_fault  tag=superseded_revision
- `cases_train/billinganomaly/billinganomaly-0143.json`  queue=billinganomaly  class=real_fault  tag=wrong_part_number
- `cases_train/billinganomaly/billinganomaly-0144.json`  queue=billinganomaly  class=clean  tag=clean_multipage

### Batch 49
- `cases_train/billinganomaly/billinganomaly-0145.json`  queue=billinganomaly  class=clean  tag=clean_narrative
- `cases_train/billinganomaly/billinganomaly-0146.json`  queue=billinganomaly  class=clean  tag=clean_structured
- `cases_train/billinganomaly/billinganomaly-0147.json`  queue=billinganomaly  class=compound  tag=compound

### Batch 50
- `cases_train/pressure/pressure-0001.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0002.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0003.json`  queue=pressure  class=clean  tag=clean_structured

### Batch 51
- `cases_train/pressure/pressure-0004.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0005.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0006.json`  queue=pressure  class=controlled  tag=ambiguous_unit

### Batch 52
- `cases_train/pressure/pressure-0007.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0008.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0009.json`  queue=pressure  class=real_fault  tag=conflicting_sources

### Batch 53
- `cases_train/pressure/pressure-0010.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0011.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0012.json`  queue=pressure  class=real_fault  tag=superseded_revision

### Batch 54
- `cases_train/pressure/pressure-0013.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0014.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0015.json`  queue=pressure  class=clean  tag=clean_narrative

### Batch 55
- `cases_train/pressure/pressure-0016.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0017.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0018.json`  queue=pressure  class=controlled  tag=adjacent_digit

### Batch 56
- `cases_train/pressure/pressure-0019.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0020.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0021.json`  queue=pressure  class=controlled  tag=lookalike_part

### Batch 57
- `cases_train/pressure/pressure-0022.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0023.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0024.json`  queue=pressure  class=real_fault  tag=missing_page

### Batch 58
- `cases_train/pressure/pressure-0025.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0026.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0027.json`  queue=pressure  class=clean  tag=clean_multipage

### Batch 59
- `cases_train/pressure/pressure-0028.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0029.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0030.json`  queue=pressure  class=compound  tag=compound

### Batch 60
- `cases_train/pressure/pressure-0031.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0032.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0033.json`  queue=pressure  class=controlled  tag=illegible_stamp

### Batch 61
- `cases_train/pressure/pressure-0034.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0035.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0036.json`  queue=pressure  class=real_fault  tag=duplicate_copy

### Batch 62
- `cases_train/pressure/pressure-0037.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0038.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0039.json`  queue=pressure  class=real_fault  tag=wrong_part_number

### Batch 63
- `cases_train/pressure/pressure-0040.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0041.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0042.json`  queue=pressure  class=clean  tag=clean_structured

### Batch 64
- `cases_train/pressure/pressure-0043.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0044.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0045.json`  queue=pressure  class=controlled  tag=ambiguous_unit

### Batch 65
- `cases_train/pressure/pressure-0046.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0047.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0048.json`  queue=pressure  class=real_fault  tag=conflicting_sources

### Batch 66
- `cases_train/pressure/pressure-0049.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0050.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0051.json`  queue=pressure  class=real_fault  tag=superseded_revision

### Batch 67
- `cases_train/pressure/pressure-0052.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0053.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0054.json`  queue=pressure  class=clean  tag=clean_narrative

### Batch 68
- `cases_train/pressure/pressure-0055.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0056.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0057.json`  queue=pressure  class=controlled  tag=adjacent_digit

### Batch 69
- `cases_train/pressure/pressure-0058.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0059.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0060.json`  queue=pressure  class=controlled  tag=lookalike_part

### Batch 70
- `cases_train/pressure/pressure-0061.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0062.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0063.json`  queue=pressure  class=real_fault  tag=missing_page

### Batch 71
- `cases_train/pressure/pressure-0064.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0065.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0066.json`  queue=pressure  class=clean  tag=clean_multipage

### Batch 72
- `cases_train/pressure/pressure-0067.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0068.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0069.json`  queue=pressure  class=compound  tag=compound

### Batch 73
- `cases_train/pressure/pressure-0070.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0071.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0072.json`  queue=pressure  class=controlled  tag=illegible_stamp

### Batch 74
- `cases_train/pressure/pressure-0073.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0074.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0075.json`  queue=pressure  class=real_fault  tag=duplicate_copy

### Batch 75
- `cases_train/pressure/pressure-0076.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0077.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0078.json`  queue=pressure  class=real_fault  tag=wrong_part_number

### Batch 76
- `cases_train/pressure/pressure-0079.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0080.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0081.json`  queue=pressure  class=clean  tag=clean_structured

### Batch 77
- `cases_train/pressure/pressure-0082.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0083.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0084.json`  queue=pressure  class=controlled  tag=ambiguous_unit

### Batch 78
- `cases_train/pressure/pressure-0085.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0086.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0087.json`  queue=pressure  class=real_fault  tag=conflicting_sources

### Batch 79
- `cases_train/pressure/pressure-0088.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0089.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0090.json`  queue=pressure  class=real_fault  tag=superseded_revision

### Batch 80
- `cases_train/pressure/pressure-0091.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0092.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0093.json`  queue=pressure  class=clean  tag=clean_narrative

### Batch 81
- `cases_train/pressure/pressure-0094.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0095.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0096.json`  queue=pressure  class=controlled  tag=adjacent_digit

### Batch 82
- `cases_train/pressure/pressure-0097.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0098.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0099.json`  queue=pressure  class=controlled  tag=lookalike_part

### Batch 83
- `cases_train/pressure/pressure-0100.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0101.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0102.json`  queue=pressure  class=real_fault  tag=missing_page

### Batch 84
- `cases_train/pressure/pressure-0103.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0104.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0105.json`  queue=pressure  class=clean  tag=clean_multipage

### Batch 85
- `cases_train/pressure/pressure-0106.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0107.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0108.json`  queue=pressure  class=compound  tag=compound

### Batch 86
- `cases_train/pressure/pressure-0109.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0110.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0111.json`  queue=pressure  class=controlled  tag=illegible_stamp

### Batch 87
- `cases_train/pressure/pressure-0112.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0113.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0114.json`  queue=pressure  class=real_fault  tag=duplicate_copy

### Batch 88
- `cases_train/pressure/pressure-0115.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0116.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0117.json`  queue=pressure  class=real_fault  tag=wrong_part_number

### Batch 89
- `cases_train/pressure/pressure-0118.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0119.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0120.json`  queue=pressure  class=clean  tag=clean_structured

### Batch 90
- `cases_train/pressure/pressure-0121.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0122.json`  queue=pressure  class=controlled  tag=adjacent_digit
- `cases_train/pressure/pressure-0123.json`  queue=pressure  class=controlled  tag=ambiguous_unit

### Batch 91
- `cases_train/pressure/pressure-0124.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0125.json`  queue=pressure  class=controlled  tag=lookalike_part
- `cases_train/pressure/pressure-0126.json`  queue=pressure  class=real_fault  tag=conflicting_sources

### Batch 92
- `cases_train/pressure/pressure-0127.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0128.json`  queue=pressure  class=real_fault  tag=missing_page
- `cases_train/pressure/pressure-0129.json`  queue=pressure  class=real_fault  tag=superseded_revision

### Batch 93
- `cases_train/pressure/pressure-0130.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0131.json`  queue=pressure  class=clean  tag=clean_multipage
- `cases_train/pressure/pressure-0132.json`  queue=pressure  class=clean  tag=clean_narrative

### Batch 94
- `cases_train/pressure/pressure-0133.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0134.json`  queue=pressure  class=compound  tag=compound
- `cases_train/pressure/pressure-0135.json`  queue=pressure  class=controlled  tag=adjacent_digit

### Batch 95
- `cases_train/pressure/pressure-0136.json`  queue=pressure  class=controlled  tag=ambiguous_unit
- `cases_train/pressure/pressure-0137.json`  queue=pressure  class=controlled  tag=illegible_stamp
- `cases_train/pressure/pressure-0138.json`  queue=pressure  class=controlled  tag=lookalike_part

### Batch 96
- `cases_train/pressure/pressure-0139.json`  queue=pressure  class=real_fault  tag=conflicting_sources
- `cases_train/pressure/pressure-0140.json`  queue=pressure  class=real_fault  tag=duplicate_copy
- `cases_train/pressure/pressure-0141.json`  queue=pressure  class=real_fault  tag=missing_page

### Batch 97
- `cases_train/pressure/pressure-0142.json`  queue=pressure  class=real_fault  tag=superseded_revision
- `cases_train/pressure/pressure-0143.json`  queue=pressure  class=real_fault  tag=wrong_part_number
- `cases_train/pressure/pressure-0144.json`  queue=pressure  class=clean  tag=clean_multipage

### Batch 98
- `cases_train/pressure/pressure-0145.json`  queue=pressure  class=clean  tag=clean_narrative
- `cases_train/pressure/pressure-0146.json`  queue=pressure  class=clean  tag=clean_structured
- `cases_train/pressure/pressure-0147.json`  queue=pressure  class=compound  tag=compound

### Batch 99
- `cases_train/sludge/sludge-0001.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0002.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0003.json`  queue=sludge  class=clean  tag=clean_structured

### Batch 100
- `cases_train/sludge/sludge-0004.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0005.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0006.json`  queue=sludge  class=controlled  tag=ambiguous_unit

### Batch 101
- `cases_train/sludge/sludge-0007.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0008.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0009.json`  queue=sludge  class=real_fault  tag=conflicting_sources

### Batch 102
- `cases_train/sludge/sludge-0010.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0011.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0012.json`  queue=sludge  class=real_fault  tag=superseded_revision

### Batch 103
- `cases_train/sludge/sludge-0013.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0014.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0015.json`  queue=sludge  class=clean  tag=clean_narrative

### Batch 104
- `cases_train/sludge/sludge-0016.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0017.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0018.json`  queue=sludge  class=controlled  tag=adjacent_digit

### Batch 105
- `cases_train/sludge/sludge-0019.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0020.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0021.json`  queue=sludge  class=controlled  tag=lookalike_part

### Batch 106
- `cases_train/sludge/sludge-0022.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0023.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0024.json`  queue=sludge  class=real_fault  tag=missing_page

### Batch 107
- `cases_train/sludge/sludge-0025.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0026.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0027.json`  queue=sludge  class=clean  tag=clean_multipage

### Batch 108
- `cases_train/sludge/sludge-0028.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0029.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0030.json`  queue=sludge  class=compound  tag=compound

### Batch 109
- `cases_train/sludge/sludge-0031.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0032.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0033.json`  queue=sludge  class=controlled  tag=illegible_stamp

### Batch 110
- `cases_train/sludge/sludge-0034.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0035.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0036.json`  queue=sludge  class=real_fault  tag=duplicate_copy

### Batch 111
- `cases_train/sludge/sludge-0037.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0038.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0039.json`  queue=sludge  class=real_fault  tag=wrong_part_number

### Batch 112
- `cases_train/sludge/sludge-0040.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0041.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0042.json`  queue=sludge  class=clean  tag=clean_structured

### Batch 113
- `cases_train/sludge/sludge-0043.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0044.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0045.json`  queue=sludge  class=controlled  tag=ambiguous_unit

### Batch 114
- `cases_train/sludge/sludge-0046.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0047.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0048.json`  queue=sludge  class=real_fault  tag=conflicting_sources

### Batch 115
- `cases_train/sludge/sludge-0049.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0050.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0051.json`  queue=sludge  class=real_fault  tag=superseded_revision

### Batch 116
- `cases_train/sludge/sludge-0052.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0053.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0054.json`  queue=sludge  class=clean  tag=clean_narrative

### Batch 117
- `cases_train/sludge/sludge-0055.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0056.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0057.json`  queue=sludge  class=controlled  tag=adjacent_digit

### Batch 118
- `cases_train/sludge/sludge-0058.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0059.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0060.json`  queue=sludge  class=controlled  tag=lookalike_part

### Batch 119
- `cases_train/sludge/sludge-0061.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0062.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0063.json`  queue=sludge  class=real_fault  tag=missing_page

### Batch 120
- `cases_train/sludge/sludge-0064.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0065.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0066.json`  queue=sludge  class=clean  tag=clean_multipage

### Batch 121
- `cases_train/sludge/sludge-0067.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0068.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0069.json`  queue=sludge  class=compound  tag=compound

### Batch 122
- `cases_train/sludge/sludge-0070.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0071.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0072.json`  queue=sludge  class=controlled  tag=illegible_stamp

### Batch 123
- `cases_train/sludge/sludge-0073.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0074.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0075.json`  queue=sludge  class=real_fault  tag=duplicate_copy

### Batch 124
- `cases_train/sludge/sludge-0076.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0077.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0078.json`  queue=sludge  class=real_fault  tag=wrong_part_number

### Batch 125
- `cases_train/sludge/sludge-0079.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0080.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0081.json`  queue=sludge  class=clean  tag=clean_structured

### Batch 126
- `cases_train/sludge/sludge-0082.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0083.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0084.json`  queue=sludge  class=controlled  tag=ambiguous_unit

### Batch 127
- `cases_train/sludge/sludge-0085.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0086.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0087.json`  queue=sludge  class=real_fault  tag=conflicting_sources

### Batch 128
- `cases_train/sludge/sludge-0088.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0089.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0090.json`  queue=sludge  class=real_fault  tag=superseded_revision

### Batch 129
- `cases_train/sludge/sludge-0091.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0092.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0093.json`  queue=sludge  class=clean  tag=clean_narrative

### Batch 130
- `cases_train/sludge/sludge-0094.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0095.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0096.json`  queue=sludge  class=controlled  tag=adjacent_digit

### Batch 131
- `cases_train/sludge/sludge-0097.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0098.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0099.json`  queue=sludge  class=controlled  tag=lookalike_part

### Batch 132
- `cases_train/sludge/sludge-0100.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0101.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0102.json`  queue=sludge  class=real_fault  tag=missing_page

### Batch 133
- `cases_train/sludge/sludge-0103.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0104.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0105.json`  queue=sludge  class=clean  tag=clean_multipage

### Batch 134
- `cases_train/sludge/sludge-0106.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0107.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0108.json`  queue=sludge  class=compound  tag=compound

### Batch 135
- `cases_train/sludge/sludge-0109.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0110.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0111.json`  queue=sludge  class=controlled  tag=illegible_stamp

### Batch 136
- `cases_train/sludge/sludge-0112.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0113.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0114.json`  queue=sludge  class=real_fault  tag=duplicate_copy

### Batch 137
- `cases_train/sludge/sludge-0115.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0116.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0117.json`  queue=sludge  class=real_fault  tag=wrong_part_number

### Batch 138
- `cases_train/sludge/sludge-0118.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0119.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0120.json`  queue=sludge  class=clean  tag=clean_structured

### Batch 139
- `cases_train/sludge/sludge-0121.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0122.json`  queue=sludge  class=controlled  tag=adjacent_digit
- `cases_train/sludge/sludge-0123.json`  queue=sludge  class=controlled  tag=ambiguous_unit

### Batch 140
- `cases_train/sludge/sludge-0124.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0125.json`  queue=sludge  class=controlled  tag=lookalike_part
- `cases_train/sludge/sludge-0126.json`  queue=sludge  class=real_fault  tag=conflicting_sources

### Batch 141
- `cases_train/sludge/sludge-0127.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0128.json`  queue=sludge  class=real_fault  tag=missing_page
- `cases_train/sludge/sludge-0129.json`  queue=sludge  class=real_fault  tag=superseded_revision

### Batch 142
- `cases_train/sludge/sludge-0130.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0131.json`  queue=sludge  class=clean  tag=clean_multipage
- `cases_train/sludge/sludge-0132.json`  queue=sludge  class=clean  tag=clean_narrative

### Batch 143
- `cases_train/sludge/sludge-0133.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0134.json`  queue=sludge  class=compound  tag=compound
- `cases_train/sludge/sludge-0135.json`  queue=sludge  class=controlled  tag=adjacent_digit

### Batch 144
- `cases_train/sludge/sludge-0136.json`  queue=sludge  class=controlled  tag=ambiguous_unit
- `cases_train/sludge/sludge-0137.json`  queue=sludge  class=controlled  tag=illegible_stamp
- `cases_train/sludge/sludge-0138.json`  queue=sludge  class=controlled  tag=lookalike_part

### Batch 145
- `cases_train/sludge/sludge-0139.json`  queue=sludge  class=real_fault  tag=conflicting_sources
- `cases_train/sludge/sludge-0140.json`  queue=sludge  class=real_fault  tag=duplicate_copy
- `cases_train/sludge/sludge-0141.json`  queue=sludge  class=real_fault  tag=missing_page

### Batch 146
- `cases_train/sludge/sludge-0142.json`  queue=sludge  class=real_fault  tag=superseded_revision
- `cases_train/sludge/sludge-0143.json`  queue=sludge  class=real_fault  tag=wrong_part_number
- `cases_train/sludge/sludge-0144.json`  queue=sludge  class=clean  tag=clean_multipage

### Batch 147
- `cases_train/sludge/sludge-0145.json`  queue=sludge  class=clean  tag=clean_narrative
- `cases_train/sludge/sludge-0146.json`  queue=sludge  class=clean  tag=clean_structured
- `cases_train/sludge/sludge-0147.json`  queue=sludge  class=compound  tag=compound

### Batch 148
- `cases_train/sewerinspection/sewerinspection-0001.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0002.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0003.json`  queue=sewerinspection  class=clean  tag=clean_structured

### Batch 149
- `cases_train/sewerinspection/sewerinspection-0004.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0005.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0006.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit

### Batch 150
- `cases_train/sewerinspection/sewerinspection-0007.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0008.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0009.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources

### Batch 151
- `cases_train/sewerinspection/sewerinspection-0010.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0011.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0012.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision

### Batch 152
- `cases_train/sewerinspection/sewerinspection-0013.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0014.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0015.json`  queue=sewerinspection  class=clean  tag=clean_narrative

### Batch 153
- `cases_train/sewerinspection/sewerinspection-0016.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0017.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0018.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit

### Batch 154
- `cases_train/sewerinspection/sewerinspection-0019.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0020.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0021.json`  queue=sewerinspection  class=controlled  tag=lookalike_part

### Batch 155
- `cases_train/sewerinspection/sewerinspection-0022.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0023.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0024.json`  queue=sewerinspection  class=real_fault  tag=missing_page

### Batch 156
- `cases_train/sewerinspection/sewerinspection-0025.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0026.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0027.json`  queue=sewerinspection  class=clean  tag=clean_multipage

### Batch 157
- `cases_train/sewerinspection/sewerinspection-0028.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0029.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0030.json`  queue=sewerinspection  class=compound  tag=compound

### Batch 158
- `cases_train/sewerinspection/sewerinspection-0031.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0032.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0033.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp

### Batch 159
- `cases_train/sewerinspection/sewerinspection-0034.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0035.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0036.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy

### Batch 160
- `cases_train/sewerinspection/sewerinspection-0037.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0038.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0039.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number

### Batch 161
- `cases_train/sewerinspection/sewerinspection-0040.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0041.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0042.json`  queue=sewerinspection  class=clean  tag=clean_structured

### Batch 162
- `cases_train/sewerinspection/sewerinspection-0043.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0044.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0045.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit

### Batch 163
- `cases_train/sewerinspection/sewerinspection-0046.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0047.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0048.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources

### Batch 164
- `cases_train/sewerinspection/sewerinspection-0049.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0050.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0051.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision

### Batch 165
- `cases_train/sewerinspection/sewerinspection-0052.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0053.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0054.json`  queue=sewerinspection  class=clean  tag=clean_narrative

### Batch 166
- `cases_train/sewerinspection/sewerinspection-0055.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0056.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0057.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit

### Batch 167
- `cases_train/sewerinspection/sewerinspection-0058.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0059.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0060.json`  queue=sewerinspection  class=controlled  tag=lookalike_part

### Batch 168
- `cases_train/sewerinspection/sewerinspection-0061.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0062.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0063.json`  queue=sewerinspection  class=real_fault  tag=missing_page

### Batch 169
- `cases_train/sewerinspection/sewerinspection-0064.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0065.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0066.json`  queue=sewerinspection  class=clean  tag=clean_multipage

### Batch 170
- `cases_train/sewerinspection/sewerinspection-0067.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0068.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0069.json`  queue=sewerinspection  class=compound  tag=compound

### Batch 171
- `cases_train/sewerinspection/sewerinspection-0070.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0071.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0072.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp

### Batch 172
- `cases_train/sewerinspection/sewerinspection-0073.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0074.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0075.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy

### Batch 173
- `cases_train/sewerinspection/sewerinspection-0076.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0077.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0078.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number

### Batch 174
- `cases_train/sewerinspection/sewerinspection-0079.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0080.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0081.json`  queue=sewerinspection  class=clean  tag=clean_structured

### Batch 175
- `cases_train/sewerinspection/sewerinspection-0082.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0083.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0084.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit

### Batch 176
- `cases_train/sewerinspection/sewerinspection-0085.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0086.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0087.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources

### Batch 177
- `cases_train/sewerinspection/sewerinspection-0088.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0089.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0090.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision

### Batch 178
- `cases_train/sewerinspection/sewerinspection-0091.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0092.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0093.json`  queue=sewerinspection  class=clean  tag=clean_narrative

### Batch 179
- `cases_train/sewerinspection/sewerinspection-0094.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0095.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0096.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit

### Batch 180
- `cases_train/sewerinspection/sewerinspection-0097.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0098.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0099.json`  queue=sewerinspection  class=controlled  tag=lookalike_part

### Batch 181
- `cases_train/sewerinspection/sewerinspection-0100.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0101.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0102.json`  queue=sewerinspection  class=real_fault  tag=missing_page

### Batch 182
- `cases_train/sewerinspection/sewerinspection-0103.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0104.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0105.json`  queue=sewerinspection  class=clean  tag=clean_multipage

### Batch 183
- `cases_train/sewerinspection/sewerinspection-0106.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0107.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0108.json`  queue=sewerinspection  class=compound  tag=compound

### Batch 184
- `cases_train/sewerinspection/sewerinspection-0109.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0110.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0111.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp

### Batch 185
- `cases_train/sewerinspection/sewerinspection-0112.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0113.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0114.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy

### Batch 186
- `cases_train/sewerinspection/sewerinspection-0115.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0116.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0117.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number

### Batch 187
- `cases_train/sewerinspection/sewerinspection-0118.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0119.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0120.json`  queue=sewerinspection  class=clean  tag=clean_structured

### Batch 188
- `cases_train/sewerinspection/sewerinspection-0121.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0122.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit
- `cases_train/sewerinspection/sewerinspection-0123.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit

### Batch 189
- `cases_train/sewerinspection/sewerinspection-0124.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0125.json`  queue=sewerinspection  class=controlled  tag=lookalike_part
- `cases_train/sewerinspection/sewerinspection-0126.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources

### Batch 190
- `cases_train/sewerinspection/sewerinspection-0127.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0128.json`  queue=sewerinspection  class=real_fault  tag=missing_page
- `cases_train/sewerinspection/sewerinspection-0129.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision

### Batch 191
- `cases_train/sewerinspection/sewerinspection-0130.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0131.json`  queue=sewerinspection  class=clean  tag=clean_multipage
- `cases_train/sewerinspection/sewerinspection-0132.json`  queue=sewerinspection  class=clean  tag=clean_narrative

### Batch 192
- `cases_train/sewerinspection/sewerinspection-0133.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0134.json`  queue=sewerinspection  class=compound  tag=compound
- `cases_train/sewerinspection/sewerinspection-0135.json`  queue=sewerinspection  class=controlled  tag=adjacent_digit

### Batch 193
- `cases_train/sewerinspection/sewerinspection-0136.json`  queue=sewerinspection  class=controlled  tag=ambiguous_unit
- `cases_train/sewerinspection/sewerinspection-0137.json`  queue=sewerinspection  class=controlled  tag=illegible_stamp
- `cases_train/sewerinspection/sewerinspection-0138.json`  queue=sewerinspection  class=controlled  tag=lookalike_part

### Batch 194
- `cases_train/sewerinspection/sewerinspection-0139.json`  queue=sewerinspection  class=real_fault  tag=conflicting_sources
- `cases_train/sewerinspection/sewerinspection-0140.json`  queue=sewerinspection  class=real_fault  tag=duplicate_copy
- `cases_train/sewerinspection/sewerinspection-0141.json`  queue=sewerinspection  class=real_fault  tag=missing_page

### Batch 195
- `cases_train/sewerinspection/sewerinspection-0142.json`  queue=sewerinspection  class=real_fault  tag=superseded_revision
- `cases_train/sewerinspection/sewerinspection-0143.json`  queue=sewerinspection  class=real_fault  tag=wrong_part_number
- `cases_train/sewerinspection/sewerinspection-0144.json`  queue=sewerinspection  class=clean  tag=clean_multipage

### Batch 196
- `cases_train/sewerinspection/sewerinspection-0145.json`  queue=sewerinspection  class=clean  tag=clean_narrative
- `cases_train/sewerinspection/sewerinspection-0146.json`  queue=sewerinspection  class=clean  tag=clean_structured
- `cases_train/sewerinspection/sewerinspection-0147.json`  queue=sewerinspection  class=compound  tag=compound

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
- `cases_train/calibration/calibration-0001.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0002.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0003.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 2
- `cases_train/calibration/calibration-0004.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0005.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0006.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 3
- `cases_train/calibration/calibration-0007.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0008.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0009.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 4
- `cases_train/calibration/calibration-0010.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0011.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0012.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 5
- `cases_train/calibration/calibration-0013.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0014.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0015.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 6
- `cases_train/calibration/calibration-0016.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0017.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0018.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 7
- `cases_train/calibration/calibration-0019.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0020.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0021.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 8
- `cases_train/calibration/calibration-0022.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0023.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0024.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 9
- `cases_train/calibration/calibration-0025.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0026.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0027.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 10
- `cases_train/calibration/calibration-0028.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0029.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0030.json`  queue=calibration  class=compound  tag=compound

### Batch 11
- `cases_train/calibration/calibration-0031.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0032.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0033.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 12
- `cases_train/calibration/calibration-0034.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0035.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0036.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 13
- `cases_train/calibration/calibration-0037.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0038.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0039.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 14
- `cases_train/calibration/calibration-0040.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0041.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0042.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 15
- `cases_train/calibration/calibration-0043.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0044.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0045.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 16
- `cases_train/calibration/calibration-0046.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0047.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0048.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 17
- `cases_train/calibration/calibration-0049.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0050.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0051.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 18
- `cases_train/calibration/calibration-0052.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0053.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0054.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 19
- `cases_train/calibration/calibration-0055.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0056.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0057.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 20
- `cases_train/calibration/calibration-0058.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0059.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0060.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 21
- `cases_train/calibration/calibration-0061.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0062.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0063.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 22
- `cases_train/calibration/calibration-0064.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0065.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0066.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 23
- `cases_train/calibration/calibration-0067.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0068.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0069.json`  queue=calibration  class=compound  tag=compound

### Batch 24
- `cases_train/calibration/calibration-0070.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0071.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0072.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 25
- `cases_train/calibration/calibration-0073.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0074.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0075.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases_train/calibration/calibration-0076.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0077.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0078.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases_train/calibration/calibration-0079.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0080.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0081.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 28
- `cases_train/calibration/calibration-0082.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0083.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0084.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases_train/calibration/calibration-0085.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0086.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0087.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 30
- `cases_train/calibration/calibration-0088.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0089.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0090.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 31
- `cases_train/calibration/calibration-0091.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0092.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0093.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 32
- `cases_train/calibration/calibration-0094.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0095.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0096.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 33
- `cases_train/calibration/calibration-0097.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0098.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0099.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 34
- `cases_train/calibration/calibration-0100.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0101.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0102.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 35
- `cases_train/calibration/calibration-0103.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0104.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0105.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 36
- `cases_train/calibration/calibration-0106.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0107.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0108.json`  queue=calibration  class=compound  tag=compound

### Batch 37
- `cases_train/calibration/calibration-0109.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0110.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0111.json`  queue=calibration  class=controlled  tag=illegible_stamp

### Batch 38
- `cases_train/calibration/calibration-0112.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0113.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0114.json`  queue=calibration  class=real_fault  tag=duplicate_copy

### Batch 39
- `cases_train/calibration/calibration-0115.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0116.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0117.json`  queue=calibration  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases_train/calibration/calibration-0118.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0119.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0120.json`  queue=calibration  class=clean  tag=clean_structured

### Batch 41
- `cases_train/calibration/calibration-0121.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0122.json`  queue=calibration  class=controlled  tag=adjacent_digit
- `cases_train/calibration/calibration-0123.json`  queue=calibration  class=controlled  tag=ambiguous_unit

### Batch 42
- `cases_train/calibration/calibration-0124.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0125.json`  queue=calibration  class=controlled  tag=lookalike_part
- `cases_train/calibration/calibration-0126.json`  queue=calibration  class=real_fault  tag=conflicting_sources

### Batch 43
- `cases_train/calibration/calibration-0127.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0128.json`  queue=calibration  class=real_fault  tag=missing_page
- `cases_train/calibration/calibration-0129.json`  queue=calibration  class=real_fault  tag=superseded_revision

### Batch 44
- `cases_train/calibration/calibration-0130.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0131.json`  queue=calibration  class=clean  tag=clean_multipage
- `cases_train/calibration/calibration-0132.json`  queue=calibration  class=clean  tag=clean_narrative

### Batch 45
- `cases_train/calibration/calibration-0133.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0134.json`  queue=calibration  class=compound  tag=compound
- `cases_train/calibration/calibration-0135.json`  queue=calibration  class=controlled  tag=adjacent_digit

### Batch 46
- `cases_train/calibration/calibration-0136.json`  queue=calibration  class=controlled  tag=ambiguous_unit
- `cases_train/calibration/calibration-0137.json`  queue=calibration  class=controlled  tag=illegible_stamp
- `cases_train/calibration/calibration-0138.json`  queue=calibration  class=controlled  tag=lookalike_part

### Batch 47
- `cases_train/calibration/calibration-0139.json`  queue=calibration  class=real_fault  tag=conflicting_sources
- `cases_train/calibration/calibration-0140.json`  queue=calibration  class=real_fault  tag=duplicate_copy
- `cases_train/calibration/calibration-0141.json`  queue=calibration  class=real_fault  tag=missing_page

### Batch 48
- `cases_train/calibration/calibration-0142.json`  queue=calibration  class=real_fault  tag=superseded_revision
- `cases_train/calibration/calibration-0143.json`  queue=calibration  class=real_fault  tag=wrong_part_number
- `cases_train/calibration/calibration-0144.json`  queue=calibration  class=clean  tag=clean_multipage

### Batch 49
- `cases_train/calibration/calibration-0145.json`  queue=calibration  class=clean  tag=clean_narrative
- `cases_train/calibration/calibration-0146.json`  queue=calibration  class=clean  tag=clean_structured
- `cases_train/calibration/calibration-0147.json`  queue=calibration  class=compound  tag=compound

### Batch 50
- `cases_train/envmonitoring/envmonitoring-0001.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0002.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0003.json`  queue=envmonitoring  class=clean  tag=clean_structured

### Batch 51
- `cases_train/envmonitoring/envmonitoring-0004.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0005.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0006.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit

### Batch 52
- `cases_train/envmonitoring/envmonitoring-0007.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0008.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0009.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources

### Batch 53
- `cases_train/envmonitoring/envmonitoring-0010.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0011.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0012.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision

### Batch 54
- `cases_train/envmonitoring/envmonitoring-0013.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0014.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0015.json`  queue=envmonitoring  class=clean  tag=clean_narrative

### Batch 55
- `cases_train/envmonitoring/envmonitoring-0016.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0017.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0018.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit

### Batch 56
- `cases_train/envmonitoring/envmonitoring-0019.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0020.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0021.json`  queue=envmonitoring  class=controlled  tag=lookalike_part

### Batch 57
- `cases_train/envmonitoring/envmonitoring-0022.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0023.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0024.json`  queue=envmonitoring  class=real_fault  tag=missing_page

### Batch 58
- `cases_train/envmonitoring/envmonitoring-0025.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0026.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0027.json`  queue=envmonitoring  class=clean  tag=clean_multipage

### Batch 59
- `cases_train/envmonitoring/envmonitoring-0028.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0029.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0030.json`  queue=envmonitoring  class=compound  tag=compound

### Batch 60
- `cases_train/envmonitoring/envmonitoring-0031.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0032.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0033.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp

### Batch 61
- `cases_train/envmonitoring/envmonitoring-0034.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0035.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0036.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy

### Batch 62
- `cases_train/envmonitoring/envmonitoring-0037.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0038.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0039.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number

### Batch 63
- `cases_train/envmonitoring/envmonitoring-0040.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0041.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0042.json`  queue=envmonitoring  class=clean  tag=clean_structured

### Batch 64
- `cases_train/envmonitoring/envmonitoring-0043.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0044.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0045.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit

### Batch 65
- `cases_train/envmonitoring/envmonitoring-0046.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0047.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0048.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources

### Batch 66
- `cases_train/envmonitoring/envmonitoring-0049.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0050.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0051.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision

### Batch 67
- `cases_train/envmonitoring/envmonitoring-0052.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0053.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0054.json`  queue=envmonitoring  class=clean  tag=clean_narrative

### Batch 68
- `cases_train/envmonitoring/envmonitoring-0055.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0056.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0057.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit

### Batch 69
- `cases_train/envmonitoring/envmonitoring-0058.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0059.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0060.json`  queue=envmonitoring  class=controlled  tag=lookalike_part

### Batch 70
- `cases_train/envmonitoring/envmonitoring-0061.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0062.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0063.json`  queue=envmonitoring  class=real_fault  tag=missing_page

### Batch 71
- `cases_train/envmonitoring/envmonitoring-0064.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0065.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0066.json`  queue=envmonitoring  class=clean  tag=clean_multipage

### Batch 72
- `cases_train/envmonitoring/envmonitoring-0067.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0068.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0069.json`  queue=envmonitoring  class=compound  tag=compound

### Batch 73
- `cases_train/envmonitoring/envmonitoring-0070.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0071.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0072.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp

### Batch 74
- `cases_train/envmonitoring/envmonitoring-0073.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0074.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0075.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy

### Batch 75
- `cases_train/envmonitoring/envmonitoring-0076.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0077.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0078.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number

### Batch 76
- `cases_train/envmonitoring/envmonitoring-0079.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0080.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0081.json`  queue=envmonitoring  class=clean  tag=clean_structured

### Batch 77
- `cases_train/envmonitoring/envmonitoring-0082.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0083.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0084.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit

### Batch 78
- `cases_train/envmonitoring/envmonitoring-0085.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0086.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0087.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources

### Batch 79
- `cases_train/envmonitoring/envmonitoring-0088.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0089.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0090.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision

### Batch 80
- `cases_train/envmonitoring/envmonitoring-0091.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0092.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0093.json`  queue=envmonitoring  class=clean  tag=clean_narrative

### Batch 81
- `cases_train/envmonitoring/envmonitoring-0094.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0095.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0096.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit

### Batch 82
- `cases_train/envmonitoring/envmonitoring-0097.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0098.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0099.json`  queue=envmonitoring  class=controlled  tag=lookalike_part

### Batch 83
- `cases_train/envmonitoring/envmonitoring-0100.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0101.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0102.json`  queue=envmonitoring  class=real_fault  tag=missing_page

### Batch 84
- `cases_train/envmonitoring/envmonitoring-0103.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0104.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0105.json`  queue=envmonitoring  class=clean  tag=clean_multipage

### Batch 85
- `cases_train/envmonitoring/envmonitoring-0106.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0107.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0108.json`  queue=envmonitoring  class=compound  tag=compound

### Batch 86
- `cases_train/envmonitoring/envmonitoring-0109.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0110.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0111.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp

### Batch 87
- `cases_train/envmonitoring/envmonitoring-0112.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0113.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0114.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy

### Batch 88
- `cases_train/envmonitoring/envmonitoring-0115.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0116.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0117.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number

### Batch 89
- `cases_train/envmonitoring/envmonitoring-0118.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0119.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0120.json`  queue=envmonitoring  class=clean  tag=clean_structured

### Batch 90
- `cases_train/envmonitoring/envmonitoring-0121.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0122.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit
- `cases_train/envmonitoring/envmonitoring-0123.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit

### Batch 91
- `cases_train/envmonitoring/envmonitoring-0124.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0125.json`  queue=envmonitoring  class=controlled  tag=lookalike_part
- `cases_train/envmonitoring/envmonitoring-0126.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources

### Batch 92
- `cases_train/envmonitoring/envmonitoring-0127.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0128.json`  queue=envmonitoring  class=real_fault  tag=missing_page
- `cases_train/envmonitoring/envmonitoring-0129.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision

### Batch 93
- `cases_train/envmonitoring/envmonitoring-0130.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0131.json`  queue=envmonitoring  class=clean  tag=clean_multipage
- `cases_train/envmonitoring/envmonitoring-0132.json`  queue=envmonitoring  class=clean  tag=clean_narrative

### Batch 94
- `cases_train/envmonitoring/envmonitoring-0133.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0134.json`  queue=envmonitoring  class=compound  tag=compound
- `cases_train/envmonitoring/envmonitoring-0135.json`  queue=envmonitoring  class=controlled  tag=adjacent_digit

### Batch 95
- `cases_train/envmonitoring/envmonitoring-0136.json`  queue=envmonitoring  class=controlled  tag=ambiguous_unit
- `cases_train/envmonitoring/envmonitoring-0137.json`  queue=envmonitoring  class=controlled  tag=illegible_stamp
- `cases_train/envmonitoring/envmonitoring-0138.json`  queue=envmonitoring  class=controlled  tag=lookalike_part

### Batch 96
- `cases_train/envmonitoring/envmonitoring-0139.json`  queue=envmonitoring  class=real_fault  tag=conflicting_sources
- `cases_train/envmonitoring/envmonitoring-0140.json`  queue=envmonitoring  class=real_fault  tag=duplicate_copy
- `cases_train/envmonitoring/envmonitoring-0141.json`  queue=envmonitoring  class=real_fault  tag=missing_page

### Batch 97
- `cases_train/envmonitoring/envmonitoring-0142.json`  queue=envmonitoring  class=real_fault  tag=superseded_revision
- `cases_train/envmonitoring/envmonitoring-0143.json`  queue=envmonitoring  class=real_fault  tag=wrong_part_number
- `cases_train/envmonitoring/envmonitoring-0144.json`  queue=envmonitoring  class=clean  tag=clean_multipage

### Batch 98
- `cases_train/envmonitoring/envmonitoring-0145.json`  queue=envmonitoring  class=clean  tag=clean_narrative
- `cases_train/envmonitoring/envmonitoring-0146.json`  queue=envmonitoring  class=clean  tag=clean_structured
- `cases_train/envmonitoring/envmonitoring-0147.json`  queue=envmonitoring  class=compound  tag=compound

### Batch 99
- `cases_train/complaint/complaint-0001.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0002.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0003.json`  queue=complaint  class=clean  tag=clean_structured

### Batch 100
- `cases_train/complaint/complaint-0004.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0005.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0006.json`  queue=complaint  class=controlled  tag=ambiguous_unit

### Batch 101
- `cases_train/complaint/complaint-0007.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0008.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0009.json`  queue=complaint  class=real_fault  tag=conflicting_sources

### Batch 102
- `cases_train/complaint/complaint-0010.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0011.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0012.json`  queue=complaint  class=real_fault  tag=superseded_revision

### Batch 103
- `cases_train/complaint/complaint-0013.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0014.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0015.json`  queue=complaint  class=clean  tag=clean_narrative

### Batch 104
- `cases_train/complaint/complaint-0016.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0017.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0018.json`  queue=complaint  class=controlled  tag=adjacent_digit

### Batch 105
- `cases_train/complaint/complaint-0019.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0020.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0021.json`  queue=complaint  class=controlled  tag=lookalike_part

### Batch 106
- `cases_train/complaint/complaint-0022.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0023.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0024.json`  queue=complaint  class=real_fault  tag=missing_page

### Batch 107
- `cases_train/complaint/complaint-0025.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0026.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0027.json`  queue=complaint  class=clean  tag=clean_multipage

### Batch 108
- `cases_train/complaint/complaint-0028.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0029.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0030.json`  queue=complaint  class=compound  tag=compound

### Batch 109
- `cases_train/complaint/complaint-0031.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0032.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0033.json`  queue=complaint  class=controlled  tag=illegible_stamp

### Batch 110
- `cases_train/complaint/complaint-0034.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0035.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0036.json`  queue=complaint  class=real_fault  tag=duplicate_copy

### Batch 111
- `cases_train/complaint/complaint-0037.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0038.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0039.json`  queue=complaint  class=real_fault  tag=wrong_part_number

### Batch 112
- `cases_train/complaint/complaint-0040.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0041.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0042.json`  queue=complaint  class=clean  tag=clean_structured

### Batch 113
- `cases_train/complaint/complaint-0043.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0044.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0045.json`  queue=complaint  class=controlled  tag=ambiguous_unit

### Batch 114
- `cases_train/complaint/complaint-0046.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0047.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0048.json`  queue=complaint  class=real_fault  tag=conflicting_sources

### Batch 115
- `cases_train/complaint/complaint-0049.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0050.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0051.json`  queue=complaint  class=real_fault  tag=superseded_revision

### Batch 116
- `cases_train/complaint/complaint-0052.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0053.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0054.json`  queue=complaint  class=clean  tag=clean_narrative

### Batch 117
- `cases_train/complaint/complaint-0055.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0056.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0057.json`  queue=complaint  class=controlled  tag=adjacent_digit

### Batch 118
- `cases_train/complaint/complaint-0058.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0059.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0060.json`  queue=complaint  class=controlled  tag=lookalike_part

### Batch 119
- `cases_train/complaint/complaint-0061.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0062.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0063.json`  queue=complaint  class=real_fault  tag=missing_page

### Batch 120
- `cases_train/complaint/complaint-0064.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0065.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0066.json`  queue=complaint  class=clean  tag=clean_multipage

### Batch 121
- `cases_train/complaint/complaint-0067.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0068.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0069.json`  queue=complaint  class=compound  tag=compound

### Batch 122
- `cases_train/complaint/complaint-0070.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0071.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0072.json`  queue=complaint  class=controlled  tag=illegible_stamp

### Batch 123
- `cases_train/complaint/complaint-0073.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0074.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0075.json`  queue=complaint  class=real_fault  tag=duplicate_copy

### Batch 124
- `cases_train/complaint/complaint-0076.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0077.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0078.json`  queue=complaint  class=real_fault  tag=wrong_part_number

### Batch 125
- `cases_train/complaint/complaint-0079.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0080.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0081.json`  queue=complaint  class=clean  tag=clean_structured

### Batch 126
- `cases_train/complaint/complaint-0082.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0083.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0084.json`  queue=complaint  class=controlled  tag=ambiguous_unit

### Batch 127
- `cases_train/complaint/complaint-0085.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0086.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0087.json`  queue=complaint  class=real_fault  tag=conflicting_sources

### Batch 128
- `cases_train/complaint/complaint-0088.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0089.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0090.json`  queue=complaint  class=real_fault  tag=superseded_revision

### Batch 129
- `cases_train/complaint/complaint-0091.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0092.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0093.json`  queue=complaint  class=clean  tag=clean_narrative

### Batch 130
- `cases_train/complaint/complaint-0094.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0095.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0096.json`  queue=complaint  class=controlled  tag=adjacent_digit

### Batch 131
- `cases_train/complaint/complaint-0097.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0098.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0099.json`  queue=complaint  class=controlled  tag=lookalike_part

### Batch 132
- `cases_train/complaint/complaint-0100.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0101.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0102.json`  queue=complaint  class=real_fault  tag=missing_page

### Batch 133
- `cases_train/complaint/complaint-0103.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0104.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0105.json`  queue=complaint  class=clean  tag=clean_multipage

### Batch 134
- `cases_train/complaint/complaint-0106.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0107.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0108.json`  queue=complaint  class=compound  tag=compound

### Batch 135
- `cases_train/complaint/complaint-0109.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0110.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0111.json`  queue=complaint  class=controlled  tag=illegible_stamp

### Batch 136
- `cases_train/complaint/complaint-0112.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0113.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0114.json`  queue=complaint  class=real_fault  tag=duplicate_copy

### Batch 137
- `cases_train/complaint/complaint-0115.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0116.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0117.json`  queue=complaint  class=real_fault  tag=wrong_part_number

### Batch 138
- `cases_train/complaint/complaint-0118.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0119.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0120.json`  queue=complaint  class=clean  tag=clean_structured

### Batch 139
- `cases_train/complaint/complaint-0121.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0122.json`  queue=complaint  class=controlled  tag=adjacent_digit
- `cases_train/complaint/complaint-0123.json`  queue=complaint  class=controlled  tag=ambiguous_unit

### Batch 140
- `cases_train/complaint/complaint-0124.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0125.json`  queue=complaint  class=controlled  tag=lookalike_part
- `cases_train/complaint/complaint-0126.json`  queue=complaint  class=real_fault  tag=conflicting_sources

### Batch 141
- `cases_train/complaint/complaint-0127.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0128.json`  queue=complaint  class=real_fault  tag=missing_page
- `cases_train/complaint/complaint-0129.json`  queue=complaint  class=real_fault  tag=superseded_revision

### Batch 142
- `cases_train/complaint/complaint-0130.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0131.json`  queue=complaint  class=clean  tag=clean_multipage
- `cases_train/complaint/complaint-0132.json`  queue=complaint  class=clean  tag=clean_narrative

### Batch 143
- `cases_train/complaint/complaint-0133.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0134.json`  queue=complaint  class=compound  tag=compound
- `cases_train/complaint/complaint-0135.json`  queue=complaint  class=controlled  tag=adjacent_digit

### Batch 144
- `cases_train/complaint/complaint-0136.json`  queue=complaint  class=controlled  tag=ambiguous_unit
- `cases_train/complaint/complaint-0137.json`  queue=complaint  class=controlled  tag=illegible_stamp
- `cases_train/complaint/complaint-0138.json`  queue=complaint  class=controlled  tag=lookalike_part

### Batch 145
- `cases_train/complaint/complaint-0139.json`  queue=complaint  class=real_fault  tag=conflicting_sources
- `cases_train/complaint/complaint-0140.json`  queue=complaint  class=real_fault  tag=duplicate_copy
- `cases_train/complaint/complaint-0141.json`  queue=complaint  class=real_fault  tag=missing_page

### Batch 146
- `cases_train/complaint/complaint-0142.json`  queue=complaint  class=real_fault  tag=superseded_revision
- `cases_train/complaint/complaint-0143.json`  queue=complaint  class=real_fault  tag=wrong_part_number
- `cases_train/complaint/complaint-0144.json`  queue=complaint  class=clean  tag=clean_multipage

### Batch 147
- `cases_train/complaint/complaint-0145.json`  queue=complaint  class=clean  tag=clean_narrative
- `cases_train/complaint/complaint-0146.json`  queue=complaint  class=clean  tag=clean_structured
- `cases_train/complaint/complaint-0147.json`  queue=complaint  class=compound  tag=compound

### Batch 148
- `cases_train/supplieraudit/supplieraudit-0001.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0002.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0003.json`  queue=supplieraudit  class=clean  tag=clean_structured

### Batch 149
- `cases_train/supplieraudit/supplieraudit-0004.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0005.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0006.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit

### Batch 150
- `cases_train/supplieraudit/supplieraudit-0007.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0008.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0009.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources

### Batch 151
- `cases_train/supplieraudit/supplieraudit-0010.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0011.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0012.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision

### Batch 152
- `cases_train/supplieraudit/supplieraudit-0013.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0014.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0015.json`  queue=supplieraudit  class=clean  tag=clean_narrative

### Batch 153
- `cases_train/supplieraudit/supplieraudit-0016.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0017.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0018.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit

### Batch 154
- `cases_train/supplieraudit/supplieraudit-0019.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0020.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0021.json`  queue=supplieraudit  class=controlled  tag=lookalike_part

### Batch 155
- `cases_train/supplieraudit/supplieraudit-0022.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0023.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0024.json`  queue=supplieraudit  class=real_fault  tag=missing_page

### Batch 156
- `cases_train/supplieraudit/supplieraudit-0025.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0026.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0027.json`  queue=supplieraudit  class=clean  tag=clean_multipage

### Batch 157
- `cases_train/supplieraudit/supplieraudit-0028.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0029.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0030.json`  queue=supplieraudit  class=compound  tag=compound

### Batch 158
- `cases_train/supplieraudit/supplieraudit-0031.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0032.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0033.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp

### Batch 159
- `cases_train/supplieraudit/supplieraudit-0034.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0035.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0036.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy

### Batch 160
- `cases_train/supplieraudit/supplieraudit-0037.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0038.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0039.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number

### Batch 161
- `cases_train/supplieraudit/supplieraudit-0040.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0041.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0042.json`  queue=supplieraudit  class=clean  tag=clean_structured

### Batch 162
- `cases_train/supplieraudit/supplieraudit-0043.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0044.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0045.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit

### Batch 163
- `cases_train/supplieraudit/supplieraudit-0046.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0047.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0048.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources

### Batch 164
- `cases_train/supplieraudit/supplieraudit-0049.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0050.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0051.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision

### Batch 165
- `cases_train/supplieraudit/supplieraudit-0052.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0053.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0054.json`  queue=supplieraudit  class=clean  tag=clean_narrative

### Batch 166
- `cases_train/supplieraudit/supplieraudit-0055.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0056.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0057.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit

### Batch 167
- `cases_train/supplieraudit/supplieraudit-0058.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0059.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0060.json`  queue=supplieraudit  class=controlled  tag=lookalike_part

### Batch 168
- `cases_train/supplieraudit/supplieraudit-0061.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0062.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0063.json`  queue=supplieraudit  class=real_fault  tag=missing_page

### Batch 169
- `cases_train/supplieraudit/supplieraudit-0064.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0065.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0066.json`  queue=supplieraudit  class=clean  tag=clean_multipage

### Batch 170
- `cases_train/supplieraudit/supplieraudit-0067.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0068.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0069.json`  queue=supplieraudit  class=compound  tag=compound

### Batch 171
- `cases_train/supplieraudit/supplieraudit-0070.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0071.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0072.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp

### Batch 172
- `cases_train/supplieraudit/supplieraudit-0073.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0074.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0075.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy

### Batch 173
- `cases_train/supplieraudit/supplieraudit-0076.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0077.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0078.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number

### Batch 174
- `cases_train/supplieraudit/supplieraudit-0079.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0080.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0081.json`  queue=supplieraudit  class=clean  tag=clean_structured

### Batch 175
- `cases_train/supplieraudit/supplieraudit-0082.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0083.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0084.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit

### Batch 176
- `cases_train/supplieraudit/supplieraudit-0085.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0086.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0087.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources

### Batch 177
- `cases_train/supplieraudit/supplieraudit-0088.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0089.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0090.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision

### Batch 178
- `cases_train/supplieraudit/supplieraudit-0091.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0092.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0093.json`  queue=supplieraudit  class=clean  tag=clean_narrative

### Batch 179
- `cases_train/supplieraudit/supplieraudit-0094.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0095.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0096.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit

### Batch 180
- `cases_train/supplieraudit/supplieraudit-0097.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0098.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0099.json`  queue=supplieraudit  class=controlled  tag=lookalike_part

### Batch 181
- `cases_train/supplieraudit/supplieraudit-0100.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0101.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0102.json`  queue=supplieraudit  class=real_fault  tag=missing_page

### Batch 182
- `cases_train/supplieraudit/supplieraudit-0103.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0104.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0105.json`  queue=supplieraudit  class=clean  tag=clean_multipage

### Batch 183
- `cases_train/supplieraudit/supplieraudit-0106.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0107.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0108.json`  queue=supplieraudit  class=compound  tag=compound

### Batch 184
- `cases_train/supplieraudit/supplieraudit-0109.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0110.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0111.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp

### Batch 185
- `cases_train/supplieraudit/supplieraudit-0112.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0113.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0114.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy

### Batch 186
- `cases_train/supplieraudit/supplieraudit-0115.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0116.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0117.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number

### Batch 187
- `cases_train/supplieraudit/supplieraudit-0118.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0119.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0120.json`  queue=supplieraudit  class=clean  tag=clean_structured

### Batch 188
- `cases_train/supplieraudit/supplieraudit-0121.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0122.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit
- `cases_train/supplieraudit/supplieraudit-0123.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit

### Batch 189
- `cases_train/supplieraudit/supplieraudit-0124.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0125.json`  queue=supplieraudit  class=controlled  tag=lookalike_part
- `cases_train/supplieraudit/supplieraudit-0126.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources

### Batch 190
- `cases_train/supplieraudit/supplieraudit-0127.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0128.json`  queue=supplieraudit  class=real_fault  tag=missing_page
- `cases_train/supplieraudit/supplieraudit-0129.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision

### Batch 191
- `cases_train/supplieraudit/supplieraudit-0130.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0131.json`  queue=supplieraudit  class=clean  tag=clean_multipage
- `cases_train/supplieraudit/supplieraudit-0132.json`  queue=supplieraudit  class=clean  tag=clean_narrative

### Batch 192
- `cases_train/supplieraudit/supplieraudit-0133.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0134.json`  queue=supplieraudit  class=compound  tag=compound
- `cases_train/supplieraudit/supplieraudit-0135.json`  queue=supplieraudit  class=controlled  tag=adjacent_digit

### Batch 193
- `cases_train/supplieraudit/supplieraudit-0136.json`  queue=supplieraudit  class=controlled  tag=ambiguous_unit
- `cases_train/supplieraudit/supplieraudit-0137.json`  queue=supplieraudit  class=controlled  tag=illegible_stamp
- `cases_train/supplieraudit/supplieraudit-0138.json`  queue=supplieraudit  class=controlled  tag=lookalike_part

### Batch 194
- `cases_train/supplieraudit/supplieraudit-0139.json`  queue=supplieraudit  class=real_fault  tag=conflicting_sources
- `cases_train/supplieraudit/supplieraudit-0140.json`  queue=supplieraudit  class=real_fault  tag=duplicate_copy
- `cases_train/supplieraudit/supplieraudit-0141.json`  queue=supplieraudit  class=real_fault  tag=missing_page

### Batch 195
- `cases_train/supplieraudit/supplieraudit-0142.json`  queue=supplieraudit  class=real_fault  tag=superseded_revision
- `cases_train/supplieraudit/supplieraudit-0143.json`  queue=supplieraudit  class=real_fault  tag=wrong_part_number
- `cases_train/supplieraudit/supplieraudit-0144.json`  queue=supplieraudit  class=clean  tag=clean_multipage

### Batch 196
- `cases_train/supplieraudit/supplieraudit-0145.json`  queue=supplieraudit  class=clean  tag=clean_narrative
- `cases_train/supplieraudit/supplieraudit-0146.json`  queue=supplieraudit  class=clean  tag=clean_structured
- `cases_train/supplieraudit/supplieraudit-0147.json`  queue=supplieraudit  class=compound  tag=compound

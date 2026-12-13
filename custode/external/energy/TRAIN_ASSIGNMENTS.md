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
- `cases_train/invoiceaudit/invoiceaudit-0001.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0002.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0003.json`  queue=invoiceaudit  class=clean  tag=clean_structured

### Batch 2
- `cases_train/invoiceaudit/invoiceaudit-0004.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0005.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0006.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit

### Batch 3
- `cases_train/invoiceaudit/invoiceaudit-0007.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0008.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0009.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources

### Batch 4
- `cases_train/invoiceaudit/invoiceaudit-0010.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0011.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0012.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision

### Batch 5
- `cases_train/invoiceaudit/invoiceaudit-0013.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0014.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0015.json`  queue=invoiceaudit  class=clean  tag=clean_narrative

### Batch 6
- `cases_train/invoiceaudit/invoiceaudit-0016.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0017.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0018.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit

### Batch 7
- `cases_train/invoiceaudit/invoiceaudit-0019.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0020.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0021.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part

### Batch 8
- `cases_train/invoiceaudit/invoiceaudit-0022.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0023.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0024.json`  queue=invoiceaudit  class=real_fault  tag=missing_page

### Batch 9
- `cases_train/invoiceaudit/invoiceaudit-0025.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0026.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0027.json`  queue=invoiceaudit  class=clean  tag=clean_multipage

### Batch 10
- `cases_train/invoiceaudit/invoiceaudit-0028.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0029.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0030.json`  queue=invoiceaudit  class=compound  tag=compound

### Batch 11
- `cases_train/invoiceaudit/invoiceaudit-0031.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0032.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0033.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp

### Batch 12
- `cases_train/invoiceaudit/invoiceaudit-0034.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0035.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0036.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy

### Batch 13
- `cases_train/invoiceaudit/invoiceaudit-0037.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0038.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0039.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number

### Batch 14
- `cases_train/invoiceaudit/invoiceaudit-0040.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0041.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0042.json`  queue=invoiceaudit  class=clean  tag=clean_structured

### Batch 15
- `cases_train/invoiceaudit/invoiceaudit-0043.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0044.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0045.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit

### Batch 16
- `cases_train/invoiceaudit/invoiceaudit-0046.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0047.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0048.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources

### Batch 17
- `cases_train/invoiceaudit/invoiceaudit-0049.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0050.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0051.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision

### Batch 18
- `cases_train/invoiceaudit/invoiceaudit-0052.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0053.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0054.json`  queue=invoiceaudit  class=clean  tag=clean_narrative

### Batch 19
- `cases_train/invoiceaudit/invoiceaudit-0055.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0056.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0057.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit

### Batch 20
- `cases_train/invoiceaudit/invoiceaudit-0058.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0059.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0060.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part

### Batch 21
- `cases_train/invoiceaudit/invoiceaudit-0061.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0062.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0063.json`  queue=invoiceaudit  class=real_fault  tag=missing_page

### Batch 22
- `cases_train/invoiceaudit/invoiceaudit-0064.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0065.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0066.json`  queue=invoiceaudit  class=clean  tag=clean_multipage

### Batch 23
- `cases_train/invoiceaudit/invoiceaudit-0067.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0068.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0069.json`  queue=invoiceaudit  class=compound  tag=compound

### Batch 24
- `cases_train/invoiceaudit/invoiceaudit-0070.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0071.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0072.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp

### Batch 25
- `cases_train/invoiceaudit/invoiceaudit-0073.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0074.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0075.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases_train/invoiceaudit/invoiceaudit-0076.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0077.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0078.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number

### Batch 27
- `cases_train/invoiceaudit/invoiceaudit-0079.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0080.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0081.json`  queue=invoiceaudit  class=clean  tag=clean_structured

### Batch 28
- `cases_train/invoiceaudit/invoiceaudit-0082.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0083.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0084.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit

### Batch 29
- `cases_train/invoiceaudit/invoiceaudit-0085.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0086.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0087.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources

### Batch 30
- `cases_train/invoiceaudit/invoiceaudit-0088.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0089.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0090.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision

### Batch 31
- `cases_train/invoiceaudit/invoiceaudit-0091.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0092.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0093.json`  queue=invoiceaudit  class=clean  tag=clean_narrative

### Batch 32
- `cases_train/invoiceaudit/invoiceaudit-0094.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0095.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0096.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit

### Batch 33
- `cases_train/invoiceaudit/invoiceaudit-0097.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0098.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0099.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part

### Batch 34
- `cases_train/invoiceaudit/invoiceaudit-0100.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0101.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0102.json`  queue=invoiceaudit  class=real_fault  tag=missing_page

### Batch 35
- `cases_train/invoiceaudit/invoiceaudit-0103.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0104.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0105.json`  queue=invoiceaudit  class=clean  tag=clean_multipage

### Batch 36
- `cases_train/invoiceaudit/invoiceaudit-0106.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0107.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0108.json`  queue=invoiceaudit  class=compound  tag=compound

### Batch 37
- `cases_train/invoiceaudit/invoiceaudit-0109.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0110.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0111.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp

### Batch 38
- `cases_train/invoiceaudit/invoiceaudit-0112.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0113.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0114.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy

### Batch 39
- `cases_train/invoiceaudit/invoiceaudit-0115.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0116.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0117.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number

### Batch 40
- `cases_train/invoiceaudit/invoiceaudit-0118.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0119.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0120.json`  queue=invoiceaudit  class=clean  tag=clean_structured

### Batch 41
- `cases_train/invoiceaudit/invoiceaudit-0121.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0122.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit
- `cases_train/invoiceaudit/invoiceaudit-0123.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit

### Batch 42
- `cases_train/invoiceaudit/invoiceaudit-0124.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0125.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part
- `cases_train/invoiceaudit/invoiceaudit-0126.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources

### Batch 43
- `cases_train/invoiceaudit/invoiceaudit-0127.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0128.json`  queue=invoiceaudit  class=real_fault  tag=missing_page
- `cases_train/invoiceaudit/invoiceaudit-0129.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision

### Batch 44
- `cases_train/invoiceaudit/invoiceaudit-0130.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0131.json`  queue=invoiceaudit  class=clean  tag=clean_multipage
- `cases_train/invoiceaudit/invoiceaudit-0132.json`  queue=invoiceaudit  class=clean  tag=clean_narrative

### Batch 45
- `cases_train/invoiceaudit/invoiceaudit-0133.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0134.json`  queue=invoiceaudit  class=compound  tag=compound
- `cases_train/invoiceaudit/invoiceaudit-0135.json`  queue=invoiceaudit  class=controlled  tag=adjacent_digit

### Batch 46
- `cases_train/invoiceaudit/invoiceaudit-0136.json`  queue=invoiceaudit  class=controlled  tag=ambiguous_unit
- `cases_train/invoiceaudit/invoiceaudit-0137.json`  queue=invoiceaudit  class=controlled  tag=illegible_stamp
- `cases_train/invoiceaudit/invoiceaudit-0138.json`  queue=invoiceaudit  class=controlled  tag=lookalike_part

### Batch 47
- `cases_train/invoiceaudit/invoiceaudit-0139.json`  queue=invoiceaudit  class=real_fault  tag=conflicting_sources
- `cases_train/invoiceaudit/invoiceaudit-0140.json`  queue=invoiceaudit  class=real_fault  tag=duplicate_copy
- `cases_train/invoiceaudit/invoiceaudit-0141.json`  queue=invoiceaudit  class=real_fault  tag=missing_page

### Batch 48
- `cases_train/invoiceaudit/invoiceaudit-0142.json`  queue=invoiceaudit  class=real_fault  tag=superseded_revision
- `cases_train/invoiceaudit/invoiceaudit-0143.json`  queue=invoiceaudit  class=real_fault  tag=wrong_part_number
- `cases_train/invoiceaudit/invoiceaudit-0144.json`  queue=invoiceaudit  class=clean  tag=clean_multipage

### Batch 49
- `cases_train/invoiceaudit/invoiceaudit-0145.json`  queue=invoiceaudit  class=clean  tag=clean_narrative
- `cases_train/invoiceaudit/invoiceaudit-0146.json`  queue=invoiceaudit  class=clean  tag=clean_structured
- `cases_train/invoiceaudit/invoiceaudit-0147.json`  queue=invoiceaudit  class=compound  tag=compound

### Batch 50
- `cases_train/demandresponse/demandresponse-0001.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0002.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0003.json`  queue=demandresponse  class=clean  tag=clean_structured

### Batch 51
- `cases_train/demandresponse/demandresponse-0004.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0005.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0006.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit

### Batch 52
- `cases_train/demandresponse/demandresponse-0007.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0008.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0009.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources

### Batch 53
- `cases_train/demandresponse/demandresponse-0010.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0011.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0012.json`  queue=demandresponse  class=real_fault  tag=superseded_revision

### Batch 54
- `cases_train/demandresponse/demandresponse-0013.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0014.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0015.json`  queue=demandresponse  class=clean  tag=clean_narrative

### Batch 55
- `cases_train/demandresponse/demandresponse-0016.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0017.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0018.json`  queue=demandresponse  class=controlled  tag=adjacent_digit

### Batch 56
- `cases_train/demandresponse/demandresponse-0019.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0020.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0021.json`  queue=demandresponse  class=controlled  tag=lookalike_part

### Batch 57
- `cases_train/demandresponse/demandresponse-0022.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0023.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0024.json`  queue=demandresponse  class=real_fault  tag=missing_page

### Batch 58
- `cases_train/demandresponse/demandresponse-0025.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0026.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0027.json`  queue=demandresponse  class=clean  tag=clean_multipage

### Batch 59
- `cases_train/demandresponse/demandresponse-0028.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0029.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0030.json`  queue=demandresponse  class=compound  tag=compound

### Batch 60
- `cases_train/demandresponse/demandresponse-0031.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0032.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0033.json`  queue=demandresponse  class=controlled  tag=illegible_stamp

### Batch 61
- `cases_train/demandresponse/demandresponse-0034.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0035.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0036.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy

### Batch 62
- `cases_train/demandresponse/demandresponse-0037.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0038.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0039.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number

### Batch 63
- `cases_train/demandresponse/demandresponse-0040.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0041.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0042.json`  queue=demandresponse  class=clean  tag=clean_structured

### Batch 64
- `cases_train/demandresponse/demandresponse-0043.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0044.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0045.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit

### Batch 65
- `cases_train/demandresponse/demandresponse-0046.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0047.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0048.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources

### Batch 66
- `cases_train/demandresponse/demandresponse-0049.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0050.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0051.json`  queue=demandresponse  class=real_fault  tag=superseded_revision

### Batch 67
- `cases_train/demandresponse/demandresponse-0052.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0053.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0054.json`  queue=demandresponse  class=clean  tag=clean_narrative

### Batch 68
- `cases_train/demandresponse/demandresponse-0055.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0056.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0057.json`  queue=demandresponse  class=controlled  tag=adjacent_digit

### Batch 69
- `cases_train/demandresponse/demandresponse-0058.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0059.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0060.json`  queue=demandresponse  class=controlled  tag=lookalike_part

### Batch 70
- `cases_train/demandresponse/demandresponse-0061.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0062.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0063.json`  queue=demandresponse  class=real_fault  tag=missing_page

### Batch 71
- `cases_train/demandresponse/demandresponse-0064.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0065.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0066.json`  queue=demandresponse  class=clean  tag=clean_multipage

### Batch 72
- `cases_train/demandresponse/demandresponse-0067.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0068.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0069.json`  queue=demandresponse  class=compound  tag=compound

### Batch 73
- `cases_train/demandresponse/demandresponse-0070.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0071.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0072.json`  queue=demandresponse  class=controlled  tag=illegible_stamp

### Batch 74
- `cases_train/demandresponse/demandresponse-0073.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0074.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0075.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy

### Batch 75
- `cases_train/demandresponse/demandresponse-0076.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0077.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0078.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number

### Batch 76
- `cases_train/demandresponse/demandresponse-0079.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0080.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0081.json`  queue=demandresponse  class=clean  tag=clean_structured

### Batch 77
- `cases_train/demandresponse/demandresponse-0082.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0083.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0084.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit

### Batch 78
- `cases_train/demandresponse/demandresponse-0085.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0086.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0087.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources

### Batch 79
- `cases_train/demandresponse/demandresponse-0088.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0089.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0090.json`  queue=demandresponse  class=real_fault  tag=superseded_revision

### Batch 80
- `cases_train/demandresponse/demandresponse-0091.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0092.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0093.json`  queue=demandresponse  class=clean  tag=clean_narrative

### Batch 81
- `cases_train/demandresponse/demandresponse-0094.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0095.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0096.json`  queue=demandresponse  class=controlled  tag=adjacent_digit

### Batch 82
- `cases_train/demandresponse/demandresponse-0097.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0098.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0099.json`  queue=demandresponse  class=controlled  tag=lookalike_part

### Batch 83
- `cases_train/demandresponse/demandresponse-0100.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0101.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0102.json`  queue=demandresponse  class=real_fault  tag=missing_page

### Batch 84
- `cases_train/demandresponse/demandresponse-0103.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0104.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0105.json`  queue=demandresponse  class=clean  tag=clean_multipage

### Batch 85
- `cases_train/demandresponse/demandresponse-0106.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0107.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0108.json`  queue=demandresponse  class=compound  tag=compound

### Batch 86
- `cases_train/demandresponse/demandresponse-0109.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0110.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0111.json`  queue=demandresponse  class=controlled  tag=illegible_stamp

### Batch 87
- `cases_train/demandresponse/demandresponse-0112.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0113.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0114.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy

### Batch 88
- `cases_train/demandresponse/demandresponse-0115.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0116.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0117.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number

### Batch 89
- `cases_train/demandresponse/demandresponse-0118.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0119.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0120.json`  queue=demandresponse  class=clean  tag=clean_structured

### Batch 90
- `cases_train/demandresponse/demandresponse-0121.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0122.json`  queue=demandresponse  class=controlled  tag=adjacent_digit
- `cases_train/demandresponse/demandresponse-0123.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit

### Batch 91
- `cases_train/demandresponse/demandresponse-0124.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0125.json`  queue=demandresponse  class=controlled  tag=lookalike_part
- `cases_train/demandresponse/demandresponse-0126.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources

### Batch 92
- `cases_train/demandresponse/demandresponse-0127.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0128.json`  queue=demandresponse  class=real_fault  tag=missing_page
- `cases_train/demandresponse/demandresponse-0129.json`  queue=demandresponse  class=real_fault  tag=superseded_revision

### Batch 93
- `cases_train/demandresponse/demandresponse-0130.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0131.json`  queue=demandresponse  class=clean  tag=clean_multipage
- `cases_train/demandresponse/demandresponse-0132.json`  queue=demandresponse  class=clean  tag=clean_narrative

### Batch 94
- `cases_train/demandresponse/demandresponse-0133.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0134.json`  queue=demandresponse  class=compound  tag=compound
- `cases_train/demandresponse/demandresponse-0135.json`  queue=demandresponse  class=controlled  tag=adjacent_digit

### Batch 95
- `cases_train/demandresponse/demandresponse-0136.json`  queue=demandresponse  class=controlled  tag=ambiguous_unit
- `cases_train/demandresponse/demandresponse-0137.json`  queue=demandresponse  class=controlled  tag=illegible_stamp
- `cases_train/demandresponse/demandresponse-0138.json`  queue=demandresponse  class=controlled  tag=lookalike_part

### Batch 96
- `cases_train/demandresponse/demandresponse-0139.json`  queue=demandresponse  class=real_fault  tag=conflicting_sources
- `cases_train/demandresponse/demandresponse-0140.json`  queue=demandresponse  class=real_fault  tag=duplicate_copy
- `cases_train/demandresponse/demandresponse-0141.json`  queue=demandresponse  class=real_fault  tag=missing_page

### Batch 97
- `cases_train/demandresponse/demandresponse-0142.json`  queue=demandresponse  class=real_fault  tag=superseded_revision
- `cases_train/demandresponse/demandresponse-0143.json`  queue=demandresponse  class=real_fault  tag=wrong_part_number
- `cases_train/demandresponse/demandresponse-0144.json`  queue=demandresponse  class=clean  tag=clean_multipage

### Batch 98
- `cases_train/demandresponse/demandresponse-0145.json`  queue=demandresponse  class=clean  tag=clean_narrative
- `cases_train/demandresponse/demandresponse-0146.json`  queue=demandresponse  class=clean  tag=clean_structured
- `cases_train/demandresponse/demandresponse-0147.json`  queue=demandresponse  class=compound  tag=compound

### Batch 99
- `cases_train/inspection/inspection-0001.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0002.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0003.json`  queue=inspection  class=clean  tag=clean_structured

### Batch 100
- `cases_train/inspection/inspection-0004.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0005.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0006.json`  queue=inspection  class=controlled  tag=ambiguous_unit

### Batch 101
- `cases_train/inspection/inspection-0007.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0008.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0009.json`  queue=inspection  class=real_fault  tag=conflicting_sources

### Batch 102
- `cases_train/inspection/inspection-0010.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0011.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0012.json`  queue=inspection  class=real_fault  tag=superseded_revision

### Batch 103
- `cases_train/inspection/inspection-0013.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0014.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0015.json`  queue=inspection  class=clean  tag=clean_narrative

### Batch 104
- `cases_train/inspection/inspection-0016.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0017.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0018.json`  queue=inspection  class=controlled  tag=adjacent_digit

### Batch 105
- `cases_train/inspection/inspection-0019.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0020.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0021.json`  queue=inspection  class=controlled  tag=lookalike_part

### Batch 106
- `cases_train/inspection/inspection-0022.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0023.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0024.json`  queue=inspection  class=real_fault  tag=missing_page

### Batch 107
- `cases_train/inspection/inspection-0025.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0026.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0027.json`  queue=inspection  class=clean  tag=clean_multipage

### Batch 108
- `cases_train/inspection/inspection-0028.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0029.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0030.json`  queue=inspection  class=compound  tag=compound

### Batch 109
- `cases_train/inspection/inspection-0031.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0032.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0033.json`  queue=inspection  class=controlled  tag=illegible_stamp

### Batch 110
- `cases_train/inspection/inspection-0034.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0035.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0036.json`  queue=inspection  class=real_fault  tag=duplicate_copy

### Batch 111
- `cases_train/inspection/inspection-0037.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0038.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0039.json`  queue=inspection  class=real_fault  tag=wrong_part_number

### Batch 112
- `cases_train/inspection/inspection-0040.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0041.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0042.json`  queue=inspection  class=clean  tag=clean_structured

### Batch 113
- `cases_train/inspection/inspection-0043.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0044.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0045.json`  queue=inspection  class=controlled  tag=ambiguous_unit

### Batch 114
- `cases_train/inspection/inspection-0046.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0047.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0048.json`  queue=inspection  class=real_fault  tag=conflicting_sources

### Batch 115
- `cases_train/inspection/inspection-0049.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0050.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0051.json`  queue=inspection  class=real_fault  tag=superseded_revision

### Batch 116
- `cases_train/inspection/inspection-0052.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0053.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0054.json`  queue=inspection  class=clean  tag=clean_narrative

### Batch 117
- `cases_train/inspection/inspection-0055.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0056.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0057.json`  queue=inspection  class=controlled  tag=adjacent_digit

### Batch 118
- `cases_train/inspection/inspection-0058.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0059.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0060.json`  queue=inspection  class=controlled  tag=lookalike_part

### Batch 119
- `cases_train/inspection/inspection-0061.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0062.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0063.json`  queue=inspection  class=real_fault  tag=missing_page

### Batch 120
- `cases_train/inspection/inspection-0064.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0065.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0066.json`  queue=inspection  class=clean  tag=clean_multipage

### Batch 121
- `cases_train/inspection/inspection-0067.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0068.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0069.json`  queue=inspection  class=compound  tag=compound

### Batch 122
- `cases_train/inspection/inspection-0070.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0071.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0072.json`  queue=inspection  class=controlled  tag=illegible_stamp

### Batch 123
- `cases_train/inspection/inspection-0073.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0074.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0075.json`  queue=inspection  class=real_fault  tag=duplicate_copy

### Batch 124
- `cases_train/inspection/inspection-0076.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0077.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0078.json`  queue=inspection  class=real_fault  tag=wrong_part_number

### Batch 125
- `cases_train/inspection/inspection-0079.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0080.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0081.json`  queue=inspection  class=clean  tag=clean_structured

### Batch 126
- `cases_train/inspection/inspection-0082.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0083.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0084.json`  queue=inspection  class=controlled  tag=ambiguous_unit

### Batch 127
- `cases_train/inspection/inspection-0085.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0086.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0087.json`  queue=inspection  class=real_fault  tag=conflicting_sources

### Batch 128
- `cases_train/inspection/inspection-0088.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0089.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0090.json`  queue=inspection  class=real_fault  tag=superseded_revision

### Batch 129
- `cases_train/inspection/inspection-0091.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0092.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0093.json`  queue=inspection  class=clean  tag=clean_narrative

### Batch 130
- `cases_train/inspection/inspection-0094.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0095.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0096.json`  queue=inspection  class=controlled  tag=adjacent_digit

### Batch 131
- `cases_train/inspection/inspection-0097.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0098.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0099.json`  queue=inspection  class=controlled  tag=lookalike_part

### Batch 132
- `cases_train/inspection/inspection-0100.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0101.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0102.json`  queue=inspection  class=real_fault  tag=missing_page

### Batch 133
- `cases_train/inspection/inspection-0103.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0104.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0105.json`  queue=inspection  class=clean  tag=clean_multipage

### Batch 134
- `cases_train/inspection/inspection-0106.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0107.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0108.json`  queue=inspection  class=compound  tag=compound

### Batch 135
- `cases_train/inspection/inspection-0109.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0110.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0111.json`  queue=inspection  class=controlled  tag=illegible_stamp

### Batch 136
- `cases_train/inspection/inspection-0112.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0113.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0114.json`  queue=inspection  class=real_fault  tag=duplicate_copy

### Batch 137
- `cases_train/inspection/inspection-0115.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0116.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0117.json`  queue=inspection  class=real_fault  tag=wrong_part_number

### Batch 138
- `cases_train/inspection/inspection-0118.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0119.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0120.json`  queue=inspection  class=clean  tag=clean_structured

### Batch 139
- `cases_train/inspection/inspection-0121.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0122.json`  queue=inspection  class=controlled  tag=adjacent_digit
- `cases_train/inspection/inspection-0123.json`  queue=inspection  class=controlled  tag=ambiguous_unit

### Batch 140
- `cases_train/inspection/inspection-0124.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0125.json`  queue=inspection  class=controlled  tag=lookalike_part
- `cases_train/inspection/inspection-0126.json`  queue=inspection  class=real_fault  tag=conflicting_sources

### Batch 141
- `cases_train/inspection/inspection-0127.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0128.json`  queue=inspection  class=real_fault  tag=missing_page
- `cases_train/inspection/inspection-0129.json`  queue=inspection  class=real_fault  tag=superseded_revision

### Batch 142
- `cases_train/inspection/inspection-0130.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0131.json`  queue=inspection  class=clean  tag=clean_multipage
- `cases_train/inspection/inspection-0132.json`  queue=inspection  class=clean  tag=clean_narrative

### Batch 143
- `cases_train/inspection/inspection-0133.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0134.json`  queue=inspection  class=compound  tag=compound
- `cases_train/inspection/inspection-0135.json`  queue=inspection  class=controlled  tag=adjacent_digit

### Batch 144
- `cases_train/inspection/inspection-0136.json`  queue=inspection  class=controlled  tag=ambiguous_unit
- `cases_train/inspection/inspection-0137.json`  queue=inspection  class=controlled  tag=illegible_stamp
- `cases_train/inspection/inspection-0138.json`  queue=inspection  class=controlled  tag=lookalike_part

### Batch 145
- `cases_train/inspection/inspection-0139.json`  queue=inspection  class=real_fault  tag=conflicting_sources
- `cases_train/inspection/inspection-0140.json`  queue=inspection  class=real_fault  tag=duplicate_copy
- `cases_train/inspection/inspection-0141.json`  queue=inspection  class=real_fault  tag=missing_page

### Batch 146
- `cases_train/inspection/inspection-0142.json`  queue=inspection  class=real_fault  tag=superseded_revision
- `cases_train/inspection/inspection-0143.json`  queue=inspection  class=real_fault  tag=wrong_part_number
- `cases_train/inspection/inspection-0144.json`  queue=inspection  class=clean  tag=clean_multipage

### Batch 147
- `cases_train/inspection/inspection-0145.json`  queue=inspection  class=clean  tag=clean_narrative
- `cases_train/inspection/inspection-0146.json`  queue=inspection  class=clean  tag=clean_structured
- `cases_train/inspection/inspection-0147.json`  queue=inspection  class=compound  tag=compound

### Batch 148
- `cases_train/connection/connection-0001.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0002.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0003.json`  queue=connection  class=clean  tag=clean_structured

### Batch 149
- `cases_train/connection/connection-0004.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0005.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0006.json`  queue=connection  class=controlled  tag=ambiguous_unit

### Batch 150
- `cases_train/connection/connection-0007.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0008.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0009.json`  queue=connection  class=real_fault  tag=conflicting_sources

### Batch 151
- `cases_train/connection/connection-0010.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0011.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0012.json`  queue=connection  class=real_fault  tag=superseded_revision

### Batch 152
- `cases_train/connection/connection-0013.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0014.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0015.json`  queue=connection  class=clean  tag=clean_narrative

### Batch 153
- `cases_train/connection/connection-0016.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0017.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0018.json`  queue=connection  class=controlled  tag=adjacent_digit

### Batch 154
- `cases_train/connection/connection-0019.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0020.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0021.json`  queue=connection  class=controlled  tag=lookalike_part

### Batch 155
- `cases_train/connection/connection-0022.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0023.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0024.json`  queue=connection  class=real_fault  tag=missing_page

### Batch 156
- `cases_train/connection/connection-0025.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0026.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0027.json`  queue=connection  class=clean  tag=clean_multipage

### Batch 157
- `cases_train/connection/connection-0028.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0029.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0030.json`  queue=connection  class=compound  tag=compound

### Batch 158
- `cases_train/connection/connection-0031.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0032.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0033.json`  queue=connection  class=controlled  tag=illegible_stamp

### Batch 159
- `cases_train/connection/connection-0034.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0035.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0036.json`  queue=connection  class=real_fault  tag=duplicate_copy

### Batch 160
- `cases_train/connection/connection-0037.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0038.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0039.json`  queue=connection  class=real_fault  tag=wrong_part_number

### Batch 161
- `cases_train/connection/connection-0040.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0041.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0042.json`  queue=connection  class=clean  tag=clean_structured

### Batch 162
- `cases_train/connection/connection-0043.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0044.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0045.json`  queue=connection  class=controlled  tag=ambiguous_unit

### Batch 163
- `cases_train/connection/connection-0046.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0047.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0048.json`  queue=connection  class=real_fault  tag=conflicting_sources

### Batch 164
- `cases_train/connection/connection-0049.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0050.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0051.json`  queue=connection  class=real_fault  tag=superseded_revision

### Batch 165
- `cases_train/connection/connection-0052.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0053.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0054.json`  queue=connection  class=clean  tag=clean_narrative

### Batch 166
- `cases_train/connection/connection-0055.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0056.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0057.json`  queue=connection  class=controlled  tag=adjacent_digit

### Batch 167
- `cases_train/connection/connection-0058.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0059.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0060.json`  queue=connection  class=controlled  tag=lookalike_part

### Batch 168
- `cases_train/connection/connection-0061.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0062.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0063.json`  queue=connection  class=real_fault  tag=missing_page

### Batch 169
- `cases_train/connection/connection-0064.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0065.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0066.json`  queue=connection  class=clean  tag=clean_multipage

### Batch 170
- `cases_train/connection/connection-0067.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0068.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0069.json`  queue=connection  class=compound  tag=compound

### Batch 171
- `cases_train/connection/connection-0070.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0071.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0072.json`  queue=connection  class=controlled  tag=illegible_stamp

### Batch 172
- `cases_train/connection/connection-0073.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0074.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0075.json`  queue=connection  class=real_fault  tag=duplicate_copy

### Batch 173
- `cases_train/connection/connection-0076.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0077.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0078.json`  queue=connection  class=real_fault  tag=wrong_part_number

### Batch 174
- `cases_train/connection/connection-0079.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0080.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0081.json`  queue=connection  class=clean  tag=clean_structured

### Batch 175
- `cases_train/connection/connection-0082.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0083.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0084.json`  queue=connection  class=controlled  tag=ambiguous_unit

### Batch 176
- `cases_train/connection/connection-0085.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0086.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0087.json`  queue=connection  class=real_fault  tag=conflicting_sources

### Batch 177
- `cases_train/connection/connection-0088.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0089.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0090.json`  queue=connection  class=real_fault  tag=superseded_revision

### Batch 178
- `cases_train/connection/connection-0091.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0092.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0093.json`  queue=connection  class=clean  tag=clean_narrative

### Batch 179
- `cases_train/connection/connection-0094.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0095.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0096.json`  queue=connection  class=controlled  tag=adjacent_digit

### Batch 180
- `cases_train/connection/connection-0097.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0098.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0099.json`  queue=connection  class=controlled  tag=lookalike_part

### Batch 181
- `cases_train/connection/connection-0100.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0101.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0102.json`  queue=connection  class=real_fault  tag=missing_page

### Batch 182
- `cases_train/connection/connection-0103.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0104.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0105.json`  queue=connection  class=clean  tag=clean_multipage

### Batch 183
- `cases_train/connection/connection-0106.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0107.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0108.json`  queue=connection  class=compound  tag=compound

### Batch 184
- `cases_train/connection/connection-0109.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0110.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0111.json`  queue=connection  class=controlled  tag=illegible_stamp

### Batch 185
- `cases_train/connection/connection-0112.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0113.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0114.json`  queue=connection  class=real_fault  tag=duplicate_copy

### Batch 186
- `cases_train/connection/connection-0115.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0116.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0117.json`  queue=connection  class=real_fault  tag=wrong_part_number

### Batch 187
- `cases_train/connection/connection-0118.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0119.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0120.json`  queue=connection  class=clean  tag=clean_structured

### Batch 188
- `cases_train/connection/connection-0121.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0122.json`  queue=connection  class=controlled  tag=adjacent_digit
- `cases_train/connection/connection-0123.json`  queue=connection  class=controlled  tag=ambiguous_unit

### Batch 189
- `cases_train/connection/connection-0124.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0125.json`  queue=connection  class=controlled  tag=lookalike_part
- `cases_train/connection/connection-0126.json`  queue=connection  class=real_fault  tag=conflicting_sources

### Batch 190
- `cases_train/connection/connection-0127.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0128.json`  queue=connection  class=real_fault  tag=missing_page
- `cases_train/connection/connection-0129.json`  queue=connection  class=real_fault  tag=superseded_revision

### Batch 191
- `cases_train/connection/connection-0130.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0131.json`  queue=connection  class=clean  tag=clean_multipage
- `cases_train/connection/connection-0132.json`  queue=connection  class=clean  tag=clean_narrative

### Batch 192
- `cases_train/connection/connection-0133.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0134.json`  queue=connection  class=compound  tag=compound
- `cases_train/connection/connection-0135.json`  queue=connection  class=controlled  tag=adjacent_digit

### Batch 193
- `cases_train/connection/connection-0136.json`  queue=connection  class=controlled  tag=ambiguous_unit
- `cases_train/connection/connection-0137.json`  queue=connection  class=controlled  tag=illegible_stamp
- `cases_train/connection/connection-0138.json`  queue=connection  class=controlled  tag=lookalike_part

### Batch 194
- `cases_train/connection/connection-0139.json`  queue=connection  class=real_fault  tag=conflicting_sources
- `cases_train/connection/connection-0140.json`  queue=connection  class=real_fault  tag=duplicate_copy
- `cases_train/connection/connection-0141.json`  queue=connection  class=real_fault  tag=missing_page

### Batch 195
- `cases_train/connection/connection-0142.json`  queue=connection  class=real_fault  tag=superseded_revision
- `cases_train/connection/connection-0143.json`  queue=connection  class=real_fault  tag=wrong_part_number
- `cases_train/connection/connection-0144.json`  queue=connection  class=clean  tag=clean_multipage

### Batch 196
- `cases_train/connection/connection-0145.json`  queue=connection  class=clean  tag=clean_narrative
- `cases_train/connection/connection-0146.json`  queue=connection  class=clean  tag=clean_structured
- `cases_train/connection/connection-0147.json`  queue=connection  class=compound  tag=compound

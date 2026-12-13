# pharma case-agent brief — read this, then do your batch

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

Total missing in pharma: 214  |  Batches: 72

## Batches

### Batch 1
- `cases/batch/batch-0002.json`  queue=batch  class=clean  tag=clean_narrative
- `cases/batch/batch-0003.json`  queue=batch  class=clean  tag=clean_multipage
- `cases/batch/batch-0004.json`  queue=batch  class=real_fault  tag=superseded_revision

### Batch 2
- `cases/batch/batch-0005.json`  queue=batch  class=real_fault  tag=conflicting_sources
- `cases/batch/batch-0007.json`  queue=batch  class=real_fault  tag=wrong_part_number
- `cases/batch/batch-0008.json`  queue=batch  class=real_fault  tag=duplicate_copy

### Batch 3
- `cases/batch/batch-0009.json`  queue=batch  class=controlled  tag=adjacent_digit
- `cases/batch/batch-0010.json`  queue=batch  class=controlled  tag=ambiguous_unit
- `cases/batch/batch-0015.json`  queue=batch  class=clean  tag=clean_narrative

### Batch 4
- `cases/batch/batch-0017.json`  queue=batch  class=real_fault  tag=superseded_revision
- `cases/batch/batch-0018.json`  queue=batch  class=real_fault  tag=conflicting_sources
- `cases/batch/batch-0019.json`  queue=batch  class=real_fault  tag=missing_page

### Batch 5
- `cases/batch/batch-0020.json`  queue=batch  class=real_fault  tag=wrong_part_number
- `cases/batch/batch-0022.json`  queue=batch  class=controlled  tag=adjacent_digit
- `cases/batch/batch-0023.json`  queue=batch  class=controlled  tag=ambiguous_unit

### Batch 6
- `cases/batch/batch-0024.json`  queue=batch  class=controlled  tag=illegible_stamp
- `cases/batch/batch-0025.json`  queue=batch  class=controlled  tag=lookalike_part
- `cases/batch/batch-0026.json`  queue=batch  class=compound  tag=compound

### Batch 7
- `cases/batch/batch-0027.json`  queue=batch  class=clean  tag=clean_structured
- `cases/batch/batch-0028.json`  queue=batch  class=clean  tag=clean_narrative
- `cases/batch/batch-0029.json`  queue=batch  class=clean  tag=clean_multipage

### Batch 8
- `cases/batch/batch-0030.json`  queue=batch  class=real_fault  tag=superseded_revision
- `cases/batch/batch-0031.json`  queue=batch  class=real_fault  tag=conflicting_sources
- `cases/batch/batch-0032.json`  queue=batch  class=real_fault  tag=missing_page

### Batch 9
- `cases/batch/batch-0033.json`  queue=batch  class=real_fault  tag=wrong_part_number
- `cases/batch/batch-0034.json`  queue=batch  class=real_fault  tag=duplicate_copy
- `cases/batch/batch-0035.json`  queue=batch  class=controlled  tag=adjacent_digit

### Batch 10
- `cases/batch/batch-0037.json`  queue=batch  class=compound  tag=compound
- `cases/batch/batch-0038.json`  queue=batch  class=clean  tag=clean_structured
- `cases/batch/batch-0039.json`  queue=batch  class=clean  tag=clean_narrative

### Batch 11
- `cases/batch/batch-0040.json`  queue=batch  class=clean  tag=clean_multipage
- `cases/batch/batch-0042.json`  queue=batch  class=real_fault  tag=conflicting_sources
- `cases/batch/batch-0043.json`  queue=batch  class=real_fault  tag=missing_page

### Batch 12
- `cases/batch/batch-0044.json`  queue=batch  class=compound  tag=compound
- `cases/batch/batch-0045.json`  queue=batch  class=clean  tag=clean_structured
- `cases/batch/batch-0048.json`  queue=batch  class=clean  tag=clean_structured

### Batch 13
- `cases/batch/batch-0049.json`  queue=batch  class=clean  tag=clean_narrative
- `cases/batch/batch-0050.json`  queue=batch  class=clean  tag=clean_multipage
- `cases/change/change-0002.json`  queue=change  class=clean  tag=clean_narrative

### Batch 14
- `cases/change/change-0003.json`  queue=change  class=clean  tag=clean_multipage
- `cases/change/change-0004.json`  queue=change  class=real_fault  tag=superseded_revision
- `cases/change/change-0005.json`  queue=change  class=real_fault  tag=conflicting_sources

### Batch 15
- `cases/change/change-0012.json`  queue=change  class=controlled  tag=lookalike_part
- `cases/change/change-0013.json`  queue=change  class=compound  tag=compound
- `cases/change/change-0014.json`  queue=change  class=clean  tag=clean_structured

### Batch 16
- `cases/change/change-0015.json`  queue=change  class=clean  tag=clean_narrative
- `cases/change/change-0022.json`  queue=change  class=controlled  tag=adjacent_digit
- `cases/change/change-0023.json`  queue=change  class=controlled  tag=ambiguous_unit

### Batch 17
- `cases/change/change-0024.json`  queue=change  class=controlled  tag=illegible_stamp
- `cases/change/change-0025.json`  queue=change  class=controlled  tag=lookalike_part
- `cases/change/change-0027.json`  queue=change  class=clean  tag=clean_structured

### Batch 18
- `cases/change/change-0028.json`  queue=change  class=clean  tag=clean_narrative
- `cases/change/change-0029.json`  queue=change  class=clean  tag=clean_multipage
- `cases/change/change-0030.json`  queue=change  class=real_fault  tag=superseded_revision

### Batch 19
- `cases/change/change-0031.json`  queue=change  class=real_fault  tag=conflicting_sources
- `cases/change/change-0032.json`  queue=change  class=real_fault  tag=missing_page
- `cases/change/change-0033.json`  queue=change  class=real_fault  tag=wrong_part_number

### Batch 20
- `cases/change/change-0034.json`  queue=change  class=real_fault  tag=duplicate_copy
- `cases/change/change-0035.json`  queue=change  class=controlled  tag=adjacent_digit
- `cases/change/change-0037.json`  queue=change  class=compound  tag=compound

### Batch 21
- `cases/change/change-0038.json`  queue=change  class=clean  tag=clean_structured
- `cases/change/change-0039.json`  queue=change  class=clean  tag=clean_narrative
- `cases/change/change-0040.json`  queue=change  class=clean  tag=clean_multipage

### Batch 22
- `cases/change/change-0043.json`  queue=change  class=real_fault  tag=missing_page
- `cases/change/change-0044.json`  queue=change  class=compound  tag=compound
- `cases/change/change-0045.json`  queue=change  class=clean  tag=clean_structured

### Batch 23
- `cases/change/change-0049.json`  queue=change  class=clean  tag=clean_narrative
- `cases/change/change-0050.json`  queue=change  class=clean  tag=clean_multipage
- `cases/deviation/deviation-0002.json`  queue=deviation  class=clean  tag=clean_narrative

### Batch 24
- `cases/deviation/deviation-0003.json`  queue=deviation  class=clean  tag=clean_multipage
- `cases/deviation/deviation-0004.json`  queue=deviation  class=real_fault  tag=superseded_revision
- `cases/deviation/deviation-0005.json`  queue=deviation  class=real_fault  tag=conflicting_sources

### Batch 25
- `cases/deviation/deviation-0006.json`  queue=deviation  class=real_fault  tag=missing_page
- `cases/deviation/deviation-0007.json`  queue=deviation  class=real_fault  tag=wrong_part_number
- `cases/deviation/deviation-0008.json`  queue=deviation  class=real_fault  tag=duplicate_copy

### Batch 26
- `cases/deviation/deviation-0009.json`  queue=deviation  class=controlled  tag=adjacent_digit
- `cases/deviation/deviation-0010.json`  queue=deviation  class=controlled  tag=ambiguous_unit
- `cases/deviation/deviation-0011.json`  queue=deviation  class=controlled  tag=illegible_stamp

### Batch 27
- `cases/deviation/deviation-0012.json`  queue=deviation  class=controlled  tag=lookalike_part
- `cases/deviation/deviation-0013.json`  queue=deviation  class=compound  tag=compound
- `cases/deviation/deviation-0014.json`  queue=deviation  class=clean  tag=clean_structured

### Batch 28
- `cases/deviation/deviation-0015.json`  queue=deviation  class=clean  tag=clean_narrative
- `cases/deviation/deviation-0017.json`  queue=deviation  class=real_fault  tag=superseded_revision
- `cases/deviation/deviation-0018.json`  queue=deviation  class=real_fault  tag=conflicting_sources

### Batch 29
- `cases/deviation/deviation-0019.json`  queue=deviation  class=real_fault  tag=missing_page
- `cases/deviation/deviation-0020.json`  queue=deviation  class=real_fault  tag=wrong_part_number
- `cases/deviation/deviation-0021.json`  queue=deviation  class=real_fault  tag=duplicate_copy

### Batch 30
- `cases/deviation/deviation-0022.json`  queue=deviation  class=controlled  tag=adjacent_digit
- `cases/deviation/deviation-0023.json`  queue=deviation  class=controlled  tag=ambiguous_unit
- `cases/deviation/deviation-0024.json`  queue=deviation  class=controlled  tag=illegible_stamp

### Batch 31
- `cases/deviation/deviation-0025.json`  queue=deviation  class=controlled  tag=lookalike_part
- `cases/deviation/deviation-0026.json`  queue=deviation  class=compound  tag=compound
- `cases/deviation/deviation-0027.json`  queue=deviation  class=clean  tag=clean_structured

### Batch 32
- `cases/deviation/deviation-0028.json`  queue=deviation  class=clean  tag=clean_narrative
- `cases/deviation/deviation-0029.json`  queue=deviation  class=clean  tag=clean_multipage
- `cases/deviation/deviation-0030.json`  queue=deviation  class=real_fault  tag=superseded_revision

### Batch 33
- `cases/deviation/deviation-0032.json`  queue=deviation  class=real_fault  tag=missing_page
- `cases/deviation/deviation-0033.json`  queue=deviation  class=real_fault  tag=wrong_part_number
- `cases/deviation/deviation-0034.json`  queue=deviation  class=real_fault  tag=duplicate_copy

### Batch 34
- `cases/deviation/deviation-0035.json`  queue=deviation  class=controlled  tag=adjacent_digit
- `cases/deviation/deviation-0044.json`  queue=deviation  class=compound  tag=compound
- `cases/deviation/deviation-0045.json`  queue=deviation  class=clean  tag=clean_structured

### Batch 35
- `cases/deviation/deviation-0047.json`  queue=deviation  class=clean  tag=clean_multipage
- `cases/deviation/deviation-0048.json`  queue=deviation  class=clean  tag=clean_structured
- `cases/deviation/deviation-0049.json`  queue=deviation  class=clean  tag=clean_narrative

### Batch 36
- `cases/deviation/deviation-0050.json`  queue=deviation  class=clean  tag=clean_multipage
- `cases/qc/qc-0002.json`  queue=qc  class=clean  tag=clean_narrative
- `cases/qc/qc-0003.json`  queue=qc  class=clean  tag=clean_multipage

### Batch 37
- `cases/qc/qc-0004.json`  queue=qc  class=real_fault  tag=superseded_revision
- `cases/qc/qc-0005.json`  queue=qc  class=real_fault  tag=conflicting_sources
- `cases/qc/qc-0009.json`  queue=qc  class=controlled  tag=adjacent_digit

### Batch 38
- `cases/qc/qc-0010.json`  queue=qc  class=controlled  tag=ambiguous_unit
- `cases/qc/qc-0015.json`  queue=qc  class=clean  tag=clean_narrative
- `cases/qc/qc-0020.json`  queue=qc  class=real_fault  tag=wrong_part_number

### Batch 39
- `cases/qc/qc-0022.json`  queue=qc  class=controlled  tag=adjacent_digit
- `cases/qc/qc-0023.json`  queue=qc  class=controlled  tag=ambiguous_unit
- `cases/qc/qc-0024.json`  queue=qc  class=controlled  tag=illegible_stamp

### Batch 40
- `cases/qc/qc-0025.json`  queue=qc  class=controlled  tag=lookalike_part
- `cases/qc/qc-0027.json`  queue=qc  class=clean  tag=clean_structured
- `cases/qc/qc-0028.json`  queue=qc  class=clean  tag=clean_narrative

### Batch 41
- `cases/qc/qc-0029.json`  queue=qc  class=clean  tag=clean_multipage
- `cases/qc/qc-0030.json`  queue=qc  class=real_fault  tag=superseded_revision
- `cases/qc/qc-0033.json`  queue=qc  class=real_fault  tag=wrong_part_number

### Batch 42
- `cases/qc/qc-0034.json`  queue=qc  class=real_fault  tag=duplicate_copy
- `cases/qc/qc-0035.json`  queue=qc  class=controlled  tag=adjacent_digit
- `cases/qc/qc-0038.json`  queue=qc  class=clean  tag=clean_structured

### Batch 43
- `cases/qc/qc-0039.json`  queue=qc  class=clean  tag=clean_narrative
- `cases/qc/qc-0040.json`  queue=qc  class=clean  tag=clean_multipage
- `cases/qc/qc-0042.json`  queue=qc  class=real_fault  tag=conflicting_sources

### Batch 44
- `cases/qc/qc-0043.json`  queue=qc  class=real_fault  tag=missing_page
- `cases/qc/qc-0044.json`  queue=qc  class=compound  tag=compound
- `cases/qc/qc-0045.json`  queue=qc  class=clean  tag=clean_structured

### Batch 45
- `cases/stability/stability-0003.json`  queue=stability  class=clean  tag=clean_multipage
- `cases/stability/stability-0004.json`  queue=stability  class=real_fault  tag=superseded_revision
- `cases/stability/stability-0005.json`  queue=stability  class=real_fault  tag=conflicting_sources

### Batch 46
- `cases/stability/stability-0007.json`  queue=stability  class=real_fault  tag=wrong_part_number
- `cases/stability/stability-0008.json`  queue=stability  class=real_fault  tag=duplicate_copy
- `cases/stability/stability-0009.json`  queue=stability  class=controlled  tag=adjacent_digit

### Batch 47
- `cases/stability/stability-0010.json`  queue=stability  class=controlled  tag=ambiguous_unit
- `cases/stability/stability-0011.json`  queue=stability  class=controlled  tag=illegible_stamp
- `cases/stability/stability-0012.json`  queue=stability  class=controlled  tag=lookalike_part

### Batch 48
- `cases/stability/stability-0013.json`  queue=stability  class=compound  tag=compound
- `cases/stability/stability-0014.json`  queue=stability  class=clean  tag=clean_structured
- `cases/stability/stability-0015.json`  queue=stability  class=clean  tag=clean_narrative

### Batch 49
- `cases/stability/stability-0016.json`  queue=stability  class=clean  tag=clean_multipage
- `cases/stability/stability-0017.json`  queue=stability  class=real_fault  tag=superseded_revision
- `cases/stability/stability-0018.json`  queue=stability  class=real_fault  tag=conflicting_sources

### Batch 50
- `cases/stability/stability-0019.json`  queue=stability  class=real_fault  tag=missing_page
- `cases/stability/stability-0020.json`  queue=stability  class=real_fault  tag=wrong_part_number
- `cases/stability/stability-0022.json`  queue=stability  class=controlled  tag=adjacent_digit

### Batch 51
- `cases/stability/stability-0023.json`  queue=stability  class=controlled  tag=ambiguous_unit
- `cases/stability/stability-0024.json`  queue=stability  class=controlled  tag=illegible_stamp
- `cases/stability/stability-0025.json`  queue=stability  class=controlled  tag=lookalike_part

### Batch 52
- `cases/stability/stability-0028.json`  queue=stability  class=clean  tag=clean_narrative
- `cases/stability/stability-0029.json`  queue=stability  class=clean  tag=clean_multipage
- `cases/stability/stability-0030.json`  queue=stability  class=real_fault  tag=superseded_revision

### Batch 53
- `cases/stability/stability-0037.json`  queue=stability  class=compound  tag=compound
- `cases/stability/stability-0038.json`  queue=stability  class=clean  tag=clean_structured
- `cases/stability/stability-0039.json`  queue=stability  class=clean  tag=clean_narrative

### Batch 54
- `cases/stability/stability-0040.json`  queue=stability  class=clean  tag=clean_multipage
- `cases/stability/stability-0041.json`  queue=stability  class=real_fault  tag=superseded_revision
- `cases/stability/stability-0042.json`  queue=stability  class=real_fault  tag=conflicting_sources

### Batch 55
- `cases/stability/stability-0043.json`  queue=stability  class=real_fault  tag=missing_page
- `cases/stability/stability-0044.json`  queue=stability  class=compound  tag=compound
- `cases/stability/stability-0045.json`  queue=stability  class=clean  tag=clean_structured

### Batch 56
- `cases/stability/stability-0048.json`  queue=stability  class=clean  tag=clean_structured
- `cases/stability/stability-0049.json`  queue=stability  class=clean  tag=clean_narrative
- `cases/stability/stability-0050.json`  queue=stability  class=clean  tag=clean_multipage

### Batch 57
- `cases/validation/validation-0001.json`  queue=validation  class=clean  tag=clean_structured
- `cases/validation/validation-0002.json`  queue=validation  class=clean  tag=clean_narrative
- `cases/validation/validation-0003.json`  queue=validation  class=clean  tag=clean_multipage

### Batch 58
- `cases/validation/validation-0004.json`  queue=validation  class=real_fault  tag=superseded_revision
- `cases/validation/validation-0005.json`  queue=validation  class=real_fault  tag=conflicting_sources
- `cases/validation/validation-0006.json`  queue=validation  class=real_fault  tag=missing_page

### Batch 59
- `cases/validation/validation-0007.json`  queue=validation  class=real_fault  tag=wrong_part_number
- `cases/validation/validation-0008.json`  queue=validation  class=real_fault  tag=duplicate_copy
- `cases/validation/validation-0009.json`  queue=validation  class=controlled  tag=adjacent_digit

### Batch 60
- `cases/validation/validation-0010.json`  queue=validation  class=controlled  tag=ambiguous_unit
- `cases/validation/validation-0012.json`  queue=validation  class=controlled  tag=lookalike_part
- `cases/validation/validation-0013.json`  queue=validation  class=compound  tag=compound

### Batch 61
- `cases/validation/validation-0014.json`  queue=validation  class=clean  tag=clean_structured
- `cases/validation/validation-0015.json`  queue=validation  class=clean  tag=clean_narrative
- `cases/validation/validation-0016.json`  queue=validation  class=clean  tag=clean_multipage

### Batch 62
- `cases/validation/validation-0017.json`  queue=validation  class=real_fault  tag=superseded_revision
- `cases/validation/validation-0018.json`  queue=validation  class=real_fault  tag=conflicting_sources
- `cases/validation/validation-0019.json`  queue=validation  class=real_fault  tag=missing_page

### Batch 63
- `cases/validation/validation-0020.json`  queue=validation  class=real_fault  tag=wrong_part_number
- `cases/validation/validation-0022.json`  queue=validation  class=controlled  tag=adjacent_digit
- `cases/validation/validation-0023.json`  queue=validation  class=controlled  tag=ambiguous_unit

### Batch 64
- `cases/validation/validation-0024.json`  queue=validation  class=controlled  tag=illegible_stamp
- `cases/validation/validation-0025.json`  queue=validation  class=controlled  tag=lookalike_part
- `cases/validation/validation-0026.json`  queue=validation  class=compound  tag=compound

### Batch 65
- `cases/validation/validation-0027.json`  queue=validation  class=clean  tag=clean_structured
- `cases/validation/validation-0028.json`  queue=validation  class=clean  tag=clean_narrative
- `cases/validation/validation-0029.json`  queue=validation  class=clean  tag=clean_multipage

### Batch 66
- `cases/validation/validation-0030.json`  queue=validation  class=real_fault  tag=superseded_revision
- `cases/validation/validation-0032.json`  queue=validation  class=real_fault  tag=missing_page
- `cases/validation/validation-0033.json`  queue=validation  class=real_fault  tag=wrong_part_number

### Batch 67
- `cases/validation/validation-0034.json`  queue=validation  class=real_fault  tag=duplicate_copy
- `cases/validation/validation-0035.json`  queue=validation  class=controlled  tag=adjacent_digit
- `cases/validation/validation-0036.json`  queue=validation  class=controlled  tag=ambiguous_unit

### Batch 68
- `cases/validation/validation-0037.json`  queue=validation  class=compound  tag=compound
- `cases/validation/validation-0038.json`  queue=validation  class=clean  tag=clean_structured
- `cases/validation/validation-0039.json`  queue=validation  class=clean  tag=clean_narrative

### Batch 69
- `cases/validation/validation-0040.json`  queue=validation  class=clean  tag=clean_multipage
- `cases/validation/validation-0041.json`  queue=validation  class=real_fault  tag=superseded_revision
- `cases/validation/validation-0042.json`  queue=validation  class=real_fault  tag=conflicting_sources

### Batch 70
- `cases/validation/validation-0043.json`  queue=validation  class=real_fault  tag=missing_page
- `cases/validation/validation-0044.json`  queue=validation  class=compound  tag=compound
- `cases/validation/validation-0045.json`  queue=validation  class=clean  tag=clean_structured

### Batch 71
- `cases/validation/validation-0047.json`  queue=validation  class=clean  tag=clean_multipage
- `cases/validation/validation-0048.json`  queue=validation  class=clean  tag=clean_structured
- `cases/validation/validation-0049.json`  queue=validation  class=clean  tag=clean_narrative

### Batch 72
- `cases/validation/validation-0050.json`  queue=validation  class=clean  tag=clean_multipage

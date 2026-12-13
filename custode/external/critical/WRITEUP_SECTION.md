# Where the maximum error is one in a thousand

> DRAFT. Every number below must be replaced by a measured value with a file in
> `custode/artifacts/critical/`. `TODO(measured)` marks a hole; a hole stays a hole
> rather than becoming a guess.

## The question this answers

The headline task asks whether the model can read a document and commit a value
with a calibrated confidence. A hospital asks a narrower question: **how many
documents of this queue can I file without a human, and how wrong will the ones I
file be?**

That is a different metric, and it is the one an operations lead buys. A cell-level
coverage number hides the fact that a document is only filed when *all* of its
fields are right — one wrong cell sends the whole packet to the exception queue.

## Six queues, one contract

`TODO(measured)` — table: queue, the real artifact, the anchor, the field count.
Intake / discharge medication reconciliation / critical laboratory result /
pharmacovigilance case intake / trial eligibility / prior-authorization criteria.

The model sees one schema and one document, single step, no tools, no retry. The
schemas differ; the contract does not: `{"fields": {name: {value, confidence}}}`,
with abstention as `null` or as an explicit enum member (`unknown`,
`cannot_determine`).

## The metric

**STP@b** — straight-through processing at a silent-error budget `b`. Sort the
cases by their weakest field confidence, file a prefix, and take the longest prefix
whose filed cases are wrong at most `b` of the time. A filed case is one where
every value is exact and every field that must be null is null.

`TODO(measured)` — the STP@0.1% and STP@1% table, per queue, per model, three seeds,
mean and spread.

Field-level metrics come from `custode/harness.py` unchanged, so a number here and a
number in the main eval are produced by the same scorer.

## How the cases were built

300 documents, six agents per batch on two models, a mechanical gate between
generation and acceptance.

- The layout is anchored to public artifacts: CMS-1500 and fax cover sheets, RxNorm
  and standard sig vocabulary, CLIA/CAP report structure, FDA MedWatch 3500A and
  ICH E2B(R3) elements, ClinicalTrials.gov eligibility criteria, Medicare Local
  Coverage Determination criteria.
- Two queues — trial eligibility and prior authorization — carry **genuine public
  criteria text**. The rest are real in form and synthetic in substance.
- 30% clean, 35% real fault, 25% controlled stress, 10% compound. The real-fault
  tags are failure modes reported in production document-intake deployments: a wrong
  document type, two patients with the same name, a missing page, a duplicate, a
  superseded version, a fax of a fax, a handwritten field.
- Every case passes ten mechanical tests before it counts: length, structure,
  literal grounding of every non-null value in the document, a written justification
  for every null, no placeholder text, exact schema conformance, the tag's textual
  evidence, and the gold shape the tag requires.
- Two tags are traps in the opposite direction. `unusual_valid_format` and
  `duplicate_copy` have **no null in the gold**: a model that abstains there is
  wrong, and the benchmark counts it.

## Comparing values without manufacturing errors

Half the work in a benchmark like this is not scoring: it is deciding when two
strings are the same answer. Four rules were added after a real run produced false
errors, each one caught by inspecting a failure rather than by guessing:

| rule | the false error it removes | why it is not cheating |
|---|---|---|
| `person` — sort tokens, drop titles and post-nominals | `"Elena Marsh"` vs `"Elena Marsh, MD"` | the credentials are not part of the identity; extra non-credential tokens still count, so a provider returned with their practice is still wrong |
| `payer` — drop parentheticals and plan tiers | `"Cascade Mutual Health Plan"` vs `"…(PPO)"` | the field is the payer, not the product tier |
| `unit` — fold `µ`/`μ` to `u`, `µg` to `mcg`, lower-case | `"µmol/L"` vs `"umol/L"` | the same unit written in two alphabets |
| `date` — parse month names and short timestamps | `"3 MARCH 1963"` vs `"1963-03-03"` | a verbatim copy of a valid date is the same date |
| `number` — four significant figures | a correct lb→kg conversion rounding at the last digit | keeps `1.2` distinct from `12` and `1240` from `1249` |

The oracle self-test enforces the other direction: returning the gold verbatim must
score a perfect case rate. If it does not, a normaliser disagrees with the gate and
every number downstream is suspect.

## What it shows


`TODO(measured)` — the two or three findings that survive across seeds. Candidates,
each of which must be supported by the numbers before it is written:

- whether the adapter beats the base model on straight-through processing, and by
  how much of the queue;
- which queue is hardest, and whether that is a schema problem or a document
  problem;
- whether confidence is trustworthy at the case level — a model can be accurate per
  field and still rank its own cases badly, which is what STP punishes;
- whether a document-specialised model (`deepseek-ocr-2`) is any good at structured
  extraction, or whether OCR skill and extraction skill are simply different.

## What it does not show

These documents are synthetic. Their layout is anchored to public artifacts, and two
queues carry real public criteria text, but patients, values and events are
generated. The adapter was trained on a corpus produced by a similar generator, so
the results measure **calibration on realistic documents, not clinical validity**.
No number here is evidence that the system is safe to deploy in a hospital without
human review.

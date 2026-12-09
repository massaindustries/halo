# External-model comparison (zero-shot, API)

Same scorer, same frozen eval items, same operating point as the submission:
the 540 text items of `massaindustries/custode-mixed-eval` (logs, tables,
entity, triage), one sampling seed (0) at temperature 0.7, max 384 new tokens
(`mistral-large-4-0` is a reasoning model and got an 8192-token budget; its
thinking tokens are not scored). The Archivist/base bars are their official
predictions re-scored on exactly those cells.

Method: each item's chat messages are sent verbatim to an OpenAI-compatible
endpoint; the reply is parsed with the submission's `harness.parse_answer`, so a
reply that breaks the strict JSON contract counts as an abstention (parse rate
in the tables below). Numbers are floor-truncated at 6 decimals.

| model (zero-shot) | provider | cov@1% | silent error | parse rate |
| --- | --- | --- | --- | --- |
| GLM 5.3 | Regolo | 0.290248 | 0.007958 | 0.525926 |
| Mistral Medium 3.5 | Mistral API | 0.080495 | 0.072374 | 0.994444 |
| Mistral Large 2512 | Mistral API | 0.024768 | 0.054348 | 0.388889 |
| DeepSeek V4.1 Flash | Regolo | 0.006192 | 0.017518 | 0.707407 |
| Mistral Small 4 119B | Regolo | 0.002322 | 0.060132 | 0.972222 |
| Mistral Large 4 | Mistral API | 0.001548 | 0.039263 | 0.974074 |
| Gemma 4 31B | Regolo | 0.001548 | 0.068027 | 1.000000 |
| Qwen 3.5 122B | Regolo | 0.000774 | 0.000000 | 0.001852 |
| Apertus 70B | Regolo | 0.000000 | 0.273601 | 0.759259 |

Reference bars on the same cells: Archivist **0.998452** (silent 0.004633) and
the base Ministral-3-8B **0.011610** (silent 0.099831).

Failed attempts kept out of the table: an OpenRouter key had a per-key limit of
$0.00 (every call rejected, 403) and its free-tier models were rate-limited; the
Mistral Large 4 run first failed because the API rejects the `seed` field (it
uses `random_seed`) and because its reasoning consumed a 384-token budget before
answering. The valid runs are the ones whose summaries and per-item predictions
are in this directory.

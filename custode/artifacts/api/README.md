# External-model comparison (zero-shot, API)

Same scorer, same frozen eval items, same operating point as the submission:
the 540 text items of `massaindustries/archivist-eval` (logs, tables, entity,
triage), one sampling seed (0) at temperature 0.7, 8192 new tokens so that no
reply is cut before it ends. Thinking tokens are not scored. `api-384/` keeps
the first run, where a 384-token budget truncated the reasoning models; those
numbers are not used.

Method: each item's chat messages are sent verbatim to an OpenAI-compatible
endpoint with an 8192-token budget instead of 384, because at 384 the reasoning
traces of the thinking models consumed the budget and the reply came back empty
or cut; the reply is parsed with the submission's `harness.parse_answer`, so a
reply that breaks the strict JSON contract counts as an abstention (parse rate
in the table). Numbers are floor-truncated at 6 decimals.

| model (zero-shot) | provider | cov@1% | cov@5% | silent error | parse rate |
| --- | --- | --- | --- | --- | --- |
| Mistral Medium 3.5 | Mistral API | 0.080495 | 0.139319 | 0.072374 | 0.994444 |
| GLM 5.3 | Regolo | 0.023220 | 0.973684 | 0.032437 | 0.996296 |
| DeepSeek V4.1 Flash | Regolo | 0.005418 | 0.986068 | 0.033385 | 1.000000 |
| Qwen 3.5 122B | Regolo | 0.004644 | 0.934985 | 0.056809 | 0.990741 |
| Mistral Small 4 119B | Regolo | 0.002322 | 0.890867 | 0.060132 | 0.972222 |
| Mistral Large 4 | Mistral API | 0.001548 | 0.955882 | 0.039263 | 0.974074 |
| Gemma 4 31B | Regolo | 0.001548 | 0.001548 | 0.068027 | 1.000000 |
| Apertus 70B | Regolo | 0.000000 | 0.000000 | 0.273601 | 0.759259 |

The `cov@5%` column is the honest context for the 1% headline: GLM 5.3,
DeepSeek V4.1 Flash, Qwen 3.5 and Mistral Large 4 all reach 0.89 to 0.99 when the
budget allows five wrong values per hundred, so they can do the extraction. What
they lack is a confidence that ranks their own errors at a 1% budget. Gemma 4
needs a 10% budget to reach 0.996, and Apertus 70B stays at zero at every budget:
it commits wrong values confidently, which is a different failure.

Reference bars on the same cells: Archivist **0.997420** (silent 0.003865) and
the base Ministral-3-8B **0.002064** (silent 0.098315).

Runs kept out of the table: an OpenRouter key had a per-key limit of $0.00 (every
call rejected, 403); a `mistral-large-2512` run returned 330 API failures out of
540 items and is not a valid measurement (its predictions stay in this directory
as evidence, not as a result). The valid runs are the ones whose summaries and
per-item predictions are here.

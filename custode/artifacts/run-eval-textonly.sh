#!/bin/sh
# Text-only eval for Archivist and the base model: the same one command, the
# same published 540 text items (documents dropped), 3 seeds, so the per-budget
# curve and the 540-cell reference bars come from a saved run instead of a
# number quoted in prose.
set -e

python - <<'PY'
import json, sys
sys.path.insert(0, "/custode")
import eval_model as em
items = [it for it in em.load_published_eval() if it.get("source") != "documents"]
with open("/outputs/text-items.jsonl", "w", encoding="utf-8") as fh:
    for it in items:
        fh.write(json.dumps(it, ensure_ascii=False) + "\n")
print("text items:", len(items))
print("sources:", sorted({it.get("source") for it in items}))
PY

echo "== base model =="
t0=$(date +%s)
python /custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16 \
    --items /outputs/text-items.jsonl \
    --out-dir /outputs/preds-text-base > /outputs/eval-text-base.txt 2>&1 \
    || echo "BASE_FAILED=$?" >> /outputs/eval-text-base.txt
t1=$(date +%s)

echo "== Archivist adapter =="
python /custode/eval_command.py massaindustries/archivist-ministral3-8b \
    --items /outputs/text-items.jsonl \
    --out-dir /outputs/preds-text-lora > /outputs/eval-text-lora.txt 2>&1 \
    || echo "LORA_FAILED=$?" >> /outputs/eval-text-lora.txt
t2=$(date +%s)

echo "TIMES base=$((t1-t0))s lora=$((t2-t1))s total=$((t2-t0))s" | tee /outputs/eval-text-times.txt

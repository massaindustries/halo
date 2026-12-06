#!/bin/sh
# Runs the exact judge protocol for the FIVE-SOURCE adapter: the ONE eval command,
# its defaults, 3 seeds, on the base model and on the mixed LoRA adapter. Scores
# the published eval set (massaindustries/custode-mixed-eval: 180 documents +
# 150 logs + 150 tables + 120 entity + 120 triage = 720 items) and reports base
# vs adapter, pooled and per source, plus each side's wall time so run.minutes is
# set from a real number. Predictions + logs go to the bucket.
set -e

echo "== base model =="
t0=$(date +%s)
python /custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16 \
    --out-dir /outputs/preds-mixed2-base > /outputs/eval-mixed2-base.txt 2>&1 \
    || echo "BASE_FAILED=$?" >> /outputs/eval-mixed2-base.txt
t1=$(date +%s)

echo "== mixed lora adapter =="
python /custode/eval_command.py massaindustries/custode-mixed-ministral3-8b-lora \
    --out-dir /outputs/preds-mixed2-lora > /outputs/eval-mixed2-lora.txt 2>&1 \
    || echo "LORA_FAILED=$?" >> /outputs/eval-mixed2-lora.txt
t2=$(date +%s)

echo "TIMES base=$((t1-t0))s lora=$((t2-t1))s total=$((t2-t0))s" | tee /outputs/eval-mixed2-times.txt

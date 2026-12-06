#!/bin/sh
# Runs the exact judge protocol for the FIVE-SOURCE adapter v3 (confidence-
# graded training targets): the ONE eval command, its defaults, 3 seeds, on
# the base model and on the recalibrated mixed LoRA adapter. Scores the fixed
# eval set (massaindustries/custode-mixed-eval: 180 documents + 150 logs +
# 150 tables + 120 entity + 120 triage = 720 items) and reports base vs
# adapter, pooled and per source, plus each side's wall time so run.minutes
# is set from a real number. Predictions + logs go to the bucket.
set -e

echo "== base model =="
t0=$(date +%s)
python /custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16 \
    --out-dir /outputs/preds-mixed3-base > /outputs/eval-mixed3-base.txt 2>&1 \
    || echo "BASE_FAILED=$?" >> /outputs/eval-mixed3-base.txt
t1=$(date +%s)

echo "== mixed lora adapter (graded targets) =="
python /custode/eval_command.py massaindustries/custode-mixed-ministral3-8b-lora-cal \
    --out-dir /outputs/preds-mixed3-lora > /outputs/eval-mixed3-lora.txt 2>&1 \
    || echo "LORA_FAILED=$?" >> /outputs/eval-mixed3-lora.txt
t2=$(date +%s)

echo "TIMES base=$((t1-t0))s lora=$((t2-t1))s total=$((t2-t0))s" | tee /outputs/eval-mixed3-times.txt

#!/bin/sh
# Held-out secondary eval for Archivist: the same one eval command and the same
# 3-seed protocol as the official run, on the disjoint held-out set
# (massaindustries/archivist-heldout-eval: 148 documents + 120 logs + 120
# tables + 100 entity + 100 triage = 588 items / 2416 cells). Base and adapter
# are scored in one job; outputs and wall times go to the bucket.
set -e

echo "== base model =="
t0=$(date +%s)
python /custode/eval_command.py mistralai/Ministral-3-8B-Instruct-2512-BF16 \
    --eval-repo massaindustries/archivist-heldout-eval \
    --out-dir /outputs/preds-heldout-base > /outputs/eval-heldout-base.txt 2>&1 \
    || echo "BASE_FAILED=$?" >> /outputs/eval-heldout-base.txt
t1=$(date +%s)

echo "== mixed lora adapter (Archivist v5) =="
t2=$(date +%s)
python /custode/eval_command.py massaindustries/custode-mixed-ministral3-8b-lora-cal3 \
    --eval-repo massaindustries/archivist-heldout-eval \
    --out-dir /outputs/preds-heldout-lora > /outputs/eval-heldout-lora.txt 2>&1 \
    || echo "LORA_FAILED=$?" >> /outputs/eval-heldout-lora.txt
t3=$(date +%s)

echo "TIMES base=$((t1-t0))s lora=$((t3-t2))s total=$((t3-t0))s" | tee /outputs/eval-heldout-times.txt

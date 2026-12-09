#!/bin/sh
# External-model comparison: Ministral-3-14B-Instruct (BF16), the same family as
# the base but 1.75x larger, scored on the frozen official eval with the same
# one-command protocol (3 seeds, temperature 0.7, 1x H200).
set -e
t0=$(date +%s)
python /custode/eval_command.py mistralai/Ministral-3-14B-Instruct-2512-BF16 \
    --out-dir /outputs/preds-ministral14 > /outputs/eval-ministral14.txt 2>&1 \
    || echo "FAILED=$?" >> /outputs/eval-ministral14.txt
t1=$(date +%s)
echo "TIMES model=$((t1-t0))s" | tee /outputs/eval-ministral14-times.txt

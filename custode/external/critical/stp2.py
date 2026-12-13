"""Two operational quantities, separated.

(A) FULL straight-through: the document needs no human at all -> it has no null
    field and every value is right. Structurally capped by the share of cases
    that have no null gold field.

(B) CLEAN VALUES: the values the model did commit are all right; the cells it
    left blank are handed to a human, field by field. A correct abstention is
    not a doubt about the answer, so it must not sink the document's confidence.

Ordering for (B) uses the minimum confidence among *committed* fields only,
which is what a reviewer's threshold actually sees.
"""
import glob
import json
import os
import sys

CUSTODE = r"C:\Users\franc\WHCIRCLE\halo-private\custode"
CRIT = os.path.join(CUSTODE, "external", "critical")
sys.path.insert(0, CUSTODE)
import fields as fld
import harness

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]
BUDGETS = (0.01, 0.05)

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}


def stp(rows, budget):
    order = sorted(rows, key=lambda r: r["conf"], reverse=True)
    best = errors = i = 0
    while i < len(order):
        j = i
        while j < len(order) and order[j]["conf"] == order[i]["conf"]:
            errors += 0 if order[j]["ok"] else 1
            j += 1
        if errors / j <= budget:
            best = j / len(order)
        i = j
    return best


print("%-10s %-7s %8s %9s %11s %10s %10s" %
      ("model", "queue", "cases", "no-null", "A: full@1%", "B: val@1%", "B: val@5%"))
for slug, name in MODELS:
    rows_a, rows_b = [], []
    per_q = {}
    for q in QUEUES:
        qa, qb = [], []
        for p in glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl")):
            preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
            for cid, c in cases[q].items():
                ans = harness.parse_answer(preds.get(cid, {}).get("output"))
                ok_all, ok_committed, confs_all, confs_committed, has_null = True, True, [], [], False
                for f, cell in c["gold"].items():
                    got = (ans or {}).get("fields", {}).get(f) or {}
                    v, cf = got.get("value"), got.get("confidence")
                    cf = float(cf) if cf is not None else 0.0
                    gold = cell["value"]
                    right = (v is not None) == (gold is not None) and \
                            fld.normalize(f, v) == fld.normalize(f, gold)
                    ok_all = ok_all and right
                    if v is not None:
                        confs_committed.append(cf)
                        ok_committed = ok_committed and \
                            (gold is not None and fld.normalize(f, v) == fld.normalize(f, gold))
                    else:
                        has_null = has_null or (gold is None)
                    confs_all.append(cf)
                if has_null:
                    qa.append({"conf": min(confs_all), "ok": ok_all})
                qb.append({"conf": min(confs_committed) if confs_committed else 0.99,
                           "ok": ok_committed})
        rows_a += qa
        rows_b += qb
        per_q[q] = (len(qa), stp(qa, 0.01) if qa else None, stp(qb, 0.01), stp(qb, 0.05))
    print("%-10s %-7s %8d %8s %11s %10.3f %10.3f" %
          (name, "ALL", len(rows_b), "", stp(rows_a, 0.01) if rows_a else 0.0,
           stp(rows_b, 0.01), stp(rows_b, 0.05)))
    for q in QUEUES:
        n, a, b1, b5 = per_q[q]
        print("%-10s %-7s %8d %8s %11s %10.3f %10.3f" %
              ("", q, n, "", ("%.3f" % a) if a is not None else "-", b1, b5))
    print()

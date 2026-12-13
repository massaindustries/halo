"""How many wrong fields does a failing document carry, per model?

If per-cell accuracy is the same across models but case correctness differs, the
difference is the *clustering* of errors: how many errors land on the same
document.
"""
import collections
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

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}

for slug, name in MODELS:
    hist = collections.Counter()
    which = collections.Counter()
    ncases = 0
    errors = 0
    for q in QUEUES:
        for p in glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl")):
            preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
            for cid, c in cases[q].items():
                ans = harness.parse_answer(preds.get(cid, {}).get("output"))
                bad = []
                for f, cell in c["gold"].items():
                    got = (ans or {}).get("fields", {}).get(f) or {}
                    v = got.get("value")
                    gold = cell["value"]
                    if (v is not None) != (gold is not None) or \
                       fld.normalize(f, v) != fld.normalize(f, gold):
                        bad.append(f)
                hist[len(bad)] += 1
                ncases += 1
                errors += len(bad)
                for f in bad:
                    which[f] += 1
    clean = hist[0] / ncases
    print(f"\n{name}: {ncases} document-seeds, {errors} field errors "
          f"({errors/ncases:.2f} per document), clean {clean:.3f}")
    dist = "  ".join(f"{k}:{hist[k]/ncases:.2f}" for k in sorted(hist))
    print(f"  errors per document -> {dist}")
    print("  worst fields:", ", ".join(f"{f}={c}" for f, c in which.most_common(5)))

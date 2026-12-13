"""Error taxonomy over the saved predictions.

Every wrong cell is assigned one mechanism, from the most specific test that
applies. The point is to know *how* the model fails, not where.

  parse_failure        no JSON object at all
  field_omitted        the field key is missing from the output
  invented             gold is null, the model committed a value
  over_abstention      gold has a value, the model abstained
  swapped_field        the predicted value equals another field's gold
  near_miss_string     edit distance 1-2 from the gold string
  truncated_string     one string is a prefix/substring of the other, 3+ chars apart
  wrong_enum           both are valid members of the same vocabulary
  unit_conversion      numbers related by a known conversion factor
  numeric_rounding     numbers within 1% of each other
  date_shift           both parse as dates, different day
  wrong_number         numbers that are simply different
  other                none of the above
"""
import collections
import glob
import json
import os
import re
import sys
from datetime import datetime

CUSTODE = r"C:\Users\franc\WHCIRCLE\halo-private\custode"
CRIT = os.path.join(CUSTODE, "external", "critical")
sys.path.insert(0, CUSTODE)
import fields as fld
import harness

ROOT = os.path.join(CUSTODE, "artifacts", "critical")
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("massaindustries_archivist-ministral3-8b-v7", "Archivist v7"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

SCHEMA = json.load(open(os.path.join(CRIT, "schema.json"), encoding="utf-8"))["queues"]
ENUMS = {q: {f: s["values"] for f, s in spec["fields"].items() if s["type"] == "enum"}
         for q, spec in SCHEMA.items()}
FACTORS = (0.45359237, 88.4, 17.1, 18.0, 1000.0, 10.0, 0.001, 100.0, 2.20462)


def lev(a, b):
    if abs(len(a) - len(b)) > 8:
        return 99
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def as_num(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def as_date(v):
    s = str(v).strip()
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def classify(queue, field, gold, pred, other_golds, parsed):
    if not parsed:
        return "parse_failure"
    if pred is _ABSENT:
        return "field_omitted"
    if gold is None and pred is not None:
        return "invented"
    if gold is not None and pred is None:
        return "over_abstention"
    if pred is None and gold is None:
        return "none"

    # swapped: the value belongs to a different field
    for g in other_golds:
        if g is not None and fld.normalize(field, pred) == fld.normalize(field, g):
            return "swapped_field"

    if field in ENUMS[queue]:
        vocab = {str(x).upper() for x in ENUMS[queue][field]}
        if str(pred).strip().upper() in vocab and str(gold).strip().upper() in vocab:
            return "wrong_enum"

    a, b = as_num(pred), as_num(gold)
    if a is not None and b is not None and b != 0:
        for f in FACTORS:
            if abs(a / b - f) < 0.02 or abs(b / a - f) < 0.02:
                return "unit_conversion"
        if abs(a - b) / max(abs(b), 1e-9) < 0.01:
            return "numeric_rounding"
        return "wrong_number"

    da, db = as_date(pred), as_date(gold)
    if da and db:
        return "date_shift"

    ps, gs = str(pred).strip().lower(), str(gold).strip().lower()
    if ps in gs or gs in ps:
        return "truncated_string"
    d = lev(ps, gs)
    if 1 <= d <= 2:
        return "near_miss_string"
    return "other"


_ABSENT = object()

cases = {}
for q in QUEUES:
    cases[q] = {c["id"]: c for c in
                (json.loads(l) for l in open(os.path.join(CRIT, q, "accepted.jsonl"), encoding="utf-8"))}

ORDER = ["parse_failure", "field_omitted", "invented", "over_abstention", "swapped_field",
         "near_miss_string", "truncated_string", "wrong_enum", "unit_conversion",
         "numeric_rounding", "date_shift", "wrong_number", "other"]

summary = {}
for slug, name in MODELS:
    cat = collections.Counter()
    per_q = collections.defaultdict(collections.Counter)
    total_cells = 0
    for q in QUEUES:
        for p in glob.glob(os.path.join(ROOT, slug, q, "seed-*.jsonl")):
            preds = {r["id"]: r for r in (json.loads(l) for l in open(p, encoding="utf-8"))}
            for cid, c in cases[q].items():
                raw = preds.get(cid, {}).get("output")
                ans = harness.parse_answer(raw)
                parsed = ans is not None
                for f, cell in c["gold"].items():
                    total_cells += 1
                    gold = cell["value"]
                    if parsed:
                        cellp = ans["fields"].get(f)
                        pred = _ABSENT if cellp is None else cellp.get("value")
                    else:
                        pred = None
                    right = (pred is not _ABSENT) and \
                            ((pred is not None) == (gold is not None)) and \
                            fld.normalize(f, None if pred is _ABSENT else pred) == fld.normalize(f, gold)
                    if right:
                        continue
                    others = [v["value"] for k, v in c["gold"].items() if k != f]
                    c2 = classify(q, f, gold, pred, others, parsed)
                    cat[c2] += 1
                    per_q[q][c2] += 1
    summary[name] = (cat, per_q, total_cells)

print("=== meccanismi di errore, tutte le code (300 casi x 3 seed) ===")
header = "%-20s" % "mechanism" + "".join(f"{n:>11s}" for n in summary)
print(header)
for k in ORDER:
    vals = [summary[n][0][k] for n in summary]
    if sum(vals) == 0:
        continue
    print("%-20s" % k + "".join(f"{v:>11d}" for v in vals))
print("%-20s" % "TOTAL" + "".join(f"{sum(summary[n][0].values()):>11d}" for n in summary))
print("%-20s" % "of cells" + "".join(f"{100*sum(summary[n][0].values())/summary[n][2]:>10.1f}%" for n in summary))

print()
for name in summary:
    cat, per_q, _ = summary[name]
    print(f"--- {name}: meccanismi per coda")
    for q in QUEUES:
        top = ", ".join(f"{k}={v}" for k, v in per_q[q].most_common(4))
        print(f"    {q:7s} {top}")

json.dump({n: dict(summary[n][0]) for n in summary}, open("mechanisms.json", "w"), indent=1)

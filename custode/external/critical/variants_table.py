import json
import os

ROOT = r"C:\Users\franc\WHCIRCLE\halo-private\custode\artifacts\critical"
MODELS = [
    ("massaindustries_archivist-ministral3-8b", "Archivist"),
    ("mistralai_Ministral-3-8B-Instruct-2512-BF16", "base 8B"),
    ("regolo__deepseek-v4.1-flash", "DeepSeek"),
]

print("%-10s %18s %18s" % ("model", "medrec correct/STP", "lab correct/STP"))
for slug, name in MODELS:
    cells = []
    for q in ("medrec", "lab"):
        p = os.path.join(ROOT, slug, q, "summary-seed-0.json")
        d = json.load(open(p, encoding="utf-8"))
        cells.append("%.2f / %.2f" % (d["case_correct_rate"], d["stp_at_0.01"]))
    print("%-10s %18s %18s" % (name, cells[0], cells[1]))

print()
print("=== varianti (seed 0): correct / STP@1% ===")
VAR = ["B1", "B2", "B3"]
for slug, name in MODELS:
    for v in VAR:
        path = os.path.join(ROOT, f"{slug}__{v}")
        if not os.path.isdir(path):
            continue
        cells = []
        for q in ("medrec", "lab"):
            p = os.path.join(path, q, "summary-seed-0.json")
            if not os.path.exists(p):
                cells.append("-")
                continue
            d = json.load(open(p, encoding="utf-8"))
            cells.append("%.2f / %.2f" % (d["case_correct_rate"], d["stp_at_0.01"]))
        print("%-10s %-3s %18s %18s" % (name, v, cells[0], cells[1]))

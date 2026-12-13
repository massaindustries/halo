"""Train/eval overlap between the v7 corpus and ClinicBench-V1.

`validate.py` runs an 8-gram overlap gate while building. That gate is a floor,
not a proof: two documents can share no 8-gram and still be near-duplicates. Here
we measure the quantity a reviewer would measure — for every training document,
the highest containment of its 10-grams in any benchmark document, and the other
way round — and report the distribution, not just a pass/fail.

  python overlap_check.py
"""

from __future__ import annotations

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(HERE)
CRIT = os.path.abspath(os.path.join(V7, "..", "critical"))
CORPUS = os.path.join(V7, "data", "v7.jsonl")
QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]
N = 10


def grams(text: str) -> set[str]:
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(w[i:i + N]) for i in range(max(0, len(w) - N + 1))}


def main() -> int:
    bench = []
    for q in QUEUES:
        p = os.path.join(CRIT, q, "accepted.jsonl")
        for line in open(p, encoding="utf-8"):
            c = json.loads(line)
            bench.append((c["id"], grams(c["document"])))

    train = [json.loads(l) for l in open(CORPUS, encoding="utf-8") if l.strip()]
    train = [(r["id"], grams(r["document"])) for r in train]
    print(f"train docs {len(train)}  bench docs {len(bench)}  shingle {N}")

    # Inverted index over the benchmark side.
    index: dict[str, list[int]] = {}
    for j, (_, g) in enumerate(bench):
        for s in g:
            index.setdefault(s, []).append(j)

    worst = []
    for tid, tg in train:
        hits: dict[int, int] = {}
        for s in tg:
            for j in index.get(s, ()):
                hits[j] = hits.get(j, 0) + 1
        if not hits:
            worst.append((0.0, 0.0, tid, "-", 0))
            continue
        j, shared = max(hits.items(), key=lambda kv: kv[1])
        cont_train = shared / len(tg) if tg else 0.0
        cont_bench = shared / len(bench[j][1]) if bench[j][1] else 0.0
        worst.append((max(cont_train, cont_bench), cont_train, tid, bench[j][0], shared))

    worst.sort(reverse=True)
    print("\n10 most similar training documents to any benchmark document:")
    for score, ct, tid, bid, shared in worst[:10]:
        print(f"  containment {score:.3f}  ({shared} shared shingles, "
              f"{ct:.3f} of the training doc)  {tid} ~ {bid}")

    over = [w for w in worst if w[0] >= 0.10]
    exact_dupe = [w for w in worst if w[0] >= 0.50]
    print(f"\n>= 0.50 containment (duplicate): {len(exact_dupe)}")
    print(f">= 0.10 containment (near):      {len(over)}")
    print(f"median max containment:          {sorted(w[0] for w in worst)[len(worst) // 2]:.4f}")
    return 0 if not exact_dupe else 1


if __name__ == "__main__":
    raise SystemExit(main())

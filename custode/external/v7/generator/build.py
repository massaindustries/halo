#!/usr/bin/env python3
"""Assemble the v7 training corpus.

Calls the six queue builders, mixes the six families, pairs the twins **from the
same seed** so a resolved conflict and its unresolved twin share a body, and runs
the validator over the result.

  python build.py --out ../data/v7.jsonl
  python build.py --out ../data/v7.jsonl --per-queue 20     # smoke
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, V7)

from generator.sources import Sources  # noqa: E402

QUEUES = ["intake", "medrec", "lab", "icsr", "trial", "pa"]

# (family, rows, variants). A two-variant family consumes its rows as twin pairs.
FAMILIES = [
    ("clean", 2200, ["clean"]),
    ("conflict", 800, ["conflict_resolved", "conflict_unresolved"]),
    ("derived", 400, ["derived"]),
    ("disambig", 320, ["disambiguated", "legible_control"]),
    ("absent", 180, ["absent"]),
    ("illegible", 100, ["illegible"]),
]
TOTAL = sum(f[1] for f in FAMILIES)


def split(total: int, parts: int) -> list[int]:
    base, rem = divmod(total, parts)
    return [base + (1 if i < rem else 0) for i in range(parts)]


def load_modules():
    mods = {}
    for q in QUEUES:
        try:
            mods[q] = importlib.import_module(f"generator.queues.{q}")
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP {q}: {type(exc).__name__}: {exc}")
    return mods


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "v7.jsonl"))
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--per-queue", type=int, default=0,
                    help="override: rows per queue (smoke test)")
    args = ap.parse_args(argv)

    src = Sources()
    print("sources:", json.dumps(src.summary()))
    mods = load_modules()
    if not mods:
        print("no queue modules found")
        return 1

    queues = list(mods)
    rng = random.Random(args.seed)
    rows: list[dict] = []
    idx = Counter()
    failed = Counter()

    for family, fam_total, variants in FAMILIES:
        per_q = split(fam_total, len(queues))
        for q, n_rows in zip(queues, per_q):
            mod = mods[q]
            if args.per_queue:
                n_rows = args.per_queue
            if len(variants) == 2:
                pairs = max(1, n_rows // 2)
                for _ in range(pairs):
                    seed = rng.getrandbits(32)
                    idx[q] += 2
                    # Both twins get the *same* idx: a module that varies content by
                    # idx would otherwise produce two different bodies, and the pair
                    # would stop being a pair. The assembler overwrites the ids.
                    try:
                        a = mod.build(random.Random(seed), src, variants[0], idx[q])
                        b = mod.build(random.Random(seed), src, variants[1], idx[q])
                    except Exception as exc:  # noqa: BLE001
                        failed[f"{q}:{family}:{type(exc).__name__}"] += 1
                        continue
                    a["id"] = f"v7-{q}-{idx[q] - 1:06d}"
                    b["id"] = f"v7-{q}-{idx[q]:06d}"
                    a["twin_of"], b["twin_of"] = b["id"], a["id"]
                    rows += [a, b]
            else:
                for _ in range(n_rows):
                    idx[q] += 1
                    try:
                        r = mod.build(random.Random(rng.getrandbits(32)), src,
                                      variants[0], idx[q])
                    except Exception as exc:  # noqa: BLE001
                        failed[f"{q}:{family}:{type(exc).__name__}"] += 1
                        continue
                    r["id"] = f"v7-{q}-{idx[q]:06d}"
                    # The assembler owns the ids, so it owns the links: a module that
                    # computes `twin_of` from its own idx would point at a neighbour
                    # that is not its twin once the families are interleaved.
                    r.pop("twin_of", None)
                    rows.append(r)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    mix = Counter(r.get("variant") for r in rows)
    print(f"\nwrote {len(rows)} rows to {args.out}")
    print("variants:", dict(mix))
    if failed:
        print("build failures:", dict(failed))

    print("\nrunning the validator")
    import validate
    rc = validate.main(["--corpus", args.out, "--clinicbench",
                        os.path.join(HERE, "..", "..", "critical")])
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())

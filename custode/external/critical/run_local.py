#!/usr/bin/env python3
"""Run one local model over one or more queues, three seeds, without reloading.

Loads the model once, then walks every (queue, seed) pair. Written for the Halo
image on Modal, where `eval_model.evaluate` already knows how to load a base model
or a LoRA adapter.

  python run_local.py --model massaindustries/archivist-ministral3-8b \
      --queues intake,medrec --seeds 0,1,2 --out-root /out
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, CUSTODE)
sys.path.insert(0, HERE)

import prompt as pr  # noqa: E402
import score as sc  # noqa: E402


def _read_jsonl(path: str) -> list[dict[str, Any]]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _slug(name: str) -> str:
    return name.replace("/", "_").replace(":", "__")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--queues", default="intake,medrec,lab,icsr,trial,pa")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--out-root", default=os.path.join(CUSTODE, "artifacts", "critical"))
    ap.add_argument("--max-new-tokens", type=int, default=768)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--variants", default="A",
                    help="comma-separated prompt variants, e.g. A,B1,B2,B3")
    args = ap.parse_args(argv)

    import eval_model as em

    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    results: dict[str, Any] = {"model": args.model, "variants": variants, "queues": {}}

    for variant in variants:
        slug = _slug(args.model) + ("" if variant == "A" else f"__{variant}")
        for queue in [q for q in args.queues.split(",") if q.strip()]:
            path = os.path.join(HERE, queue, "accepted.jsonl")
            if not os.path.exists(path):
                print(f"SKIP {queue}: no accepted.jsonl")
                continue
            cases = _read_jsonl(path)
            if args.limit:
                cases = cases[: args.limit]
            items = pr.eval_items(queue, cases, variant)
            folder = os.path.join(args.out_root, slug, queue)
            os.makedirs(folder, exist_ok=True)
            results["queues"].setdefault(f"{variant}/{queue}", {"cases": len(cases), "seeds": {}})

            for seed in seeds:
                t0 = time.time()
                preds = em.evaluate(
                    args.model, items, do_sample=True, temperature=0.7, seed=seed,
                    max_new_tokens=args.max_new_tokens, batch_size=args.batch_size,
                )
                with open(os.path.join(folder, f"seed-{seed}.jsonl"), "w",
                          encoding="utf-8") as fh:
                    for p in preds:
                        fh.write(json.dumps(p, ensure_ascii=False) + "\n")
                res = sc.report(cases, preds, queue)
                res["seconds"] = round(time.time() - t0, 1)
                res.pop("curve", None)
                res.pop("failures", None)
                with open(os.path.join(folder, f"summary-seed-{seed}.json"),
                          "w", encoding="utf-8") as fh:
                    json.dump(res, fh, indent=1)
                results["queues"][f"{variant}/{queue}"]["seeds"][str(seed)] = {
                    "case_correct_rate": res["case_correct_rate"],
                    "stp_at_0.001": res["stp_at_0.001"],
                    "stp_at_0.01": res["stp_at_0.01"],
                    "seconds": res["seconds"],
                }
                print(f"{variant} {queue} seed {seed}  correct {res['case_correct_rate']:.2f}  "
                      f"STP@0.1% {res['stp_at_0.001']:.2f}  "
                      f"STP@1% {res['stp_at_0.01']:.2f}  {res['seconds']}s")

        with open(os.path.join(args.out_root, slug, "summary.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(results, fh, indent=1)
    print("CUSTODE_RESULT " + json.dumps(results)[:2000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

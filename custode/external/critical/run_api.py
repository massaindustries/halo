#!/usr/bin/env python3
"""Run the API models over the high-stakes benchmark.

Reuses `custode/api_eval.py` for transport (same providers, same key lookup) and
`score.py` for the metrics, so an API number and a local number are produced the
same way.

  python run_api.py --queue intake --models regolo:deepseek-v4.1-flash --seeds 0
  python run_api.py --queue intake --models regolo:deepseek-v4.1-flash,regolo:glm5.3 \
                    --seeds 0,1,2 --limit 5 --dry-run

Predictions land in custode/artifacts/critical/<slug>/<queue>/seed-<n>.jsonl,
one summary per (model, queue) in the same folder.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
CUSTODE = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, CUSTODE)
sys.path.insert(0, HERE)

import api_eval as ae  # noqa: E402
import prompt as pr  # noqa: E402
import score as sc  # noqa: E402

OUT = os.path.join(CUSTODE, "artifacts", "critical")

# A 12-field JSON with confidences needs room, and on regolo the reasoning tokens
# are billed against the same budget: qwen3.5-122b spends ~230 of them on a
# one-line answer. Measured on 2026-12-11 with probe_regolo.py, so these are sized
# from observation, not guessed.
MAXTOK = {
    "qwen3.5-122b": 6000,
    "glm5.3": 6000,
    "deepseek-v4.1-flash": 6000,
    "deepseek-ocr-2": 1200,
}
DEFAULT_MAXTOK = 3000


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


def run_one(provider: str, model: str, queue: str, seeds: list[int],
            cases: list[dict[str, Any]], workers: int,
            variant: str = "A") -> dict[str, Any]:
    key = ae.key_for(provider)
    if not key:
        return {"model": f"{provider}:{model}", "error": "no key"}

    items = pr.eval_items(queue, cases, variant)
    tag = f"{provider}__{model}" + ("" if variant == "A" else f"__{variant}")
    folder = os.path.join(OUT, _slug(tag), queue)
    os.makedirs(folder, exist_ok=True)
    out: dict[str, Any] = {"queue": queue, "provider": provider, "model": model,
                           "cases": len(cases), "seeds": {}}

    for seed in seeds:
        t0 = time.time()

        def one(it):
            return it, ae.call(provider, model, it["messages"], key,
                               temperature=0.7, seed=seed,
                               max_tokens=MAXTOK.get(model, DEFAULT_MAXTOK))

        preds, fails = [], 0
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for it, text in ex.map(one, items):
                if text is None:
                    fails += 1
                    preds.append({"id": it["id"], "output": ""})
                else:
                    preds.append({"id": it["id"], "output": text})

        path = os.path.join(folder, f"seed-{seed}.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            for p in preds:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")

        res = sc.report(cases, preds, queue)
        res["fails"] = fails
        res["seconds"] = round(time.time() - t0, 1)
        res.pop("curve", None)
        res.pop("failures", None)
        out["seeds"][str(seed)] = res
        with open(os.path.join(folder, f"summary-seed-{seed}.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(res, fh, indent=1)

        print(f"  {provider}:{model} seed {seed}  "
              f"correct {res['case_correct_rate']:.2f}  "
              f"STP@0.1% {res['stp_at_0.001']:.2f}  "
              f"STP@1% {res['stp_at_0.01']:.2f}  fails {fails}  "
              f"{res['seconds']}s")

    keys = list(out["seeds"])
    if keys:
        out["mean"] = {
            "case_correct_rate": sum(out["seeds"][k]["case_correct_rate"] for k in keys) / len(keys),
            "stp_at_0.001": sum(out["seeds"][k]["stp_at_0.001"] for k in keys) / len(keys),
            "stp_at_0.01": sum(out["seeds"][k]["stp_at_0.01"] for k in keys) / len(keys),
        }
    with open(os.path.join(folder, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", action="append", required=True)
    ap.add_argument("--models", required=True,
                    help="comma-separated provider:model, provider:model")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--variant", default="A", choices=["A", "B1", "B2", "B3"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    runs = []
    for spec in args.models.split(","):
        provider, _, model = spec.strip().partition(":")
        if not model:
            raise SystemExit(f"bad model spec {spec!r}, expected provider:model")
        runs.append((provider, model))

    for queue in args.queue:
        cases = _read_jsonl(os.path.join(HERE, queue, "accepted.jsonl"))
        if args.limit:
            cases = cases[: args.limit]
        print(f"queue {queue}: {len(cases)} cases, {len(seeds)} seed(s), "
              f"{len(runs)} model(s)")
        if args.dry_run:
            for p, m in runs:
                print(f"  would run {p}:{m} -> "
                      f"{os.path.join(OUT, _slug(f'{p}__{m}'), queue)}")
            continue
        for provider, model in runs:
            run_one(provider, model, queue, seeds, cases, args.workers, args.variant)
    return 0


if __name__ == "__main__":
    sys.exit(main())

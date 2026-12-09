#!/usr/bin/env python3
"""External-model benchmark over the frozen eval, via OpenAI-compatible APIs.

Text sources only (logs/tables/entity/triage, the same 540 items and the same
id set as the official eval); one sampling seed (0) at temperature 0.7, exactly
the official per-seed settings. Predictions are parsed and scored by the
submission's own harness, so the numbers are directly comparable with the
Archivist/base text-subset bars.

Providers (keys read from the local config, never printed):
  regolo      https://api.regolo.ai/v1        (opencode.json)
  openrouter  https://openrouter.ai/api/v1    (auth.json)
  mistral     https://api.mistral.ai/v1       (temp key file, optional)

Run from custode/:
  python api_eval.py --pilot                 # 6 items on gpt-oss-120b
  python api_eval.py --all                   # the model list below
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as h  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artifacts", "api")

BASE = {
    "regolo": "https://api.regolo.ai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "mistral": "https://api.mistral.ai/v1",
}

MODELS = [
    ("mistral", "mistral-large-4-0"),
    ("mistral", "mistral-large-2512"),
    ("mistral", "mistral-medium-3.5"),
    ("regolo", "qwen3.5-122b"),
    ("regolo", "mistral-small-4-119b"),
    ("regolo", "apertus-70b"),
    ("regolo", "glm5.3"),
    ("regolo", "gemma4-31b"),
    ("regolo", "deepseek-v4.1-flash"),
]

# The Mistral flagship is a reasoning model: its thinking tokens consume the
# budget before the answer. Give it room; the scored content is the answer only.
MAXTOK = {"mistral-large-4-0": 8192}


def key_for(provider: str) -> str | None:
    if provider == "regolo":
        p = r"C:\Users\franc\AppData\Local\Temp\opencode\regolo_key.txt"
        if os.path.exists(p):
            return open(p).read().strip()
        cfg = json.load(open(os.path.expanduser(r"~\.config\opencode\opencode.json"), encoding="utf-8"))
        return ((cfg.get("provider") or {}).get("regolo-ai") or {}).get("options", {}).get("apiKey")
    if provider == "openrouter":
        auth = json.load(open(os.path.expanduser(r"~\.local\share\opencode\auth.json"), encoding="utf-8"))
        return (auth.get("openrouter") or {}).get("key")
    if provider == "mistral":
        p = r"C:\Users\franc\AppData\Local\Temp\opencode\mistral_key.txt"
        return open(p).read().strip() if os.path.exists(p) else None
    return None


def _content(msg) -> str:
    c = msg.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "".join(b.get("text") or "" for b in c
                       if isinstance(b, dict) and b.get("type") in ("text", "output_text"))
    return ""


def call(provider: str, model: str, messages: list[dict], key: str,
         temperature=0.7, seed=0, max_tokens=384, tries=3) -> str | None:
    body = json.dumps({
        "model": model, "messages": messages, "temperature": temperature,
        "max_tokens": max_tokens,
        ("random_seed" if provider == "mistral" else "seed"): seed,
    }).encode("utf-8")
    req = urllib.request.Request(
        BASE[provider] + "/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8"))
            return _content(data["choices"][0]["message"])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None
        except Exception:  # noqa: BLE001
            if attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--provider", default=None)
    ap.add_argument("--model", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    import eval_model as em
    items = [it for it in em.load_published_eval() if it.get("source") != "documents"]
    if args.limit:
        items = items[: args.limit]
    os.makedirs(OUT, exist_ok=True)
    print(f"text items: {len(items)}")

    runs = MODELS
    if args.model:
        runs = [(args.provider, args.model)]
    elif args.pilot:
        runs = [("regolo", "gpt-oss-120b")]

    for provider, model in runs:
        key = key_for(provider)
        if not key:
            print(f"SKIP {provider}/{model}: no key")
            continue
        t0 = time.time()

        def one(it):
            return it, call(provider, model, it["messages"], key,
                            max_tokens=MAXTOK.get(model, 384))

        preds = []
        fails = 0
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            for it, out in ex.map(one, items):
                if out is None:
                    fails += 1
                    preds.append({"id": it["id"], "output": ""})
                else:
                    preds.append({"id": it["id"], "output": out})
        dt = time.time() - t0
        score = h.score(items, preds)
        tag = model.replace("/", "_")
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, f"{tag}-preds.jsonl"), "w", encoding="utf-8") as fh:
            for p in preds:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")
        summary = {
            "provider": provider, "model": model, "items": len(items),
            "fails": fails, "seconds": round(dt, 1),
            "parse_rate": round(score["parse_rate"], 6),
            "silent_error_rate": round(score["silent_error_rate"], 6),
            "cov@1%": round(score["coverage_at_0.01"], 6),
            "cov@0.5%": round(score["coverage_at_0.005"], 6),
            "cov@2%": round(score["coverage_at_0.02"], 6),
            "auc_committed": round(score["auc_risk_coverage_committed"], 6),
            "per_source": {s: round(d["coverage_at_0.01"], 6) for s, d in score["per_source"].items()},
        }
        with open(os.path.join(OUT, f"{tag}.json"), "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1)
        print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Publish the v7 training set as one dataset with the v6 schema.

Halo's loader concatenates a dataset list on the columns the entries share, and
v6/v7 disagree on everything except `prompt`, which silently drops `images` and
turns the run into a text-only one. One repo, one schema, no ambiguity.

v6 columns: prompt, images, item_id, source
v7 columns: id, queue, variant, prompt, images  -> item_id/source here.

  python merge_push.py            # build + push to massaindustries/archivist-sft-v7
"""

import os

from datasets import concatenate_datasets, load_dataset

V6 = "massaindustries/archivist-sft-v6"
V7 = "massaindustries/archivist-sft-v7"
OUT = "massaindustries/archivist-sft-v7"
SEED = 20261212


def main() -> int:
    v6 = load_dataset(V6, split="train")
    v7 = load_dataset(V7, split="train", data_files="v7_sft.jsonl")
    print("v6", len(v6), v6.column_names)
    print("v7", len(v7), v7.column_names)

    v7 = v7.map(
        lambda r: {"item_id": r["id"], "source": f"v7:{r['queue']}"},
        remove_columns=[c for c in v7.column_names if c not in ("prompt", "images")],
    )
    v7 = v7.select_columns(v6.column_names)
    v7 = v7.cast(v6.features)

    both = concatenate_datasets([v6, v7]).shuffle(seed=SEED)
    print("merged", len(both), both.column_names)
    print("empty images:", sum(1 for i in both["images"] if not i))

    both.push_to_hub(OUT, private=True,
                     commit_message=f"v7: {len(v6)} supplier + {len(v7)} clinical rows, one schema")
    print("pushed", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

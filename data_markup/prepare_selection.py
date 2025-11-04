#!/usr/bin/env python3
"""
prepare_selection.py
1) Shuffles the source jsonl (deterministically by seed) and saves it to workspace/shuffled.jsonl
2) Takes a slice offset..offset+n and saves it to tasks_for_doccano_{offset}_{n}.jsonl
Usage:
python prepare_selection.py --input data.jsonl --workspace ./dworkspace --n 100 --offset 0 --seed 42
"""
import argparse
import json
import os
import random
from pathlib import Path

def read_jsonl(path):
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception as e:
                raise ValueError(f"JSON parsing error in line {i}: {e}")
            # check required fields
            if "id" not in obj or "text" not in obj:
                raise ValueError(f"Each object must contain keys 'id' and 'text' (line {i})")
            out.append(obj)
    return out

def write_jsonl(list_of_objs, path):
    with open(path, "w", encoding="utf-8") as f:
        for obj in list_of_objs:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def main(args):
    workspace = Path(args.workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    shuffled_path = workspace / "shuffled.jsonl"
    meta_path = workspace / "metadata.json"

    # If shuffled already exists and force_shuffle is not set — reuse it
    if shuffled_path.exists() and not args.force_shuffle:
        print(f"[INFO] Found existing shuffled: {shuffled_path}")
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        src = meta.get("source_file")
        saved_seed = meta.get("seed")
        if src != str(args.input):
            print(f"[WARN] The workspace contains shuffled created from a different file: {src}. To recreate it - run with --force-shuffle")
        else:
            print(f"[INFO] seed in workspace = {saved_seed}, current seed = {args.seed}")
        shuffled = read_jsonl(shuffled_path)
    else:
        print("[INFO] Creating new shuffled.jsonl ...")
        data = read_jsonl(args.input)
        rng = random.Random(args.seed)
        order = list(range(len(data)))
        rng.shuffle(order)
        shuffled = [data[i] for i in order]
        write_jsonl(shuffled, shuffled_path)
        meta = {"source_file": str(args.input), "seed": args.seed, "total": len(shuffled)}
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        print(f"[OK] shuffled saved to {shuffled_path} (seed={args.seed}, total={len(shuffled)})")

    total = len(shuffled)
    offset = args.offset
    n = args.n
    if offset >= total:
        raise ValueError(f"offset ({offset}) >= total ({total})")
    end = min(offset + n, total)
    selected = []
    for idx in range(offset, end):
        item = shuffled[idx]
        # build an entry for Doccano: field "text" and meta with id (so that Doccano keeps it after export)
        selected.append({
            "text": item["text"],
            "meta": {"id": item["id"], "shuffled_index": idx}
        })

    out_name = workspace / f"tasks_for_doccano_{offset}_{n}.jsonl"
    write_jsonl(selected, out_name)

    # Save manifest of the current selection
    manifest = {
        "workspace": str(workspace),
        "source": str(args.input),
        "seed": args.seed,
        "total": total,
        "offset": offset,
        "n": n,
        "outfile": str(out_name)
    }
    with open(workspace / f"manifest_{offset}_{n}.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"[OK] Saved {len(selected)} tasks to {out_name}")
    print("Next: import this file into Doccano as SequenceLabeling (JSONL).")
    print("Labels: Skill, Knowledge")
    print("After annotation export JSONL and run merge_annotations.py")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, help="source jsonl (each line {'id':..., 'text':...})")
    p.add_argument("--workspace", default="./dworkspace", help="workspace folder")
    p.add_argument("--n", type=int, required=True, help="number of tasks to take")
    p.add_argument("--offset", type=int, default=0, help="offset in shuffled (0..)")
    p.add_argument("--seed", type=int, default=42, help="seed for deterministic shuffle")
    p.add_argument("--force-shuffle", action="store_true", help="recreate shuffled even if it exists")
    args = p.parse_args()
    main(args)

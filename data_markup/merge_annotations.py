#!/usr/bin/env python3
"""
merge_annotations.py
This script merges Doccano export with the original jsonl by `id` 
(or by matching text if `id` is missing).
Output: merged_annotated.jsonl with objects in format:
{
  "id": ...,
  "text": "...",
  "entities": [{"start": int, "end": int, "label": "Skill", "text": "..."}]
}
Usage:
python merge_annotations.py --original data.jsonl --doccano_export doccano_export.jsonl --output merged.jsonl --workspace ./dworkspace
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

# --- Read JSONL file line by line ---
def read_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)

# --- Build mappings: text -> list of ids, and id -> object ---
def build_text_to_ids_map(original):
    text_map = defaultdict(list)   # text -> multiple ids (in case of duplicates)
    id_map = {}                    # id -> original object
    for obj in original:
        sid = str(obj["id"])
        txt = obj["text"].strip()
        text_map[txt].append(sid)
        id_map[sid] = obj
    return text_map, id_map

# --- Extract entities from a Doccano object (supporting different export formats) ---
def extract_entities_from_doccano_obj(obj):
    text = obj.get("text", "")  # exported text
    entities = []

    # Case 1: simple format "labels": [[start, end, "Label"], ...]
    if "labels" in obj and isinstance(obj["labels"], list):
        for lab in obj["labels"]:
            try:
                if isinstance(lab, list) and len(lab) >= 3:
                    start = int(lab[0]); end = int(lab[1]); label = lab[2]
                    span_text = text[start:end] if text else lab[3] if len(lab) > 3 else None
                    entities.append({"start": start, "end": end, "label": label, "text": span_text})
            except Exception:
                continue

    # Case 2: export format with "annotations" -> list -> "result"
    if "annotations" in obj and isinstance(obj["annotations"], list):
        for ann in obj["annotations"]:
            res_list = ann.get("result") if isinstance(ann, dict) else None
            if not res_list:
                continue
            for res in res_list:
                val = res.get("value", {})
                if not isinstance(val, dict):
                    continue
                if "start" in val and "end" in val:
                    start = int(val["start"]); end = int(val["end"])
                    # label may be under "labels" (list) or "label"
                    label = None
                    if "labels" in val and isinstance(val["labels"], list) and val["labels"]:
                        label = val["labels"][0]
                    elif "label" in val:
                        label = val["label"]
                    span_text = val.get("text", text[start:end] if text else None)
                    entities.append({"start": start, "end": end, "label": label, "text": span_text})

    # Case 3: some exports include "result" directly at top level
    if "result" in obj and isinstance(obj["result"], list):
        for res in obj["result"]:
            val = res.get("value", {})
            if "start" in val and "end" in val:
                start = int(val["start"]); end = int(val["end"])
                label = None
                if "labels" in val and isinstance(val["labels"], list) and val["labels"]:
                    label = val["labels"][0]
                elif "label" in val:
                    label = val["label"]
                span_text = val.get("text", text[start:end] if text else None)
                entities.append({"start": start, "end": end, "label": label, "text": span_text})

    # Remove duplicates
    uniq = []
    seen = set()
    for e in entities:
        key = (e.get("start"), e.get("end"), str(e.get("label")))
        if key not in seen:
            seen.add(key)
            uniq.append(e)
    return uniq

# --- Main merging logic ---
def main(args):
    # Load original dataset
    orig_list = list(read_jsonl(args.original))
    text_map, id_map = build_text_to_ids_map(orig_list)

    # Load Doccano export
    exported = list(read_jsonl(args.doccano_export))

    merged = []
    not_matched = 0
    for obj in exported:
        # Try to find id: first check meta.id, then top-level "id"
        sid = None
        if "meta" in obj and isinstance(obj["meta"], dict) and "id" in obj["meta"]:
            sid = str(obj["meta"]["id"])
        elif "id" in obj:
            sid = str(obj["id"])

        # If no id found → fallback to matching by trimmed text
        if sid is None:
            txt = obj.get("text", "").strip()
            cand = text_map.get(txt, [])
            if len(cand) == 1:
                sid = cand[0]
            elif len(cand) > 1:
                sid = cand[0]  # pick first if multiple (user should verify manually)
            else:
                sid = None

        # Extract entities from this record
        entities = extract_entities_from_doccano_obj(obj)

        if sid is None:
            not_matched += 1
            # Save record with id = None if no match
            merged.append({"id": None, "text": obj.get("text", ""), "entities": entities})
        else:
            # Use original text to ensure consistency
            original_text = id_map.get(sid, {}).get("text", obj.get("text", ""))
            merged.append({"id": sid, "text": original_text, "entities": entities})

    # Write merged output
    out_path = Path(args.output)
    with open(out_path, "w", encoding="utf-8") as f:
        for rec in merged:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"[OK] merged saved to {out_path}. Total exported records: {len(exported)}. Not matched by id/text: {not_matched}.")
    print("Check results carefully, especially records with id==null or with zero entities.")
    
    # Optional: save short report separately
    if args.save_separate:
        sep = Path(args.save_separate)
        with open(sep, "w", encoding="utf-8") as f:
            json.dump({"merged_count": len(merged), "not_matched": not_matched}, f, ensure_ascii=False, indent=2)
        print(f"[INFO] short report saved to {sep}")

# --- Entry point ---
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--original", required=True, help="original jsonl file")
    p.add_argument("--doccano_export", required=True, help="Doccano exported file (JSONL)")
    p.add_argument("--output", required=True, help="path to save merged jsonl")
    p.add_argument("--workspace", default="./dworkspace", help="workspace (optional, for compatibility)")
    p.add_argument("--save_separate", default=None, help="optionally save a short report (json)")
    args = p.parse_args()
    main(args)

# sciclassify/merge.py

import json
from typing import List

def merge_metadata(title_author_path: str, abstr_kw_path: str, output_path: str = "../results/merged_final_data.json") -> List[dict]:
    with open(title_author_path, "r", encoding="utf-8") as f1:
        title_data = json.load(f1)
    with open(abstr_kw_path, "r", encoding="utf-8") as f2:
        abstr_data = json.load(f2)

    # Create dict from abstract data for fast lookup
    abstr_dict = {entry["file"]: entry for entry in abstr_data}

    merged = []
    for entry in title_data:
        file = entry.get("file")
        if file in abstr_dict:
            merged.append({
                "file": file,
                "title": entry.get("title", ""),
                "authors": entry.get("authors", []),
                "abstract": abstr_dict[file].get("abstract", ""),
                "keywords": abstr_dict[file].get("keywords", "")
            })

    with open(output_path, "w", encoding="utf-8") as out:
        json.dump(merged, out, ensure_ascii=False, indent=2)

    print(f"[DONE] Merged {len(merged)} entries → {output_path}")
    return merged
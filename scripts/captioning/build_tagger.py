#!/usr/bin/env python3
"""Qira working copy of Mick's Dataset Tagger 1.5: F05's proven Krea 2 copy with ONLY the trigger word and dataset path changed. Mick's original is read only."""
import hashlib, json, sys
from pathlib import Path
S = Path("/workspace/acfs/workflows"); O = S / "original/260713_MICKMUMPITZ_DATASET-TAGGER_1-5.json"; F = S / "working/260713_MICKMUMPITZ_DATASET-TAGGER_1-5__dataset_v1_krea2.json"
out = Path(sys.argv[1]); T, P = "Q1r4V4l3n", sys.argv[2]; assert P.endswith("/") and T.isalnum(); w = json.load(open(F)); byid = {n["id"]: n for n in w["nodes"]}
assert byid[19]["widgets_values"] == ["Z3lv4F05"] and byid[17]["widgets_values"] == ["/workspace/acfs-env/ComfyUI/output/dataset_v1/"] and byid[77]["widgets_values"][0] == "12 - Krea 2"
byid[19]["widgets_values"] = [T]; byid[17]["widgets_values"] = [P]
def flat(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, f"{p}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from flat(v, f"{p}/{i}")
    else: yield p, o
a, b = dict(flat(json.load(open(F)))), dict(flat(w)); d = [(a.get(k), b.get(k)) for k in a.keys() | b.keys() if a.get(k) != b.get(k)]; assert len(d) == 2, d
assert "Z3lv4F05" not in json.dumps(w); out.parent.mkdir(parents=True, exist_ok=True); json.dump(w, open(out, "w"), indent=1)
print("TAGGER_OK changes:", d, "| Mick original sha256", hashlib.sha256(O.read_bytes()).hexdigest()[:16])

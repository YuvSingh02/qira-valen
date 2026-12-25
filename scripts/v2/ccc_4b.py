#!/usr/bin/env python3
"""CCC 4.01 for klein 4B: copies the original graph, swaps two loader files, removes LoRA #664 (9B only) and IdentityGuidance #824 (noncommercial).  ccc_4b.py ORIGINAL OUT"""
import json, sys
d = json.load(open(sys.argv[1])); N = {n["id"]: n for n in d["nodes"]}
N[527]["widgets_values"][0] = "flux-2-klein-4b.safetensors"; N[528]["widgets_values"][0] = "qwen_3_4b.safetensors"
drop = {664, 824}; dead = {562, 619, 623}; keep = 620                       # link 620 fed SetNode 'model'; it now starts at the UNET loader
for l in d["links"]:
    if l[0] == keep: l[1], l[2] = 527, 0
d["links"] = [l for l in d["links"] if l[0] not in dead]; d["nodes"] = [n for n in d["nodes"] if n["id"] not in drop]; N[527]["outputs"][0]["links"] = [keep, 834]
for n in d["nodes"]:
    for o in n.get("outputs") or []: o["links"] = [x for x in (o.get("links") or []) if x not in dead]
json.dump(d, open(sys.argv[2], "w")); print("CCC_4B_COPY_OK nodes", len(d["nodes"]))

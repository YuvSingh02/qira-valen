#!/usr/bin/env python3
"""Read-only: for images flagged MISSING by audit_instance.py, is there a pixel-identical backed-up image in qira-run (or F05 repo)?"""
import hashlib, json, os
from collections import Counter
from pathlib import Path
from PIL import Image
r = json.load(open("/tmp/qira_audit.json")); px = lambda p: hashlib.sha256((str((i := Image.open(p).convert("RGB")).size)).encode() + i.tobytes()).hexdigest(); E = {".png", ".jpg", ".jpeg", ".webp"}
known = {}
for d in ("/workspace/qira-run", "/workspace/acfs"):
    for p in Path(d).rglob("*"):
        if p.suffix.lower() in E: known.setdefault(px(p), str(p))
for g, v in r.items():
    print(g.replace("/workspace/", ""), v["count"]); un, other = [], []
    for p, s in v["missing"]:
        if Path(p).suffix.lower() in E: (un.append(p) if px(p) not in known else None)
        else: other.append(p)
    im = [p for p, _ in v["missing"] if Path(p).suffix.lower() in E]
    if im: print("   images flagged", len(im), "| pixel-identical copy backed up", len(im) - len(un), "| UNIQUE", len(un), Counter(str(Path(p).parent).replace(g, "") for p in un)); [print("     ", p.replace(g, ""), Image.open(p).size) for p in un[:12]]
    if other: print("   non-image", len(other), [Path(p).name for p in other][:9])
print("PIXEL_AUDIT_DONE")

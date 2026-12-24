#!/usr/bin/env python3
"""Copy files that audit_instance.py could not match into qira-run/instance-67773031-final (copies only). Skips re-downloadable
Manager caches and the stock example image. Refuses any text file that looks like it holds a token."""
import json, re, shutil, sys
from pathlib import Path
r = json.load(open("/tmp/qira_audit.json")); O = Path("/workspace/qira-run/instance-67773031-final"); bad, n = [], 0
for g, v in r.items():
    for p, _ in v["missing"]:
        p = Path(p)
        if "__manager/cache" in str(p) or p.name == "example.png" or O in p.parents: continue
        if p.suffix.lower() not in {".png", ".jpg", ".db"} and re.search(r"hf_[A-Za-z0-9]{20,}|[?&]token=\w{8,}|Bearer \w{12,}", p.read_text(errors="ignore")): bad.append(str(p)); continue
        d = O / str(p.relative_to("/workspace")); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, d); n += 1
print("LEFTOVERS_COPIED", n, "| skipped, possible token:", bad)

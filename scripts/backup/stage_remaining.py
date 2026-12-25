#!/usr/bin/env python3
"""Copy the unique files found by find_unbacked.py (not eval2, not download caches) into one folder for upload. Refuses if any file contains a token. Never prints a token."""
import json, re, shutil, sqlite3
from pathlib import Path
S = Path("/tmp/rest"); shutil.rmtree(S, ignore_errors=True); W = Path("/workspace"); n = 0; seen = set()
E2 = {m[2] for m in json.load(open("/tmp/unbacked.json")) if m[0].startswith("/workspace/qira-run/eval2/")}
for p, size, h, _ in json.load(open("/tmp/unbacked.json")):
    if "/__manager/cache/" in p or h in E2 or h in seen: continue
    seen.add(h); d = S / Path(p).relative_to(W); d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, d); n += 1; print(size, p) if size > 0 and "sheet_parts" not in p else None
db = W / "acfs-env/ai-toolkit/aitk_db.db"
if db.exists(): t = S / "acfs-env/ai-toolkit/aitk_db.db"; t.parent.mkdir(parents=True, exist_ok=True); a, b = sqlite3.connect(db), sqlite3.connect(t); a.backup(b); b.close(); n += 1
auth = (W / ".qira_aitk_auth").read_bytes().strip(); bad = [str(f.relative_to(S)) for f in S.rglob("*") if f.is_file() and f.stat().st_size < 50e6 and (re.search(rb"hf_[A-Za-z0-9]{30,}", f.read_bytes()) or auth in f.read_bytes())]
print("STAGED", n, "SECRET_HITS", bad)
raise SystemExit(bool(bad))

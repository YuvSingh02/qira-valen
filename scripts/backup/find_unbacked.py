#!/usr/bin/env python3
"""Read-only: hash every working file on the box and list those whose content is not in the Qira HF repo (compares LFS sha256 or git blob sha1)."""
import hashlib, json, os, sys
from collections import Counter
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi
R = "yuvraj1205/qira-valen-private"; i = HfApi().repo_info(R, files_metadata=True); print("REPO_PRIVATE", i.private, "files", len(i.siblings))
have = {s.lfs.sha256 for s in i.siblings if s.lfs} | {s.blob_id for s in i.siblings}
C = Path("/workspace/acfs-env/ComfyUI"); roots = [Path(p) for p in ("/workspace/qira-run", "/workspace/qira-logs", "/workspace/acfs-env/ai-toolkit/output")] + [C / "output", C / "input", C / "user", C / "models/loras/qira"]
miss, n, seen = [], 0, set()
for r in roots:
    for p in sorted(r.rglob("*")) if r.exists() else []:
        if not p.is_file() or p.is_symlink(): continue
        n += 1; a, b = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % p.stat().st_size)
        with open(p, "rb") as f:
            for c in iter(lambda: f.read(1 << 22), b""): a.update(c); b.update(c)
        h = a.hexdigest()
        if h not in have and b.hexdigest() not in have: miss.append((str(p), p.stat().st_size, h, h in seen)); seen.add(h)
json.dump(miss, open("/tmp/unbacked.json", "w"), indent=0); print("CHECKED", n, "NOT_IN_REPO", len(miss), "unique", len(seen), "MB", round(sum(m[1] for m in miss if not m[3]) / 1e6, 1))
k = Counter(); z = Counter()
for p, s, *_ in miss: q = p.replace("/workspace/", "").replace("acfs-env/", "").split("/"); d = "/".join(q[:-1][:4]); k[d] += 1; z[d] += s
for d, c in k.most_common(45): print(c, round(z[d] / 1e6, 1), "MB", d)

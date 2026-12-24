#!/usr/bin/env python3
"""Read-only: is every non-reproducible file on this box in the private Qira HF repo or on GitHub, by content?
HF: LFS sha256, or git blob id for small files, at the current remote revision. Writes only its own report."""
import collections, hashlib, json, os, subprocess, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi
W = Path("/workspace"); C = W / "acfs-env/ComfyUI"; api = HfApi(); info = api.repo_info("yuvraj1205/qira-valen-private", files_metadata=True)
hf256 = {s.lfs.sha256 for s in info.siblings if s.lfs}; hfblob = {s.blob_id for s in info.siblings}
git = lambda d, *a: subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True).stdout
ghblob = {l.split()[2] for l in git(W / "qira-valen", "ls-tree", "-r", "origin/main").splitlines()} | {l.split()[2] for l in git(W / "acfs", "ls-tree", "-r", "HEAD").splitlines()}
def ids(p):
    b = p.read_bytes(); return hashlib.sha256(b).hexdigest(), hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
SKIP = {".git", "__pycache__", "node_modules", ".cache"}
def walk(d):
    for r, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            p = Path(r) / f
            if p.is_file() and not p.is_symlink(): yield p
print("PRIVATE", info.private, "| HF files", len(info.siblings), "| uptime", subprocess.run(["uptime", "-p"], capture_output=True, text=True).stdout.strip())
groups = [W / "qira-run", W / "qira-logs", W / "qira-valen", W / "acfs", C / "input", C / "output", C / "user", C / "temp", W / "ComfyUI/output", W / "ComfyUI/input"]
rep = {}; pix = None
for g in groups:
    if not g.exists(): print("ABSENT", g); continue
    t = collections.Counter(); miss = []
    for p in walk(g):
        s, b = ids(p); k = "hf" if s in hf256 or b in hfblob else "github" if b in ghblob else "MISSING"; t[k] += 1
        if k == "MISSING": miss.append((str(p), p.stat().st_size))
    rep[str(g)] = {"count": dict(t), "missing": miss}; print(g, dict(t))
    for m in miss[:14]: print("   -", m[0].replace(str(g) + "/", ""), m[1])
    if len(miss) > 14: print("   ... +", len(miss) - 14)
local = {hashlib.sha256(p.read_bytes()).hexdigest() for p in walk(W / "qira-run")} | set(); lb = {ids(p)[1] for p in walk(W / "qira-run")}
nol = [s.rfilename for s in info.siblings if not ((s.lfs and s.lfs.sha256 in local) or s.blob_id in lb)]
print("HF files with no local copy:", len(nol), nol[:8])
print("qira-valen unpushed:", repr(git(W / "qira-valen", "log", "--oneline", "origin/main..HEAD")), "changes:", repr(git(W / "qira-valen", "status", "--short")))
known = {"qira-run", "qira-logs", "qira-valen", "acfs", "acfs-env", "pw-venv", "ComfyUI"}
print("other /workspace entries:", [x.name for x in W.iterdir() if x.name not in known])
new = subprocess.run("find / -xdev -newermt '2026-12-24 16:45' -type f \\( -name '*.png' -o -name '*.jpg' -o -name '*.safetensors' -o -name '*.webp' \\) -not -path '/proc/*' -not -path '/workspace/*' 2>/dev/null | head", shell=True, capture_output=True, text=True).stdout
print("images/weights made elsewhere:", new.split())
Path("/tmp/qira_audit.json").write_text(json.dumps(rep, indent=1)); print("AUDIT_DONE")

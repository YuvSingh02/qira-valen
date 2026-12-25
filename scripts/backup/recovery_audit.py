#!/usr/bin/env python3
"""Read-only recovery audit by content. Hashes every file on this machine that is not part of the base image, a virtual environment or a package cache, and looks for the same content in
(1) every Hugging Face repo of this account, at the current remote revision, (2) commits already on GitHub. Models are listed separately with sha256. Writes only qira_v2/audit/recovery/*.json"""
import collections, hashlib, json, os, re, subprocess, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi
W = Path("/workspace"); O = W / "qira_v2/audit/recovery"; O.mkdir(parents=True, exist_ok=True); api = HfApi(); me = api.whoami()["name"]; sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
R = {}; hf256, hfblob = {}, {}
for kind in ("model", "dataset", "space"):
    for r in (api.list_models(author=me) if kind == "model" else api.list_datasets(author=me) if kind == "dataset" else api.list_spaces(author=me)):
        i = api.repo_info(r.id, repo_type=kind, files_metadata=True); R[f"{kind}:{r.id}"] = dict(private=i.private, files=len(i.siblings), sha=i.sha)
        for s in i.siblings:
            if s.lfs: hf256.setdefault(s.lfs.sha256, f"{r.id}/{s.rfilename}")
            hfblob.setdefault(s.blob_id, f"{r.id}/{s.rfilename}")
print("HF", R, flush=True); gh = set(); G = {}
for d in sorted({p.parent for p in W.glob("*/.git")}):
    subprocess.run(["git", "-C", str(d), "fetch", "-q", "--all"], capture_output=True); refs = [x for x in sh("git", "-C", str(d), "for-each-ref", "--format=%(refname)", "refs/remotes").split() if not x.endswith("HEAD")]
    for x in refs: gh |= {l.split()[2] for l in sh("git", "-C", str(d), "ls-tree", "-r", x).splitlines()}
    G[d.name] = dict(origin=re.sub(r"//[^/@]*@", "//", sh("git", "-C", str(d), "remote", "get-url", "origin").strip()), head=sh("git", "-C", str(d), "rev-parse", "HEAD").strip(), unpushed=len(sh("git", "-C", str(d), "log", "--oneline", "HEAD", "--not", "--remotes").splitlines()), changes=sh("git", "-C", str(d), "status", "--short").splitlines()[:20], remote_branches=len(refs))
print("GIT", json.dumps(G), flush=True)
SKIPD = {".git", "__pycache__", "node_modules", "site-packages", ".cache", "venv", ".venv", "pw-venv"}; T = collections.defaultdict(collections.Counter); MISS, MODELS = [], []
C = W / "acfs-env/ComfyUI"
def files(top):
    for r, ds, fs in os.walk(top):
        ds[:] = [x for x in ds if x not in SKIPD and not (Path(r) / x == W / "ComfyUI")]
        for f in fs:
            p = Path(r) / f
            if p.is_file() and not p.is_symlink(): yield p
def h(p):
    a, b = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % p.stat().st_size)
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 23), b""): a.update(c); b.update(c)
    return a.hexdigest(), b.hexdigest()
pinned = set()
for d in [C, *[x for x in (C / "custom_nodes").glob("*") if (x / ".git").exists()]]: pinned |= {l.split()[2] for l in sh("git", "-C", str(d), "ls-tree", "-r", "HEAD").splitlines()}
tops = [W] + [p for p in (Path("/root"), Path("/home"), Path("/tmp"), Path("/opt")) if p.exists()]
for top in tops:
    for p in files(top):
        if O in p.parents: continue
        if top != W and (p.stat().st_mtime < 1766620800 or p.suffix.lower() not in {".png", ".jpg", ".webp", ".safetensors", ".json", ".py", ".sh", ".txt", ".yaml", ".md", ".pt"}) : continue
        a, b = h(p); k = "hf" if a in hf256 or b in hfblob else "github" if b in gh else "public code" if b in pinned else "ONLY HERE"; g = "/".join(p.parts[:4]) if top == W else str(top)
        if "models" in p.parts and p.stat().st_size > 5_000_000: MODELS.append(dict(path=str(p.relative_to(W)) if top == W else str(p), bytes=p.stat().st_size, sha256=a, where=hf256.get(a, "public or unknown"))); T["MODELS"][k] += 1; continue
        T[g][k] += 1
        if k == "ONLY HERE": MISS.append(dict(path=str(p), bytes=p.stat().st_size, sha256=a, dir=g))
for g, c in sorted(T.items()): print(g, dict(c))
(O / "recovery_audit.json").write_text(json.dumps(dict(hf=R, git=G, totals={k: dict(v) for k, v in T.items()}, only_here=MISS, models=MODELS), indent=1)); print("RECOVERY_AUDIT", "checked", sum(sum(c.values()) for c in T.values()), "| only here", len(MISS), sum(m["bytes"] for m in MISS), "bytes")

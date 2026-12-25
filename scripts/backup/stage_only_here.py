#!/usr/bin/env python3
"""Copies (never moves) every project file recovery_audit.py found ONLY on this instance into qira_v2/audit/instance_67897633, plus an environment record.
Left out on purpose: public models, Python itself, ComfyUI Manager's public lists, Hugging Face's own cache, the Vast.ai base image. Text that looks like it holds a login is skipped and named."""
import hashlib, json, re, shutil, subprocess
from pathlib import Path
W = Path("/workspace"); O = W / "qira_v2/audit/instance_67897633"; A = json.load(open(W / "qira_v2/audit/recovery/recovery_audit.json")); assert not O.exists(), "already staged"
SKIP = re.compile(r"^/(opt|root/\.|tmp)|^/workspace/(\.hf_home|acfs-env/(python|uv-venv))|/__manager/cache/|/models/LLM/|/wildcards/|your_styles|__pycache__"); SEC = re.compile(rb"hf_[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|[?&]token=\w{8,}|Bearer [\w.-]{12,}|sk-[A-Za-z0-9_-]{20,}")
seen, M, bad = {}, [], []
for m in A["only_here"]:
    p = Path(m["path"])
    if SKIP.search(str(p)): continue
    b = p.read_bytes(); s = hashlib.sha256(b).hexdigest()
    if p.suffix not in {".png", ".jpg", ".webp", ".safetensors"} and SEC.search(b): bad.append(str(p)); continue
    if s not in seen: d = O / "files" / str(p).lstrip("/"); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, d); seen[s] = str(d.relative_to(O))
    M.append(dict(original=str(p), sha256=s, bytes=len(b), stored=seen[s]))
E = O / "environment"; E.mkdir(parents=True); run = lambda n, *c: (E / n).write_text(subprocess.run(c, capture_output=True, text=True).stdout)
C = W / "acfs-env/ComfyUI"; run("comfyui_pip_freeze.txt", str(C / "venv/bin/python"), "-m", "pip", "freeze"); run("main_pip_freeze.txt", "/venv/main/bin/python3", "-m", "pip", "freeze"); run("gpu.txt", "nvidia-smi"); run("os.txt", "sh", "-c", "uname -a; cat /etc/os-release; python3 --version; git --version")
(E / "code_commits.tsv").write_text("".join(f"{d.name}\t{subprocess.run(['git', '-C', str(d), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()}\t{subprocess.run(['git', '-C', str(d), 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout.strip()}\t{subprocess.run(['git', '-C', str(d), 'status', '--short', '-uno'], capture_output=True, text=True).stdout.strip()[:200]!r}\n" for d in [C, *sorted((C / "custom_nodes").iterdir())] if (d / ".git").exists()))
(E / "models.json").write_text(json.dumps(A["models"], indent=1)); (O / "index.json").write_text(json.dumps(dict(files=M, skipped_possible_login=bad), indent=1))
F = [p for p in sorted(O.rglob("*")) if p.is_file()]; (O / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(O)}\n" for p in F))
print("STAGED", len(M), "originals,", len(seen), "unique,", sum(p.stat().st_size for p in F) // 1000000, "MB | skipped, possible login:", bad)

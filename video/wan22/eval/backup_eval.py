#!/usr/bin/env python3
"""Copy the checkpoint test to the private Hugging Face repo and compare every hash with the remote record."""
import hashlib, shutil
from pathlib import Path
from huggingface_hub import HfApi
a = HfApi(); r = "yuvraj1205/qira-valen-private"; assert a.repo_info(r).private; L = Path("/workspace/wan_eval"); B = "qira_v2/video/wan22/pilot01_eval"
(L / "logs").mkdir(exist_ok=True)
for n in ("wan_stills.log", "wan_videos.log", "wan_weights.log", "wan_measure.log", "wan_eval_server.log"): shutil.copy(Path("/workspace") / n, L / "logs" / n)
shutil.copy("/workspace/qira-valen/video/wan22/2026-12-30_pilot01_checkpoint_test.md", L / "REPORT.md")
ig = ("user/", "temp/", "input/"); P = [p for p in sorted(L.rglob("*")) if p.is_file() and ".cache" not in p.parts and not str(p.relative_to(L)).startswith(ig)]
a.upload_folder(repo_id=r, folder_path=L, path_in_repo=B, ignore_patterns=[f"{x}**" for x in ig], commit_message="WAN pilot 01: test of steps 750 and 1000")
i = a.repo_info(r, files_metadata=True); S = {s.rfilename: s for s in i.siblings}; bad = []
for p in P:
    s = S.get(f"{B}/{p.relative_to(L)}"); d = p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest() != s.lfs.sha256 if s.lfs else hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest() != s.blob_id): bad.append(p.name)
print("EVAL_BACKUP", len(P), "files bad", bad, "private", i.private)

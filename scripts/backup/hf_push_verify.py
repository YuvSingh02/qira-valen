#!/usr/bin/env python3
"""Upload folders to the PRIVATE Qira HF repo, re-download everything and compare sha256. Adapted from the F05 project.
Usage: hf_push_verify.py LOCAL_DIR:REMOTE_PREFIX [...]   (login: `hf auth login` or HF_TOKEN, never on the command line)"""
import hashlib, os, pathlib, sys, tempfile
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download
REPO = "yuvraj1205/qira-valen-private"; api = HfApi()
api.create_repo(REPO, repo_type="model", private=True, exist_ok=True)
assert api.repo_info(REPO, repo_type="model").private, "repo is NOT private: refusing to upload"
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); want = {}
for arg in sys.argv[1:]:
    loc, rem = arg.split(":", 1); api.upload_folder(repo_id=REPO, folder_path=loc, path_in_repo=rem, commit_message=f"backup {rem}")
    for p in pathlib.Path(loc).rglob("*"):
        if p.is_file() and ".cache" not in p.parts: want[f"{rem}/{p.relative_to(loc).as_posix()}"] = sha(p)
with tempfile.TemporaryDirectory() as t: bad = [r for r, s in sorted(want.items()) if sha(hf_hub_download(REPO, r, local_dir=t)) != s]
print("HF_BAD" if bad else "HF_OK", len(want) - len(bad), "verified", bad); sys.exit(bool(bad))

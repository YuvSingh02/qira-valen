#!/usr/bin/env python3
"""backup.py : copy every WAN checkpoint to the private Hugging Face repo as soon as it is complete, then the rest (optimizer, config, samples, logs) when training ends, and compare every hash with the remote record. Only writes under qira_v2/video/wan22/pilot01."""
import hashlib, subprocess, time
from pathlib import Path
from huggingface_hub import HfApi
R = "yuvraj1205/qira-valen-private"; B = "qira_v2/video/wan22/pilot01"; W = Path("/workspace/qira-wan"); O = W / "output/qira_v2_wan22_pilot01"; X = [W / "pilot01.log", Path("/workspace/wan_gpu.csv"), Path("/workspace/qira-valen/video/wan22/train.yaml"), Path("/workspace/qira-valen/video/wan22/launch.sh"), Path("/workspace/qira-valen/video/wan22/run_wan.py"), Path("/workspace/qira-wan_attempt0/attempt0_out_of_memory.log"), Path("/workspace/qira-wan_attempt1/attempt1_text_encoder.log")]
a = HfApi(); assert a.repo_info(R).private, "repo must be private"; done = set(); size = {}
alive = lambda: subprocess.run(["pgrep", "-f", "run_wan.py .*train.yaml"], capture_output=True).returncode == 0
def put(p, to):
    for n in range(5):
        try: return a.upload_file(path_or_fileobj=str(p), path_in_repo=f"{B}/{to}", repo_id=R, commit_message=f"WAN pilot 01: {to}")
        except Exception as e: print("RETRY", to, str(e)[:120], flush=True); time.sleep(20)
    raise SystemExit(f"UPLOAD_FAILED {to}")
while True:
    on = alive()
    for p in sorted(O.glob("*.safetensors")):
        s = p.stat().st_size
        if p.name not in done and (size.get(p.name) == s or not on): put(p, p.name); done.add(p.name); print("SAVED", p.name, s, time.strftime("%T", time.gmtime()), flush=True)
        size[p.name] = s
    if not on: break
    time.sleep(20)
F = {str(p.relative_to(O)): p for p in O.rglob("*") if p.is_file() and ".cache" not in p.parts} | {f"run/{p.name}": p for p in X}
for k, p in F.items():
    if p.name not in done: put(p, k)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
(W / "SHA256SUMS").write_text("".join(f"{sha(p)}  {k}\n" for k, p in sorted(F.items()))); put(W / "SHA256SUMS", "SHA256SUMS"); F["SHA256SUMS"] = W / "SHA256SUMS"
i = a.repo_info(R, files_metadata=True); S = {s.rfilename: s for s in i.siblings}; bad = []
for k, p in F.items():
    s = S.get(f"{B}/{k}"); d = p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest() != s.lfs.sha256 if s.lfs else hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest() != s.blob_id): bad.append(k)
print("WAN_BACKUP", len(F), "files bad", bad, "private", i.private, flush=True)

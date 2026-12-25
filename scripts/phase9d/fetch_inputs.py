#!/usr/bin/env python3
"""Phase 9D recreation with Qira: fetch ONLY the inputs that are needed, each one sha256-checked.
Refuses to run if either Hugging Face repo is not private. Nothing is uploaded. Ends with P9DQ_FETCH_OK."""
import hashlib, json, os, re, shutil, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download
Q, F = "yuvraj1205/qira-valen-private", "yuvraj1205/ai-character-film-studio-private"
D = Path("/workspace/p9dq/inputs"); T = Path("/workspace/p9dq/dl"); D.mkdir(parents=True, exist_ok=True); api = HfApi()
for r in (Q, F): assert api.repo_info(r).private, f"{r} is NOT private: stop"
print("PRIVATE_OK both repos")
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); rec = []
def get(repo, path, dst, want=None, revision=None):
    info = api.get_paths_info(repo, [path], revision=revision, expand=True)[0]; lfs = info.lfs.sha256 if info.lfs else None
    src = hf_hub_download(repo, path, revision=revision, local_dir=T / repo.split("/")[1]); dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst); s = sha(dst); b = dst.read_bytes(); blob = None if lfs else hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest() == info.blob_id   # small files: git content hash
    ok = dst.stat().st_size == info.size and (want is None or s == want) and (lfs is None or s == lfs) and blob is not False and bool(want or lfs or blob)
    rec.append(dict(repo=repo, path=path, sha256=s, checked_against=[k for k, v in (("recorded", want), ("hf_lfs", lfs), ("hf_git_blob", blob)) if v], ok=ok)); print("OK " if ok else "BAD", s[:16], path); return dst
qf, ff = api.list_repo_files(Q), api.list_repo_files(F)
for st in (1000, 1250, 1500):                                     # character LoRAs only, never the optimizer states
    p = f"training/Q1r4V4l3n_krea2_v1/step_{st:04d}/"; name = f"Q1r4V4l3n_krea2_v1_{st:09d}.safetensors"; hit = [x for x in qf if x.startswith(p) and x.endswith(name)]; assert len(hit) == 1, (st, hit)
    sums = Path(hf_hub_download(Q, p + "SHA256SUMS", local_dir=T / "q")).read_text(); want = next(l.split()[0] for l in sums.splitlines() if l.strip().endswith(name)); get(Q, hit[0], D / "loras/qira" / name, want)
m = json.load(open("/workspace/qira-valen/configs/master.json"))["master"]; get(Q, m["file"], D / "master_QIRA_C5_final.png", m["sha256"])
j = {f["file"]: f for f in json.load(open("/workspace/acfs/benchmarks/phase7c/downloads.json"))["files"]}
get(F, "models/pose_controlnet/krea2_turbo_openpose_controlnet.safetensors", D / "loras/krea/pose/krea2_turbo_openpose_controlnet.safetensors", j["krea2_turbo_openpose_controlnet.safetensors"]["sha256"])
get(F, "models/pose_controlnet/krea2_controlnet_pose.json", D / "krea2_controlnet_pose.json", j["krea2_controlnet_pose.json"]["sha256"])
er = "reverentelusarca/elusarcas-krea2-smartphone-photography-lora"; full = next(c.commit_id for c in api.list_repo_commits(er) if c.commit_id.startswith("de7c66a2f0"))
get(er, "krea-smartphone-photo-slider.safetensors", D / "loras/krea/style/krea-smartphone-photo-slider.safetensors", "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce", full)
P = "eval/phase9d_13_reference_shots/"
pj = [x for x in ff if x.startswith(P) and x.endswith("poses_r512.json")]; poses = {}
if pj: poses = {p["ref"]: p["sha256"] for p in json.load(open(hf_hub_download(F, pj[0], local_dir=T / "f")))}
for r in ("03", "04", "05", "06", "08", "09", "11", "12"):
    hit = [x for x in ff if re.fullmatch(re.escape(P) + rf"evidence/pose_private/pose_r512_ref{r}_\d+x\d+\.png", x)]; assert len(hit) == 1, (r, hit); get(F, hit[0], D / f"skeletons/p9d_pose_r512_ref{r}.png", poses.get(r))
for r in range(1, 14):
    hit = [x for x in ff if re.fullmatch(rf"eval/phase9b_reference_shots/private_owner_inputs/references/ref{r:02d}\.(jpg|webp|png)", x)]; assert len(hit) == 1, (r, hit); get(F, hit[0], D / "references" / Path(hit[0]).name)
sent = [x for x in ff if x.startswith(P) and "/sent/" in x and x.endswith(".json")]; print("proven sent jobs:", len(sent))
for x in sent: d = D / "proven_sent" / Path(x).name; d.parent.mkdir(exist_ok=True); shutil.copyfile(hf_hub_download(F, x, local_dir=T / "f"), d)
bad = [r for r in rec if not r["ok"]]; json.dump(rec, open("/workspace/p9dq/fetch.json", "w"), indent=1)
print("P9DQ_FETCH_OK" if not bad and len(sent) == 13 else f"P9DQ_FETCH_BAD {len(bad)} sent {len(sent)}", len(rec)); sys.exit(bool(bad) or len(sent) != 13)

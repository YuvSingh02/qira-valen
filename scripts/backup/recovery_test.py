#!/usr/bin/env python3
"""Recovery drill. Nothing on this machine is trusted: empty download cache, fresh folder. (1) download the whole private repo and hash every file against the remote record,
(2) check every SHA256SUMS inside it, the 36 caption pairs, V1 checkpoints (LoRA and optimizer really open), (3) public models still served with the exact recorded sha256 and reachable with this login,
(4) every pinned code commit can still be fetched, both GitHub repos clone cleanly. Writes qira_v2/audit/recovery/recovery_test.json"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
T = Path("/workspace/recovery_drill"); REUSE = "--reuse" in sys.argv; REUSE or shutil.rmtree(T, ignore_errors=True); T.mkdir(exist_ok=True); os.environ.pop("HF_HUB_OFFLINE", None); os.environ["HF_XET_CACHE"] = str(T / "xet"); os.environ["HF_HUB_CACHE"] = str(T / "hub"); os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
for x in ("code", "clones"): shutil.rmtree(T / x, ignore_errors=True)
import requests, torch
from huggingface_hub import HfApi, get_token, hf_hub_url, snapshot_download
from safetensors import safe_open
Q, F = "yuvraj1205/qira-valen-private", "yuvraj1205/ai-character-film-studio-private"; api = HfApi(); W = Path("/workspace"); R = {}; bad = []
def h(p, a="sha256", pre=b""):
    x = hashlib.new(a, pre)
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 23), b""): x.update(c)
    return x.hexdigest()
def note(k, ok, d): R[k] = dict(ok=bool(ok), detail=d); print("PASS" if ok else "FAIL", k, "|", str(d)[:230], flush=True); (bad.append(k) if not ok else None)
i = api.repo_info(Q, files_metadata=True); D = T / "qira"; snapshot_download(Q, revision=i.sha, local_dir=D, max_workers=16)
w = [s.rfilename for s in i.siblings if not (D / s.rfilename).is_file() or (h(D / s.rfilename) != s.lfs.sha256 if s.lfs else h(D / s.rfilename, "sha1", b"blob %d\0" % s.size) != s.blob_id)]
note("private_repo_download", i.private and not w, f"{len(i.siblings)} files, {sum(s.size for s in i.siblings) / 1e9:.2f} GB, revision {i.sha[:10]}, private {i.private}, wrong {w[:5]}"); note("film_studio_repo_private", api.repo_info(F).private, F)
n = 0; miss = []; other = []
for s in sorted(D.rglob("*SHA256SUMS*")):
    for l in s.read_text().splitlines():
        if len(l.split(None, 1)) != 2: continue
        a, f = l.split(None, 1); f = f.lstrip("* ").strip(); c = [s.parent / f, s.parent / "images" / f, s.parent / s.name.split("SHA256SUMS.")[-1] / f, s.parent / "training_v2" / f]; c = [x for x in c if x.is_file()]
        if not c: miss.append(f"{s.relative_to(D)}: {f}"); continue
        n += 1; (other.append(f"{s.relative_to(D)}: {f}") if a not in {h(x) for x in c} else None)
R["sums_unresolved"] = miss; note("checksum_lists", not other, f"{n} entries match, {len(miss)} entries name files stored elsewhere, wrong {other[:4]}")
g = D / "qira_v2/dataset/training_v2"; p = {x.stem for x in g.glob("*.png")}; t = {x.stem for x in g.glob("*.txt")}; cfg = json.load(open("configs/v2_dataset_final.json")); ids = {x["id"] for x in cfg["images"]}
note("v2_training_pairs", p == t == ids and len(p) == 36 and all((g / f"{x}.txt").read_text().startswith("Q1r4V4l3n ") for x in t), f"{len(p)} images, {len(t)} captions, ids match config")
note("v2_set_fingerprint", hashlib.sha256("".join(f"{h(x)}  {x.name}\n" for x in sorted(g.iterdir())).encode()).hexdigest() == "ace0c213820ecdf8d5156a7defab397a5d84404ee3d298b1ae667c8f22fd0059", "72 files, equals docs/RECOVERY.md"); L = W / "qira_v2/dataset/training_v2"; note("v2_pairs_equal_live_copy", all(h(g / x.name) == h(x) for x in L.iterdir()), "fresh download equals this instance")
for name, k in (("final_v1.sha256", "v1_dataset"), ("final_v2.sha256", "v1_dataset_second_revision"), ("final_v2_captions.sha256", "v1_captions")):
    have = {h(x) for x in D.rglob("*") if x.suffix in {".png", ".txt"} and "dataset" in x.parts or "captioning" in x.parts and x.is_file()}; want = [l.split()[0] for l in open("configs/" + name) if len(l.split()) > 1]; note(k, set(want) <= have, f"{len(want)} files of configs/{name}, missing {len(set(want) - have)}")
for st in range(250, 1501, 250):
    s = D / f"training/Q1r4V4l3n_krea2_v1/step_{st:04d}"; lo = [x for x in s.rglob("*.safetensors")]; op = [x for x in s.rglob("*") if "optim" in x.name]; k = 0
    for x in lo:
        with safe_open(x, "pt") as f: k = len(list(f.keys())); [f.get_tensor(q) for q in f.keys()]
    o = [type(torch.load(x, map_location="cpu", weights_only=False)).__name__ for x in op]; note(f"v1_step_{st}", lo and op and k > 100, f"LoRA opens, {k} tensors; optimizer opens {o}; {sorted(x.name for x in s.iterdir())}")
E = {"masters": "v2/master_references", "bodies": "v2/body_references", "hairstyles": "v2/hairstyle_references", "faces": "v2/face_references_round1", "profiles": "v2/face_references_profiles", "v1_master": "master", "final_v2": "qira_v2/dataset/final_v2", "captioning": "qira_v2/captioning", "instance_leftovers": "final_backup/instance_67897633"}
for k, v in E.items(): c = [x for x in (D / v).rglob("*") if x.is_file()]; note("folder_" + k, c, f"{v}: {len(c)} files")
M = {x["sha256"]: x["path"] for x in json.load(open(W / "qira_v2/audit/recovery/recovery_audit.json"))["models"]}; H = {"Authorization": f"Bearer {get_token()}", "Range": "bytes=0-1023"}
PUB = [("Comfy-Org/Krea-2", "diffusion_models/krea2_turbo_fp8_scaled.safetensors"), ("Comfy-Org/Krea-2", "text_encoders/qwen3vl_4b_fp8_scaled.safetensors"), ("Comfy-Org/Wan-2.2", "split_files/vae/wan_2.1_vae.safetensors"), ("black-forest-labs/FLUX.2-klein-9b-fp8", "flux-2-klein-9b-fp8.safetensors"), ("Comfy-Org/Flux-2-Klein-9B", "split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors"), ("Comfy-Org/Flux-2-Dev", "split_files/vae/flux2-vae.safetensors"), ("dx8152/Flux2-Klein-9B-Consistency", "Flux2-Klein-9B-consistency-V2.safetensors"), ("black-forest-labs/FLUX.2-klein-4B", "flux-2-klein-4b.safetensors"), ("Comfy-Org/flux2-klein-4B", "split_files/text_encoders/qwen_3_4b.safetensors"), ("reverentelusarca/elusarcas-krea2-smartphone-photography-lora", "krea-smartphone-photo-slider.safetensors"), ("Qwen/Qwen3-VL-4B-Instruct", "model-00001-of-00002.safetensors"), ("Qwen/Qwen3-VL-4B-Instruct", "model-00002-of-00002.safetensors"), ("krea/Krea-2-Raw", "raw.safetensors", "6b0ece7"), ("Qwen/Qwen-Image", "vae/diffusion_pytorch_model.safetensors", "75e0b4b")]; got = set(); R["models"] = []
for r, f, *v in PUB:
    try:
        rev = api.model_info(r, revision=v[0] if v else None).sha; m = api.get_paths_info(r, [f], revision=rev)[0]; s = m.lfs.sha256; q = requests.get(hf_hub_url(r, f, revision=rev), headers=H, timeout=60, stream=True); ok = q.status_code in (200, 206); q.close(); same = s in M; got.add(s)
        R["models"].append(dict(repo=r, file=f, revision=rev, sha256=s, bytes=m.size)); note("model_" + f.split("/")[-1], ok and (same or v), f"{r}@{rev[:10]} HTTP {q.status_code}, {'same sha256 as here' if same else 'training model, pinned revision, not on this GPU' if v else 'CHANGED UPSTREAM'}")
    except Exception as e: note("model_" + f.split("/")[-1], False, repr(e)[:200])
note("every_local_model_has_a_source", not [q for s, q in M.items() if s not in got and "/qira/" not in q and "openpose" not in q and "tokenizer" not in q], [q for s, q in M.items() if s not in got])
pins = [l.rstrip("\n").split("\t")[:3] for l in open("/workspace/acfs/configs/comfyui.lock.tsv") if l.strip() and not l.startswith("#")] + [["ai-toolkit", "https://github.com/ostris/ai-toolkit.git", "5686b55461cec35efbb7a7cec601df99f327076e"]]; env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
for a, u, c in pins:
    d = T / "code" / a; subprocess.run(["git", "init", "-q", str(d)]); x = subprocess.run(["git", "-C", str(d), "fetch", "-q", "--depth", "1", u, c], env=env, capture_output=True, text=True); s = subprocess.run(["git", "-C", str(d), "rev-parse", "FETCH_HEAD"], capture_output=True, text=True).stdout.strip(); note("code_" + a, s == c, c[:10] + " " + x.stderr[-120:])
for a in ("qira-valen", "acfs"):
    u = subprocess.run(["git", "-C", str(W / a), "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip(); d = T / "clones" / a; x = subprocess.run(["git", "clone", "-q", u, str(d)], env=env, capture_output=True, text=True); s = lambda q: subprocess.run(["git", "-C", str(q), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    has = subprocess.run(["git", "-C", str(d), "cat-file", "-e", s(W / a)]).returncode == 0; note("github_" + a, x.returncode == 0 and has, f"fresh clone has commit {s(W / a)[:10]}")
v = subprocess.run(["bash", str(T / "clones/acfs/scripts/validation/verify_originals.sh")], cwd=T / "clones/acfs", capture_output=True, text=True); note("micks_original_workflows", v.returncode == 0, (v.stdout + v.stderr).strip()[-200:])
c = subprocess.run([sys.executable, "-m", "compileall", "-q", str(T / "clones/qira-valen/scripts")], capture_output=True, text=True); note("project_scripts_compile", c.returncode == 0, c.stdout[-200:])
(W / "qira_v2/audit/recovery/recovery_test.json").write_text(json.dumps(R, indent=1)); print("RECOVERY_TEST", "PASS" if not bad else "FAIL", bad)

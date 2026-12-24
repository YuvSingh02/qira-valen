#!/usr/bin/env python3
"""usage: run_soft_jobs.py configs/soft_setN.json. Same method as run_soft_set.py, several jobs of 6.
Changed against the exact batch 1 job: STYLE empty, 7 prompt texts, and an own unused seed for each of the 6 images (never on the reference)."""
import copy, hashlib, itertools, json, shutil, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
cfg = json.load(open(sys.argv[1])); R = Path("/workspace/qira-run/dataset"); O = R / cfg["name"]; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; b1 = R / "batch1/images"
for d in ("images", "faces", "panels"): (O / d).mkdir(parents=True, exist_ok=True)
assert not list((O / "images").glob("*.png")), "already generated"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
st = json.load(open("configs/dataset_status.json"))["pass"]; PASS = []
for x in st: m = list(R.glob(x["file"])); assert len(m) == 1, (x, m); PASS += m
G = [p for d in R.iterdir() if d != O for p in (d / "images").glob("*.png")]; guard = {str(p): sha(p) for p in G}; assert all(str(p) in guard for p in PASS)
used = set()
for d in [x.name for x in R.iterdir() if x.is_dir() and x != O]: used |= {x for x in __import__("re").findall(r'"(?:noise_)?seed": (\d+)', "".join(q.read_text() for q in (R / d).rglob("*.json")))}
want_seeds = [s["seed"] for j in cfg["jobs"] for s in j["shots"]]; assert len(set(want_seeds)) == len(want_seeds) and not {str(x) for x in want_seeds} & used, "seed already used"
S = json.load(open(R / "batch1/run/prompt_sent_by_editor.json"))["prompt"]; info = P.get(B + "/object_info"); res, jobs = [], []
allsaves = {v["inputs"]["images"][0].split(":")[0]: k for k, v in S.items() if v["class_type"] == "SaveImage"}
ref_text = next(t for t in json.load(open("configs/closeup_diagnostic.json"))["tests"] if t["id"] == "D4")["set"]["2772"]["string"]
def noise(g, i): x = [k for k, v in g.items() if k.startswith(i + ":") and v["class_type"] == "RandomNoise"]; assert len(x) == 1, (i, x); return x[0]
for job in cfg["jobs"]:
    name = {s["pass"]: s["id"] for s in job["shots"]}; assert 1 <= len(name) == len(job["shots"]) <= 6; name["2651"] = "REF"; saves = {i: allsaves[i] for i in name}; keep, todo = set(), list(saves.values())
    while todo:
        k = todo.pop()
        if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
    base = {k: S[k] for k in keep}; p = copy.deepcopy(base); want = {("547", "string")}; p["547"]["inputs"]["string"] = cfg["style"]
    def text_node(i):
        j = next(v["inputs"]["text"][0] for k, v in base.items() if k.startswith(i + ":") and v["class_type"] == "CLIPTextEncode")
        s = [v[0] for a, v in base[j]["inputs"].items() if a.startswith("string_") and isinstance(v, list) and v[0] not in ("547", "549")]; assert len(s) == 1, (i, s); return s[0]
    new = {s["pass"]: s["prompt"] for s in job["shots"]}; new["2651"] = ref_text
    for i, t in new.items(): n = text_node(i); p[n]["inputs"]["string"] = t; want.add((n, "string"))
    for s in job["shots"]: n = noise(p, s["pass"]); assert isinstance(p[n]["inputs"]["noise_seed"], int); p[n]["inputs"]["noise_seed"] = s["seed"]; want.add((n, "noise_seed"))
    t0 = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]; e = h["prompt"][2]; jobs.append(e)
    d = {(n, i) for n in e for i in e[n]["inputs"] if e[n]["inputs"][i] != base[n]["inputs"][i]}; assert set(e) == set(base) and d == want, d ^ want
    print("PROOF", len(e), "nodes,", len(d), "intended changes only,", round(time.time() - t0), "s", flush=True)
    for i, k in saves.items():
        n = name[i]
        if n == "REF" and not h["outputs"].get(k): print("reference: cached from the previous job"); continue
        im = h["outputs"][k]["images"][0]; src = C / "output" / im["subfolder"] / im["filename"]
        if n == "REF": q = np.abs(np.asarray(Image.open(src).convert("RGB")).astype(int) - np.asarray(Image.open(R / "closeup_combo/D3D4.png").convert("RGB"))).max(); print("reference vs approved close-up: max difference", q, flush=True); assert q == 0; continue
        f = O / "images" / f"{n}.png"; shutil.copy(src, f); shutil.copy(f, C / f"input/qira/s_{n}.png"); face = None
        try: g = P.run(B, P.crop_prompt(info, f"qira/s_{n}.png", f"qira/s_faces/{n}")); m = g["outputs"]["3"]["images"][0]; face = O / "faces" / f"{n}.png"; shutil.copy(C / "output" / m["subfolder"] / m["filename"], face)
        except Exception as x: print("no face crop:", n, str(x)[:80])
        res.append({"id": n, "pass": i, "seed": e[noise(e, i)]["inputs"]["noise_seed"], "sha256": sha(f), "face": bool(face)})
def dh(p): z = np.asarray(Image.open(p).convert("L").resize((9, 8), 3)).astype(int); return (z[:, 1:] > z[:, :-1]).ravel()
A = {p.stem: p for p in PASS} | {r["id"]: O / "images" / f"{r['id']}.png" for r in res}; assert len(A) == len(PASS) + len(res); H = {k: dh(p) for k, p in A.items()}; dist = sorted((int((H[a] != H[b]).sum()), a, b) for a, b in itertools.combinations(A, 2)); exact = len(A) - len({sha(p) for p in A.values()})
mf = json.load(open(b1 / "manifest.json"))["face_crops"]["ORIGINAL"]; F = ImageFont.load_default(size=30); fit = lambda q, w: Image.open(q).convert("RGB").resize((w, w), Image.LANCZOS)
for r in res:
    n = r["id"]; X = Image.new("RGB", (1536, 1068), (15, 15, 15)); D = ImageDraw.Draw(X); D.text((8, 4), f"{n}   seed {r['seed']}   |   right: C5 master face, this face", fill=(255, 210, 0), font=F); X.paste(fit(O / "images" / f"{n}.png", 1024), (0, 44)); X.paste(fit(mf, 508), (1028, 44))
    if r["face"]: X.paste(fit(O / "faces" / f"{n}.png", 508), (1028, 558))
    X.save(O / "panels" / f"{n}.jpg", quality=93)
assert guard == {str(p): sha(p) for p in G}; json.dump({"config": cfg, "results": res, "exact_duplicates": exact, "closest_pairs": dist[:10], "jobs": jobs}, open(O / "manifest.json", "w"), indent=1); (O / "SHA256SUMS").write_text("".join(f"{r['sha256']}  images/{r['id']}.png\n" for r in res))
print(len(guard), "EARLIER IMAGES UNCHANGED | exact duplicates", exact, "| closest pairs (of 64)", dist[:5]); print("SET_OK", len(res))

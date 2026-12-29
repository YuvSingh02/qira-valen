#!/usr/bin/env python3
"""v1v2_run.py build | proof | blind.  build: 88 working copies of Mick's original Krea 2 workflow, each pair differing ONLY in LoRA file and output name.
proof: checks what the editor really sent. blind: random A/B copies; the key goes to a separate file that is not printed."""
import copy, hashlib, json, secrets, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; W = Path("/workspace/v1v2"); C = Path("/workspace/acfs-env/ComfyUI"); c = json.load(open(R / "configs/v1_vs_v2_eval.json")); P = c["pairs"]; key = lambda p, m: f"{m}_{p['id']}_s{p['seed']}_w{round(p['strength'] * 100):03d}"
sys.path.insert(0, str(R / "scripts/phase9d")); from prep import diff
if sys.argv[1] == "build":
    raw = Path("/workspace/acfs/workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json").read_bytes(); assert hashlib.sha256(raw).hexdigest() == "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"; o = json.loads(raw); (W / "wf").mkdir(parents=True); plan = []; G = {}
    for m, st in (("V1", .8), ("V1", .96), ("V2", .8), ("V2", .96)):
        for p in P:
            if p["strength"] != st: continue
            w = copy.deepcopy(o); V = {n["id"]: n["widgets_values"] for n in w["nodes"] if n.get("widgets_values")}; V[1][0] = c["model"]; V[28][:2] = [c["loras"][m], st]; V[4][0] = p["prompt"]; V[6][:2] = c["size"]; V[7][:3] = [p["seed"], "fixed", c["steps"]]; V[20][0] = f"v1v2/{key(p, m)}"
            assert V[7][3:6] == [c["cfg"], c["sampler"], c["scheduler"]] and V[29][2] == c["grain"] and len(diff(o, w)) <= 10; f = W / "wf" / f"{key(p, m)}.json"; f.write_text(json.dumps(w)); G[key(p, m)] = w; plan.append(dict(file=str(f), step=1500, prompt_id=p["id"], seed=p["seed"]))
    for p in P: assert len(diff(G[key(p, "V1")], G[key(p, "V2")])) == 2, p["id"]
    assert len(plan) == 88; (W / "plan.json").write_text(json.dumps(plan)); print("BUILD_OK 88 jobs; every pair differs only in LoRA file and output name")
if sys.argv[1] == "proof":
    r = {Path(x["file"]).stem: x for x in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; assert len(r) == 88 and all(x["status"] == "success" for x in r.values()); (W / "png").mkdir(exist_ok=True); man = []
    for p in P:
        q = {}
        for m in ("V1", "V2"):
            k = key(p, m); j = json.load(open(W / "run/sent" / f"{k}.json")); [v.pop("_meta", 0) for v in j.values()]; assert j["4"]["inputs"]["text"] == p["prompt"] and j["28"]["inputs"]["lora_name"] == c["loras"][m] and j["28"]["inputs"]["strength_model"] == p["strength"] and j["7"]["inputs"]["seed"] == p["seed"]; j["28"]["inputs"].pop("lora_name"); j["20"]["inputs"].pop("filename_prefix"); q[m] = j
            z = r[k]["outputs"][0]; f = W / "png" / f"{k}.png"; shutil.copyfile(C / "output" / z["subfolder"] / z["filename"], f); man.append(dict(p, model=m, file=f.name, seconds=r[k]["seconds"], sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        assert q["V1"] == q["V2"], p["id"]
    assert len({x["sha256"] for x in man}) == 88; (W / "manifest.json").write_text(json.dumps(man, indent=1)); print("PROOF_OK 88 sent jobs, 44 pairs identical except the LoRA file |", round(sum(x["seconds"] for x in man)), "s")
if sys.argv[1] == "blind":
    from PIL import Image, ImageDraw, ImageFont
    S = W / "sheets"; S.mkdir(); (W / "blind").mkdir(); K = {}; F = ImageFont.load_default(26); w, h = 480, 600; num = list(range(1, 45))
    for n, p in zip(num, P):
        o = ["V1", "V2"] if secrets.randbelow(2) else ["V2", "V1"]; K[f"{n:02d}"] = dict(A=o[0], B=o[1], id=p["id"], seed=p["seed"], strength=p["strength"]); [shutil.copyfile(W / "png" / f"{key(p, m)}.png", W / "blind" / f"{n:02d}{l}.png") for l, m in zip("AB", o)]
    (W / "KEY_do_not_open.json").write_text(json.dumps(K, indent=1)); page = 0
    for a in range(0, 44, 4):
        page += 1; Z = Image.new("RGB", (4 * w + 40, 2 * (h + 70)), "white"); d = ImageDraw.Draw(Z)
        for i, n in enumerate(num[a:a + 4]):
            p = P[n - 1]; x0, y0 = i % 2 * (2 * w + 24), i // 2 * (h + 70); d.text((x0 + 6, y0 + 4), f"{n:02d}  {p['tests'][:58]}  | LoRA {p['strength']}", fill=0, font=ImageFont.load_default(20))
            for l, dx in (("A", 0), ("B", w + 6)): Z.paste(Image.open(W / "blind" / f"{n:02d}{l}.png").convert("RGB").resize((w, h), Image.LANCZOS), (x0 + dx, y0 + 62)); d.text((x0 + dx + 6, y0 + 30), f"{n:02d}{l}", fill=(190, 0, 0), font=F)
        Z.save(S / f"blind_{page:02d}.jpg", quality=88)
    print("BLIND_OK", page, "sheets, key saved, not shown")

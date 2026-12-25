#!/usr/bin/env python3
"""CCC 4.01 side of the pilot: two scenes, three seeds each, on the klein 4B copy of Mick's graph. Same method as run_soft_jobs.py: the job the real editor builds is pruned to one pass.
Changed: input image (matching hairstyle reference), STYLE empty, close-up wording D4, the pass text, its seed, and 4 steps because 4B is distilled.
CCC also draws its own helper images (body and close-up) before the pass; they are saved and counted openly.   pilot_ccc.py inspect|run   NOT YET RUN: inspect first."""
import copy, json, shutil, sys
from pathlib import Path
import pilot as T
J = T.Q / "ccc4b/check/prompt_editor_would_send.json"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; PASS = {"QV2-036": "2702", "QV2-046": "2701"}; INPUT = {"QV2-036": T.STRAIGHT, "QV2-046": T.WAVY}
D4 = next(t for t in json.load(open("configs/closeup_diagnostic.json"))["tests"] if t["id"] == "D4")["set"]["2772"]["string"]
def prune(S, k):
    keep, todo = set(), [k]
    while todo:
        x = todo.pop()
        if x not in keep: keep.add(x); todo += [v[0] for v in S[x]["inputs"].values() if isinstance(v, list) and len(v) == 2 and str(v[0]) in S]
    return {x: copy.deepcopy(S[x]) for x in keep}
def saves(S): return {v["inputs"]["images"][0].split(":")[0]: k for k, v in S.items() if v["class_type"] == "SaveImage"}
def text_node(p, i):
    j = next(v["inputs"]["text"][0] for k, v in p.items() if k.startswith(i + ":") and v["class_type"] == "CLIPTextEncode"); s = [v[0] for a, v in p[j]["inputs"].items() if a.startswith("string_") and isinstance(v, list) and v[0] not in ("547", "549")]; assert len(s) == 1, (i, s); return s[0]
def noise(p, i): x = [k for k, v in p.items() if k.startswith(i + ":") and v["class_type"] == "RandomNoise"]; assert len(x) == 1, (i, x); return x[0]
def build(S, scene, seed):
    i = PASS[scene]; p = prune(S, saves(S)[i]); img = f"qira_v2/ccc_{scene}.png"; shutil.copy(INPUT[scene], C / "input" / img); L = [k for k, v in p.items() if v["class_type"] == "LoadImage"]; assert L == ["535"], L
    p["535"]["inputs"]["image"] = img; p["547"]["inputs"]["string"] = ""; p[text_node(p, "2651")]["inputs"]["string"] = D4; p[text_node(p, i)]["inputs"]["string"] = T.S[scene][1].replace("as in the reference images", "as in the reference") + T.END; p[noise(p, i)]["inputs"]["noise_seed"] = seed
    st = [k for k, v in p.items() if isinstance(v["inputs"].get("steps"), int)]; assert st, "no step setting found"
    for k in st: p[k]["inputs"]["steps"] = 4
    names = [v["inputs"][q] for v in p.values() for q in ("unet_name", "clip_name", "lora_name") if q in v["inputs"]]; assert not any("9b" in str(n).lower() for n in names), names; return p, st, names
if __name__ == "__main__":
    S = json.load(open(J)); S = S.get("prompt", S)
    if sys.argv[1] == "inspect":
        for s in PASS: p, st, names = build(S, s, 1); print(s, "nodes", len(p), "steps set in", st, "models", names, "samplers", sorted({k.split(":")[0] for k, v in p.items() if v["class_type"] == "SamplerCustomAdvanced"}))
    if sys.argv[1] == "run":
        sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
        for s in PASS:
            for n in (1, 2, 3):
                k = f"{s}_c{n}"
                if k in T.ledger(): print("skip", k); continue
                p, _, _ = build(S, s, 2618000 + n * 100 + int(s[-3:])); T.ledger(k); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]; m = h["outputs"][saves(p)[PASS[s]]]["images"][0]; shutil.copy(C / "output" / m["subfolder"] / m["filename"], T.O / f"{k}.png"); json.dump(p, open(T.O / f"{k}.json", "w")); print("CCC", k, flush=True)

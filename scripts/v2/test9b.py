#!/usr/bin/env python3
"""Klein 9B FP8 in Mick's original CCC 4.01 graph on the 16 GB card: at most 9 images (ledger). Job = what the real editor would send, pruned to pass 2701 (body, face crop, close-up).
Kept from V1: consistency LoRA, IdentityGuidance, guidance, euler, 20 steps, empty STYLE, D4 close-up wording. Changed: input image per scene, scene text, seed, canvas 1024x1280 as in the 4B pilot.
  test9b.py inspect | run ROUND SCENE...      rounds: 1 = CCC draws its own close-up; later rounds as in SLOT (approved picture in the close-up slot)"""
import copy, json, shutil, subprocess, sys, threading, time
from pathlib import Path
import pilot as T, pilot_ccc as K
J = T.Q / "k9/check/prompt_editor_would_send.json"; O = T.Q / "k9/images"; B = K.B; C = K.C; PASS = "2701"; SZ = T.SZ
INPUT = {"005": T.STRAIGHT, "008": T.WET, "036": T.STRAIGHT}
END = " Same face, hairstyle and body proportions as the reference. Realistic smartphone photo, natural skin texture."
TXT = {
 "005": "The same 25-year-old woman stands on a sandy beach, framed from head to knees. Body and head turned three-quarters to the right, arms relaxed at her sides, calm neutral face. Long straight hair, middle part, no bangs. Plain blue bikini. Soft overcast light." + END,
 "008": "The same 25-year-old woman stands beside a swimming pool, framed from head to knees, facing the camera. Both arms hang relaxed at her sides, calm neutral face. Wet slicked-back hair, bare forehead. Plain blue bikini. Late afternoon sun, garden behind the pool." + END,
 "036": "The same 25-year-old woman leans against a brick wall on a city street at night, framed from head to knees. Head turned three-quarters to the right, serious look. Long straight hair, middle part, no bangs. Black leather jacket over a black t-shirt, dark jeans. Street lamp light." + END}
WETHEAD = T.O / "refs" / "head_QIRA_V2_hairref_5_wet_slicked_back.png"
SLOT = {2: {"005": T.R34, "008": WETHEAD, "036": T.R34}}                      # round -> scene -> approved picture placed in the close-up slot
YOUNG = " She looks 25: fresh young face, clear smooth skin. Same face, green-hazel eyes, hairstyle and body proportions as the reference. Realistic smartphone photo."
OVER = {2: {
 "005": "The same 25-year-old woman stands on a sandy beach, head-to-knees photo, camera a few steps back. Body and head turned three-quarters to the right, both eyes visible, arms relaxed, calm neutral face. Long straight dark brown hair, middle part, no bangs. Plain blue bikini. Soft overcast light." + YOUNG,
 "008": "The same 25-year-old woman stands beside a swimming pool, head-to-knees photo, facing the camera. Both arms hang relaxed at her sides, calm neutral face. Wet slicked-back dark hair, bare forehead. Plain blue bikini. Soft even daylight on her face, garden behind the pool." + YOUNG,
 "036": "The same 25-year-old woman leans against a brick wall on a city street at night, head-to-knees photo. Head turned three-quarters to the right, both eyes visible, serious look. Long straight dark brown hair, middle part, no bangs. Black leather jacket, black t-shirt, dark jeans. Phone flash, neutral colours." + YOUNG}}                      # round -> scene -> changed text
SLOT[3] = SLOT[2]
OVER[3] = {**OVER[2], "036": "The same 25-year-old woman stands on a city street at night, one shoulder against a brick wall. Head-to-knees photo from eye level, natural body proportions. Head turned slightly to the right, both eyes visible, serious look. Long straight dark brown hair, middle part, no bangs. Black leather jacket, black t-shirt, dark jeans. Soft white shop window light on her face." + YOUNG}
def ledger(k=None):
    f = O / "ledger.json"; L = json.loads(f.read_text()) if f.exists() else []
    if k: assert k not in L and len(L) < 9, "limit of nine reached"; L.append(k); f.write_text(json.dumps(L))
    return L
def build(s, n):
    S = json.load(open(J)); S = S.get("prompt", S); save = K.saves(S)[PASS]; slot = SLOT.get(n, {}).get(s)
    if slot: im = f"qira_v2/k9_slot_{s}_{n}.png"; shutil.copy(slot, C / "input" / im); S["2653"] = {"class_type": "LoadImage", "inputs": {"image": im}}
    p = K.prune(S, save); im = f"qira_v2/k9_{s}.png"; shutil.copy(INPUT[s], C / "input" / im); p["535"]["inputs"]["image"] = im; p["547"]["inputs"]["string"] = ""
    if not slot: p[K.text_node(p, "2651")]["inputs"]["string"] = K.D4
    p[K.text_node(p, PASS)]["inputs"]["string"] = OVER.get(n, {}).get(s, TXT[s]); p[K.noise(p, PASS)]["inputs"]["noise_seed"] = 2619000 + n * 100 + int(s)
    e = [v for k, v in p.items() if k.startswith(PASS + ":") and v["class_type"] == "EmptyFlux2LatentImage"]; assert len(e) == 1; e[0]["inputs"].update(width=SZ[0], height=SZ[1])
    return p, save
def facts(p):
    k = ("UNETLoader", "CLIPLoader", "VAELoader", "LoraLoaderModelOnly", "IdentityGuidance", "KSamplerSelect", "Flux2Scheduler", "FluxGuidance", "BasicGuider", "ImageExists")
    return [(i, v["class_type"], v["inputs"]) for i, v in sorted(p.items()) if v["class_type"] in k]
class Mon(threading.Thread):
    """twice a second: card memory (all processes), container memory, process memory without file cache"""
    def __init__(s): super().__init__(daemon=True); s.on = True; s.r = []
    def run(s):
        while s.on:
            v = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0]); st = dict(l.split() for l in open("/sys/fs/cgroup/memory.stat")); s.r.append((time.time(), v, int(open("/sys/fs/cgroup/memory.current").read()) / 2**30, int(st["anon"]) / 2**30)); time.sleep(.5)
    def end(s): s.on = False; s.join(); return {"vram_peak_mib": max(x[1] for x in s.r), "container_peak_gib": round(max(x[2] for x in s.r), 2), "process_ram_peak_gib": round(max(x[3] for x in s.r), 2)}
oom = lambda: open("/sys/fs/cgroup/memory.events").read().split()[-3:]
def run(n, scenes):
    sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
    for s in scenes:
        k = f"QV2-{s}_k{n}"; p, save = build(s, n)
        if k in ledger(): print("skip", k); continue
        ledger(k); m = Mon(); m.start(); t = time.time(); h = P.run(B, p); dt = round(time.time() - t, 1); r = {"id": k, "seconds": dt, **m.end(), "status": h["status"]["status_str"], "oom": oom()}
        with open(O / "log.jsonl", "a") as f: f.write(json.dumps(r) + "\n")
        print(json.dumps(r), flush=True); assert r["status"] == "success", str(h["status"])[-1500:]
        for i, o in h["outputs"].items():
            for q in o.get("images", []):
                if q.get("type") == "output": shutil.copy(C / "output" / q["subfolder"] / q["filename"], O / (f"{k}.png" if i == save else f"{k}_helper_{i}.png"))
        json.dump(p, open(O / f"{k}.json", "w"))
if __name__ == "__main__":
    O.mkdir(parents=True, exist_ok=True); (C / "input/qira_v2").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "inspect":
        for x in facts(build("005", 1)[0]): print(*x)
        for s in TXT: print(s, len(TXT[s].split()), "words", INPUT[s].stem)
    if sys.argv[1] == "run": run(int(sys.argv[2]), sys.argv[3:]); print("K9_DONE", len(ledger()), "of 9")

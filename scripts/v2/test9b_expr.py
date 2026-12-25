#!/usr/bin/env python3
"""Exactly three Klein 9B images, no retries: prompts, seeds and canvas of the 4B pilot picks, same approved references, through CCC's own close-up pass 2702 (close-up slot + face crop).  test9b_expr.py inspect|run"""
import json, shutil, sys, time
import pilot as T, pilot_ccc as K, test9b as N
PASS = "2702"; O = T.Q / "k9/expressions"; WAVYHEAD = T.O / "refs/head_QIRA_V2_hairref_1_original_wavy.png"
JOB = {"QV2-046": (3, T.SMILE), "QV2-049": (2, WAVYHEAD), "QV2-026": (1, T.L34)}        # round of the 4B pick (text and seed), picture in the close-up slot
def build(s):
    r, slot = JOB[s]; S = json.load(open(N.J)); S = S.get("prompt", S); save = K.saves(S)[PASS]; a, b = f"qira_v2/k9e_{s}.png", f"qira_v2/k9e_slot_{s}.png"
    shutil.copy(T.WAVY, K.C / "input" / a); shutil.copy(slot, K.C / "input" / b); S["2653"] = {"class_type": "LoadImage", "inputs": {"image": b}}; p = K.prune(S, save)
    p["535"]["inputs"]["image"] = a; p["547"]["inputs"]["string"] = ""; p[K.text_node(p, PASS)]["inputs"]["string"] = T.scene(s, r)[1] + T.END; p[K.noise(p, PASS)]["inputs"]["noise_seed"] = 2616000 + r * 100 + int(s[-3:])
    e = [v for k, v in p.items() if k.startswith(PASS + ":") and v["class_type"] == "EmptyFlux2LatentImage"]; assert len(e) == 1; e[0]["inputs"].update(width=T.SZ[0], height=T.SZ[1]); return p, save
O.mkdir(parents=True, exist_ok=True)
for s in JOB:
    p, save = build(s); old = json.loads((T.O / f"{s}_d{JOB[s][0]}.json").read_text()) if (T.O / f"{s}_d{JOB[s][0]}.json").exists() else None
    seed = p[K.noise(p, PASS)]["inputs"]["noise_seed"]; txt = p[K.text_node(p, PASS)]["inputs"]["string"]
    print(s, "seed", seed, "4B record has same seed/text:", old and str(seed) in json.dumps(old), old and json.dumps(txt)[1:-1] in json.dumps(old), "nodes", len(p), {v["class_type"]: v["inputs"].get("strength", v["inputs"].get("strength_model")) for v in p.values() if v["class_type"] in ("IdentityGuidance", "LoraLoaderModelOnly")})
    if sys.argv[1] != "run": continue
    f = O / f"{s}_k9.png"; assert not f.exists() and not (O / f"{s}.started").exists(), "already used, no retries"; (O / f"{s}.started").touch()
    sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
    m = N.Mon(); m.start(); t = time.time(); h = P.run(K.B, p); r = {"id": s, "seconds": round(time.time() - t, 1), **m.end(), "status": h["status"]["status_str"], "oom": N.oom()}; print(json.dumps(r), flush=True); assert r["status"] == "success"
    with open(O / "log.jsonl", "a") as g: g.write(json.dumps(r) + "\n")
    q = h["outputs"][save]["images"][0]; shutil.copy(K.C / "output" / q["subfolder"] / q["filename"], f); json.dump(p, open(O / f"{s}_k9.json", "w"))
print("EXPR_DONE", sys.argv[1])

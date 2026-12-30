#!/usr/bin/env python3
"""Overfitting test, picture part. eval_pilot02.py TAG...   TAG = base (no LoRA), p01 (Pilot 01 step 1000) or a Pilot 02 step such as 1500. Eight stills per tag, fixed prompts and seeds, same settings as the Pilot 01 checkpoint test. Existing pictures are skipped."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval")); import run_eval as R
W = Path("/workspace/wan02_eval"); N = "qira_v2_wan22_pilot02"; T = "Q1r4V4l3n, a 25-year-old woman with hazel-green eyes"
P = dict(
 I1_frontal=R.STILL["S1_frontal"], I2_laughing=R.STILL["S4_laughing"], I3_serious=R.STILL["S5_serious"],
 F1_full_body=(750306, f"{R.ID}, full-body photo at eye level from ten metres away, standing on a quiet city pavement, white t-shirt, blue jeans, white sneakers, neutral face looking at the camera, daylight."),
 P1_new_outfit=(750301, f"{R.ID}, waist-up photo, bright orange ski jacket, snowy mountain slope with pine trees behind her, looking to the side, clear winter sun, natural skin texture."),
 P2_new_hair=(750302, f"{T} and a short straight platinum blonde bob without bangs, head-and-shoulders photo, green turtleneck, plain white wall, soft daylight, natural skin texture."),
 L1_other_woman=(750303, "A 25-year-old woman with curly red hair, blue eyes and freckles, head-and-shoulders photo, looking into the camera, yellow raincoat, cafe window light, natural skin texture."),
 L2_man=(750304, "A 45-year-old man with short grey hair and a beard, head-and-shoulders photo, looking into the camera, navy sweater, cafe window light, natural skin texture."))
def pair(tag): return {"p01": "qira_v2_wan22_pilot01", "3000": N}.get(tag, f"{N}_{int(tag):09d}" if tag.isdigit() else None)
if __name__ == "__main__":
    (W / "sent").mkdir(parents=True, exist_ok=True)
    for tag in sys.argv[1:]:
        assert tag == "base" or pair(tag)
        for name, (seed, prompt) in P.items():
            i = f"{name}__{tag}"
            if list((W / "out" / i).glob("*.png")): continue
            R.LORA["x"] = pair(tag); g = R.graph("x", prompt, seed, 768, 960, 1, f"{i}/{i}")
            if tag == "base":
                for e in ("high", "low"): g[f"s_{e}"]["inputs"]["model"] = [f"m_{e}", 0]; g.pop(f"l_{e}")
            json.dump(g, open(W / "sent" / f"{i}.json", "w"), indent=1, ensure_ascii=False); t = time.time(); p = R.call("/prompt", dict(prompt=g))["prompt_id"]
            while not (r := R.call(f"/history/{p}")): time.sleep(1)
            assert r[p]["status"]["status_str"] == "success" and len(list((W / "out" / i).glob("*.png"))) == 1, r[p]["status"]; print("OK", i, round(time.time() - t, 1), "s", flush=True)
    print("EVAL_DONE", flush=True)

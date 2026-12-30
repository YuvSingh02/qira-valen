#!/usr/bin/env python3
"""Head turn and walking video with one Pilot 02 checkpoint: same prompts, seeds and settings as the Pilot 01 videos, so they can be compared directly. videos_pilot02.py STEP"""
import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval")); sys.path.insert(0, str(Path(__file__).resolve().parent)); import run_eval as R; from eval_pilot02 import pair
W = Path("/workspace/wan02_eval"); s = sys.argv[1]; R.LORA["x"] = pair(s); assert R.LORA["x"]; (W / "videos").mkdir(exist_ok=True)
for name, (seed, prompt) in R.VIDEO.items():
    i = f"{name}_p02_{s}"; g = R.graph("x", prompt, seed, 640, 800, 81, f"{i}/{i}"); json.dump(g, open(W / "sent" / f"{i}.json", "w"), indent=1, ensure_ascii=False); t = time.time(); p = R.call("/prompt", dict(prompt=g))["prompt_id"]
    while not (r := R.call(f"/history/{p}")): time.sleep(2)
    assert r[p]["status"]["status_str"] == "success" and len(list((W / "out" / i).glob("*.png"))) == 81, r[p]["status"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "16", "-pattern_type", "glob", "-i", str(W / "out" / i / "*.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(W / "videos" / f"{i}.mp4")], check=True); print("OK", i, round(time.time() - t), "s", time.strftime("%T", time.gmtime()), flush=True)
print("VIDEOS_DONE", flush=True)

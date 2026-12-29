#!/usr/bin/env python3
"""backup_watch.py NAME LAST_STEP : after every checkpoint, snapshot LoRA + optimizer + config + log and push them privately with a re-download hash check.
At the first checkpoint also run F05's ComfyUI compatibility check on the CPU."""
import hashlib, os, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from aitk import T, meta_step, out, ready, say
n, last = sys.argv[1], int(sys.argv[2]); O = out(n); Q = Path("/workspace/qira-valen"); h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for s in range(250, last + 1, 250):
    while not ready(n, s): time.sleep(5)
    time.sleep(4); d = T / "state" / f"step_{s:04d}"; d.mkdir(parents=True); c = O / f"{n}_{s:09d}.safetensors"; o = O / "optimizer.pt"; a = o.stat().st_mtime
    os.link(c, d / c.name); shutil.copyfile(o, d / "optimizer.pt"); assert o.stat().st_mtime == a and meta_step(c) == s; shutil.copyfile(O / ".job_config.json", d / "job_config.json"); shutil.copyfile(O / "log.txt", d / "log.txt")
    (d / "SHA256SUMS").write_text("".join(f"{h(p)}  {p.name}\n" for p in sorted(d.iterdir()))); say(f"snapshot {s}:", c.stat().st_size, "B LoRA,", (d / "optimizer.pt").stat().st_size, "B optimizer")
    for i in range(3):
        r = subprocess.run(["timeout", "600", "/venv/main/bin/python", str(Q / "scripts/backup/hf_push_verify.py"), f"{d}:training/{n}/step_{s:04d}"], capture_output=True, text=True); say(f"backup {s}:", (r.stdout.strip().splitlines() or ["no output"])[-1])
        if r.returncode == 0: break
    if s == 250 and Path("/workspace/acfs-env/ComfyUI/venv/bin/python").exists(): r = subprocess.run(["/workspace/acfs-env/ComfyUI/venv/bin/python", "/workspace/acfs/scripts/training/comfy_lora_compat.py", "--lora", str(c), "--report", str(T / "compat_250.json")], capture_output=True, text=True); say("compat 250:", (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1])
say("BACKUP_WATCH_DONE", last)

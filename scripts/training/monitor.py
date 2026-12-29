#!/usr/bin/env python3
"""monitor.py NAME LAST : samples VRAM, GPU load, temperature every 10 s and copies the loss values to monitor.jsonl. Read-only. Ends when the job ends."""
import json, re, subprocess, sys, time
from aitk import T, job, step_now, tail
n = sys.argv[1]; f = open(T / "monitor.jsonl", "a"); peak = 0
while True:
    v = [float(x) for x in subprocess.run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu,temperature.gpu,power.draw", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split(",")]; x = tail(n, 3000); peak = max(peak, v[0]); st = job(n)["status"]
    f.write(json.dumps(dict(t=int(time.time()), step=step_now(n), vram=v[0], peak=peak, load=v[1], temp=v[2], watt=v[3], loss=(re.findall(r"loss: ([\d.e+-]+|nan|inf)", x) or [None])[-1], sit=(re.findall(r"[\d.]+(?:s/it|it/s)", x) or [None])[-1], status=st)) + "\n"); f.flush()
    if st in ("stopped", "error", "completed"): break
    time.sleep(10)

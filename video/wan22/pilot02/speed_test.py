#!/usr/bin/env python3
"""Short test runs from pilot02/train.yaml: same settings, 40 steps, one preview before and after, own folder. speed_test.py VARIANT...  Measures time per step, swap cost, preview time and memory (nvidia-smi every second). The 40-step LoRA is a by-product, not a checkpoint."""
import copy, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
import yaml
H = Path(__file__).resolve().parent; W = Path("/workspace/qira-wan02_test"); T = "/workspace/acfs-env/ai-toolkit"; PY = f"{T}/venv/bin/python"; base = yaml.safe_load(open(H / "train.yaml"))
VAR = {"8bit_swap": dict(quantize=True, qtype="qfloat8", low_vram=True), "8bit_both_on_gpu": dict(quantize=True, qtype="qfloat8", low_vram=False), "full_swap": dict(quantize=False, low_vram=True)}
W.mkdir(exist_ok=True)
if not (W / "data36").exists(): shutil.copytree("/workspace/qira-run/dataset/training_final36", W / "data36")
for v in sys.argv[1:]:
    c = copy.deepcopy(base); p = c["config"]["process"][0]; c["config"]["name"] = f"speed_{v}"; p["training_folder"] = str(W / "output"); p["datasets"][0]["folder_path"] = str(W / "data36"); p["train"]["steps"] = 40; p["save"]["save_every"] = 100000; p["sample"]["sample_every"] = 100000; p["sample"]["prompts"] = p["sample"]["prompts"][:1]; p["model"].update(VAR[v]); shutil.rmtree(W / "output" / f"speed_{v}", ignore_errors=True)
    f = W / f"{v}.yaml"; yaml.safe_dump(c, open(f, "w"), sort_keys=False); L = W / f"{v}.log"; t0 = time.time(); m = []; E = []; seen = 0; buf = ""
    q = subprocess.Popen([PY, "-u", str(H.parent / "run_wan.py"), str(f)], cwd=T, stdout=open(L, "w"), stderr=subprocess.STDOUT)
    while q.poll() is None:
        m.append((time.time(), int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout)))
        for a in re.findall(r"speed_\S+: +\d+%\|[^|]*\| (\d+)/40 \[", L.read_text(errors="ignore"))      # only the training bar; loading also counts to 40
                 :
            if int(a) > seen: seen = int(a); E.append((seen, time.time()))
        time.sleep(.5)
    x = L.read_text(errors="ignore"); s = dict(E); a, b = min((k for k in s if k >= 10), default=0), max(s, default=0); first = E[0][1] if E else time.time()
    r = dict(variant=v, exit=q.returncode, minutes=round((time.time() - t0) / 60, 1), sec_per_step_after_10=round((s[b] - s[a]) / (b - a), 2) if b > a else None, minutes_before_step_1=round((first - t0) / 60, 1), peak_mb=max(k for _, k in m), peak_mb_during_steps=max((k for t, k in m if first <= t <= s.get(b, 0)), default=None), preview_s=re.findall(r"1/1 \[(\d+:\d+)", x), loss=re.findall(r"loss: ([\d.e+-]+|nan)", x)[-1:], substituted="shipped" in x, error=[l for l in x.splitlines() if "Error" in l][-1:])
    open(W / "results.jsonl", "a").write(json.dumps(r) + "\n"); print("SPEED", json.dumps(r), flush=True)
print("SPEED_DONE", flush=True)

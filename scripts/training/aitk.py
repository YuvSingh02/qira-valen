#!/usr/bin/env python3
"""AI Toolkit job control for Qira through the UI's own API (same calls as its buttons). Token read from a private file, never printed.
  aitk.py ui                          start the UI (port 8675, auth on)
  aitk.py submit CONFIG [--test]      create + start. --test: throwaway copy (save every 10 steps, 1 preview) for the pause/resume check
  aitk.py pause NAME STEP PREVIEWS    wait for checkpoint STEP + optimizer (and PREVIEWS preview images), stop, prove nothing ran past STEP
  aitk.py resume NAME | stop NAME | status NAME"""
import json, os, re, secrets, subprocess, sys, time, urllib.request
from pathlib import Path
T = Path("/workspace/qira-run/training"); A = Path("/workspace/acfs-env/ai-toolkit"); AUTH = Path("/workspace/.qira_aitk_auth"); BASE = "http://127.0.0.1:8675"; LOG = T / "control.log"
if not AUTH.exists(): AUTH.touch(mode=0o600); AUTH.write_text(secrets.token_hex(24))
H = {"Authorization": "Bearer " + AUTH.read_text(), "Content-Type": "application/json"}
def say(*m): s = time.strftime("%H:%M:%S ", time.gmtime()) + " ".join(map(str, m)); print(s, flush=True); open(LOG, "a").write(s + "\n")
def call(path, body=None): r = urllib.request.Request(BASE + path, None if body is None else json.dumps(body).encode(), H, method="GET" if body is None else "POST"); return json.loads(urllib.request.urlopen(r, timeout=120).read())
def job(name): return next(j for j in call("/api/jobs")["jobs"] if j["name"] == name)
def out(name): return A / "output" / name
def tail(name, n=400000):
    p = out(name) / "log.txt"
    if not p.exists(): return ""
    with open(p, "rb") as f: f.seek(max(0, p.stat().st_size - n)); return f.read().decode("utf8", "ignore")
def step_now(name): x = re.findall(r"(\d+)/(?:3000|1501) \[", tail(name, 20000)); return int(x[-1]) if x else None
def meta_step(p):
    from safetensors import safe_open
    with safe_open(str(p), "pt") as f: return json.loads((f.metadata() or {}).get("training_info", "{}")).get("step")
def ready(name, step):
    c = out(name) / f"{name}_{step:09d}.safetensors"; o = out(name) / "optimizer.pt"
    return c.exists() and o.exists() and o.stat().st_mtime >= c.stat().st_mtime and "Saved optimizer" in tail(name).split(f"Saving at step {step}\n")[-1]
def start(j): call(f"/api/queue/{j['gpu_ids']}/start"); call(f"/api/jobs/{j['id']}/start")
def halt(name):
    j = job(name); call(f"/api/jobs/{j['id']}/stop")
    for _ in range(90):
        time.sleep(2)
        if job(name)["status"] in ("stopped", "error", "completed") and not (j["pid"] and Path(f"/proc/{j['pid']}").exists() and "Z" not in Path(f"/proc/{j['pid']}/stat").read_text().split(")")[-1][:3]): break
    say(name, "status after stop:", job(name)["status"])
def main():
    c, *a = sys.argv[1:]; T.mkdir(parents=True, exist_ok=True)
    if c == "ui":
        subprocess.Popen(["npm", "run", "start"], cwd=A / "ui", env={**os.environ, "AI_TOOLKIT_AUTH": AUTH.read_text(), "USE_HUB_KERNELS": "0"}, stdout=open(T / "ui.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(60):
            time.sleep(2)
            try: call("/api/jobs"); break
            except Exception: pass
        try: urllib.request.urlopen(BASE + "/api/jobs", timeout=10); say("UI WARNING: open without token")
        except urllib.error.HTTPError as e: say("UI_UP, without token:", e.code)
    elif c == "submit":
        import yaml
        cfg = yaml.safe_load(open(a[0])); p = cfg["config"]["process"][0]
        if "--test" in a: n = cfg["config"]["name"].replace("krea2_v1", "resume_test"); cfg["config"]["name"] = cfg["meta"]["name"] = n; p["save"]["save_every"] = p["sample"]["sample_every"] = 10; p["sample"]["samples"] = p["sample"]["samples"][:1]; p["train"]["skip_first_sample"] = True
        n = cfg["config"]["name"]; assert not out(n).exists(), "output exists"; j = call("/api/jobs", {"name": n, "gpu_ids": "0", "job_config": cfg}); start(j); say("JOB_STARTED", n)
        f = out(n) / ".job_config.json"
        for _ in range(60):
            if f.exists(): break
            time.sleep(2)
        w = json.load(open(f))["config"]["process"][0]; say("config keys the UI changed:", sorted(k for k in w.keys() | p.keys() if w.get(k) != p.get(k)), "(expected: sqlite_db_path only)")
    elif c == "pause":
        n, s, k = a[0], int(a[1]), int(a[2])
        while not ready(n, s):
            if job(n)["status"] in ("error", "completed"): say("STOP: job is", job(n)["status"]); sys.exit(1)
            time.sleep(1 if (step_now(n) or 0) >= s - 5 else 5)
        cut = lambda: len(list((out(n) / "samples").glob(f"*_{s:09d}_*")))
        while cut() < k and (step_now(n) or 0) <= s + 1: time.sleep(1)
        halt(n); m = meta_step(out(n) / f"{n}_{s:09d}.safetensors"); later = [x.name for x in out(n).glob(f"{n}_*.safetensors") if int(x.stem[-9:]) > s]
        say("PAUSED at", s, "| checkpoint step", m, "| last step in log", step_now(n), "| later checkpoints", later, "| previews", cut()); sys.exit(m != s or bool(later))
    elif c == "resume":
        f = out(a[0]) / "log.txt"; old = f.stat().st_ino; start(job(a[0])); x = ""   # the UI moves the old log to logs/ and starts a new one
        for _ in range(200):
            time.sleep(4); x = tail(a[0], 10**9) if f.exists() and f.stat().st_ino != old else ""
            if "Loading optimizer state" in x and re.search(r"[1-9]\d*/(?:3000|1501) \[", x.split("Loading optimizer state")[-1]) and (step_now(a[0]) or 0) > int((re.findall(r"Found step (\d+) in metadata", x) or [10**9])[-1]): break
            if job(a[0])["status"] == "error": break
        say("RESUME:", re.findall(r"Found step \d+ in metadata", x)[-1:], "| optimizer loaded", "Loading optimizer state" in x and "Failed to load optimizer" not in x, "| now at step", step_now(a[0]), "| baseline previews repeated", "Generating baseline" in x)
    elif c == "opt":
        import torch
        o = torch.load(a[0], weights_only=True); s = o["state"]; v = {int(x["step"]) for x in s.values()}; say("optimizer", Path(a[0]).name, "tensors", len(s), "update counter", sorted(v), "lr", {g["lr"] for g in o["param_groups"]})
    elif c == "stop": halt(a[0])
    elif c == "status": j = job(a[0]); print(j["status"], j["info"], "step", step_now(a[0]), re.findall(r"[\d.]+s/it|[\d.]+it/s", tail(a[0], 5000))[-1:], sorted(x.name[-14:-12] and x.name[-16:-12] for x in out(a[0]).glob("*_0*.safetensors")))
if __name__ == "__main__": main()

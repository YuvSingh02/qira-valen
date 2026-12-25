#!/usr/bin/env python3
"""Phase 9D recreation with Qira: prompts and 39 workflows (13 references x checkpoints 1000/1250/1500).
The UNCHANGED F05 builders and configs (acfs @ d07146c) recreate the 13 proven Phase 9D workflows; this script then patches ONLY:
  #28 character LoRA file + strength 0.96 -> 0.80 | #4 text and #103 prompt (same text) | #20 output name.
A structural diff asserts that nothing else changed (seed, size, 8 steps, Elusarca 0.60, pose 0.40, skeleton, wiring).
  prep.py config ACFS                write configs/phase9d_recreation_prompts.json
  prep.py build ACFS UPSTREAM OUT    build the workflows and plan.json"""
import copy, json, re, subprocess, sys
from pathlib import Path
CFG = Path(__file__).resolve().parents[2] / "configs/phase9d_recreation_prompts.json"; STEPS = [1000, 1250, 1500]; STRENGTH = 0.80
LORA = "qira/Q1r4V4l3n_krea2_v1_{:09d}.safetensors"
QID = ("Q1r4V4l3n, a beautiful fictional 25-year-old woman with long, voluminous dark chocolate brown hair in loose waves with loose curtain bangs, bright hazel-green eyes, "
       "fair, warm natural complexion, soft youthful facial features, naturally feminine proportions and a defined waist. "
       "Preserve her established facial identity and body proportions. Minimal makeup, natural lips, realistic skin texture.")
HAIR = [("Wet dark curls clumped", "Wet dark waves clumped"), ("Her curls fall", "Her waves fall"), ("her curls fall", "her waves fall"), ("over her curls", "over her waves")]   # F05's curly hair in the scene text
def config(acfs):
    A = Path(acfs) / "configs"; fid = json.load(open(A / "phase9a_benchmark_prompts.json"))["identity"]; items = []
    for it in json.load(open(A / "phase9d_prompts.json"))["images"]:
        t = it["prompt"]; assert t.startswith(fid + " "); s = t[len(fid):]; ch = []
        for a, b in HAIR:
            if a in s: s = s.replace(a, b); ch.append(f"{a} -> {b}")
        t = QID + s; assert not re.search(r"curl[sy]\b|Z3lv4F05|F05", t), it["id"]; assert t.count("Q1r4V4l3n") == 1 and "25-year-old woman" in t
        items.append(dict(ref=f"{it['shot']:02d}", f05_id=it["id"], mode="pose" if it["pose_strength"] else "text", seed=it["seed"], width=it["width"], height=it["height"], pose_strength=it["pose_strength"], scene_hair_edits=ch, prompt=t))
    return dict(phase="9D recreation with Qira", source="AI-Character-Film-Studio@d07146c configs/phase9d_*.json", checkpoints=STEPS, character_lora=LORA, character_strength=STRENGTH, elusarca_strength=0.6, steps=8, cfg=1, sampler="er_sde", scheduler="simple",
                f05_identity_replaced=fid, qira_identity=QID, budget=39, images=items)
def diff(a, b, p=""):
    if type(a) != type(b): return [p]
    if isinstance(a, dict): return [x for k in set(a) | set(b) for x in diff(a.get(k), b.get(k), f"{p}/{k}")]
    if isinstance(a, list): return [p] if len(a) != len(b) else [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, f"{p}/{i}")]
    return [] if a == b else [p]
if __name__ == "__main__":
    if sys.argv[1] == "config": CFG.write_text(json.dumps(config(sys.argv[2]), indent=1, ensure_ascii=False)); print("CONFIG_OK", CFG); sys.exit()
    acfs, up, out = Path(sys.argv[2]), Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve(); c = json.load(open(CFG)); assert c == config(acfs), "committed prompts differ from the F05 source + Qira edits"
    E = acfs / "scripts/eval"; run = lambda *a: print(subprocess.run([sys.executable, *map(str, a)], cwd=acfs, check=True, capture_output=True, text=True).stdout.strip())
    run(E / "make_krea_7a_workflows.py", "--repo", acfs, "--out", out / "f05_text", "--config", "configs/phase9d_text_prompts.json", "--tag", "phase9d")
    run(E / "make_krea_9c_workflows.py", "--repo", acfs, "--upstream", up, "--out", out / "f05_pose", "--config", "configs/phase9d_pose_prompts.json", "--strengths", "0.4", "--skel", "acfs/p9d_pose_r512_ref{ref}.png", "--tag", "phase9d", "--idp", "P9D")
    src = {re.search(r"P9D_(\d\d)", Path(p["file"]).name).group(1): Path(p["file"]) for m in ("text", "pose") for p in json.load(open(out / f"f05_{m}/plan.json"))}; assert len(src) == 13
    (out / "qira").mkdir(exist_ok=True); plan = []
    for st in STEPS:
        for it in sorted(c["images"], key=lambda i: (i["mode"] != "text", i["ref"])):         # grouped by checkpoint, text before pose: fewest model reloads
            o = json.loads(src[it["ref"]].read_text()); w = copy.deepcopy(o); ix = {n["id"]: i for i, n in enumerate(w["nodes"])}; V = lambda i: w["nodes"][ix[i]]["widgets_values"]
            assert V(28)[1] == 0.96 and V(7)[:3] == [it["seed"], "fixed", 8] and V(6)[:2] == [it["width"], it["height"]]
            key = f"P9DQ_{it['ref']}_c{st}_s{it['seed']}"; V(28)[:2] = [LORA.format(st), STRENGTH]; V(4)[0] = it["prompt"]; V(20)[0] = f"p9d_qira/{key}"; ok = {(28, 0), (28, 1), (4, 0), (20, 0)}
            if it["mode"] == "pose": assert V(103)[0] == json.loads(src[it["ref"]].read_text())["nodes"][ix[4]]["widgets_values"][0]; V(103)[0] = it["prompt"]; ok.add((103, 0))
            d = set(diff(o, w)); want = {f"/nodes/{ix[n]}/widgets_values/{k}" for n, k in ok}; assert d == want, (key, d ^ want)
            f = out / "qira" / f"{key}.json"; f.write_text(json.dumps(w, indent=1)); plan.append(dict(file=str(f), step=st, prompt_id=f"{it['ref']}_c{st}", seed=it["seed"], ref=it["ref"], mode=it["mode"], key=key, f05=src[it["ref"]].stem))
    assert len(plan) == 39 == len({p["key"] for p in plan}); (out / "plan.json").write_text(json.dumps(plan, indent=1)); print("P9DQ_WORKFLOWS_OK", len(plan))

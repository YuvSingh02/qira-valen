#!/usr/bin/env python3
"""Node-by-node comparison: the job the editor sent for Qira vs the job the same editor builds from the F05 Option A file."""
import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2])); b = b.get("prompt", b)
d = [{"node": k, "class": b.get(k, a.get(k))["class_type"], "input": i, "f05": (a.get(k) or {}).get("inputs", {}).get(i), "qira": (b.get(k) or {}).get("inputs", {}).get(i)}
     for k in sorted(set(a) | set(b)) for i in sorted(set((a.get(k) or {}).get("inputs", {})) | set((b.get(k) or {}).get("inputs", {})))
     if (a.get(k) or {}).get("inputs", {}).get(i) != (b.get(k) or {}).get("inputs", {}).get(i) or (a.get(k) or {}).get("class_type") != (b.get(k) or {}).get("class_type")]
g = lambda t: [v["inputs"] for v in b.values() if v["class_type"] == t]
r = {"nodes_f05": len(a), "nodes_qira": len(b), "differences": d, "unet": g("UNETLoader"), "lora": [{k: v for k, v in x.items() if k != "model"} for x in g("LoraLoaderModelOnly")], "clip": g("CLIPLoader"), "vae": g("VAELoader"),
     "samplers": sorted({x["sampler_name"] for x in g("KSamplerSelect")}), "steps": sorted({x["steps"] for x in g("Flux2Scheduler")}), "seeds": sorted({x["noise_seed"] for x in g("RandomNoise")}), "passes": len(g("SamplerCustomAdvanced"))}
json.dump(r, open(sys.argv[3], "w"), indent=1); print(json.dumps(r)[:1500]); ok = len(a) == len(b) and {x["class"] for x in d} <= {"LoadImage", "StringConstantMultiline"} and len(d) == 2
print("JOB_PROOF_OK" if ok else "JOB_PROOF_CHECK", len(d), "differences")

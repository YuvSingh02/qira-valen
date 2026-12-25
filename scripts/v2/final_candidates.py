#!/usr/bin/env python3
"""Copies the final V2 candidates into one new folder with manifest and checksums. Sources are only read.   final_candidates.py"""
import json, shutil, hashlib, time
from pathlib import Path
from PIL import Image
Q = Path("/workspace/qira_v2"); O = Q / "dataset/final_v2_candidates"; (O / "images").mkdir(parents=True, exist_ok=True); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); C = json.loads(Path("configs/v2_final_candidates.json").read_text()); R = []
for x in C["images"]:
    s = sorted(Q.glob(f"face_refs/**/{x['source'][4:]}.png"))[0] if x["source"].startswith("REF:") else Q / x["source"]; f = O / "images" / f"{x['id']}.png"; assert not f.exists() or sha(f) == sha(s), f; shutil.copyfile(s, f); Image.open(f).convert("RGB").load(); assert sha(f) == sha(s); R.append(dict(x, source=str(s.relative_to(Q)), size=list(Image.open(f).size), sha256=sha(f)))
assert len({r["sha256"] for r in R}) == len(R), "exact duplicate"; extra = {p.stem for p in (O / "images").glob("*.png")} - {r["id"] for r in R}; assert not extra, extra
(O / "manifest.json").write_text(json.dumps(dict(status=C["status"], made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), licence="contains FLUX.2 Klein 9B output: non-commercial (Q-R1, Q-R3), private evaluation only", images=R, left_out=C["left_out"]), indent=1)); (O / "SHA256SUMS").write_text("".join(f"{r['sha256']}  images/{r['id']}.png\n" for r in R)); print("FINAL_SET", len(R), "unique", len({r["sha256"] for r in R}))

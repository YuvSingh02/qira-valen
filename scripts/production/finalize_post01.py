#!/usr/bin/env python3
"""Post 01: selected originals, 1080 x 1350 exports (exact 4:5 scale, no stretch, no retouching), contact sheet, aligned faces, settings. Run with the dlib environment (cv2 + dlib)."""
import hashlib, json, os, shutil
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[2]; c = json.load(open(R / "configs/post01_malibu.json")); W = Path(c["work"]); D = W / "deliver"; shutil.rmtree(D, ignore_errors=True); man = {x["id"]: x for x in json.load(open(W / "manifest.json"))}
SEL = [("S01_a1", "cover", "pass"), ("S02_a3", "walking", "pass"), ("S03_a2", "the_place", "pass"), ("S04_a3", "selfie", "alternate: no fisheye"), ("S05_a2", "quiet_portrait", "pass"), ("S06_a2", "beach_bag", "pass"), ("S07_a2", "looking_back", "pass"), ("S08_a2", "laugh", "pass")]
for d in ("originals_selected", "originals_all_attempts", "exports_1080x1350", "sheets", "settings"): (D / d).mkdir(parents=True)
for x in man.values(): assert hashlib.sha256((W / "png" / x["file"]).read_bytes()).hexdigest() == x["sha256"]; shutil.copyfile(W / "png" / x["file"], D / "originals_all_attempts" / x["file"])
th, F = [], cv2.FONT_HERSHEY_SIMPLEX
for n, (i, t, v) in enumerate(SEL, 1):
    a = cv2.imread(str(W / "png" / man[i]["file"])); assert a.shape == (1280, 1024, 3); shutil.copyfile(W / "png" / man[i]["file"], D / "originals_selected" / f"{n:02d}_{t}.png"); b = cv2.resize(a, (1080, 1350), interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(str(D / "exports_1080x1350" / f"{n:02d}_{t}.jpg"), b, [cv2.IMWRITE_JPEG_QUALITY, 95]); th.append((n, i, t, v, cv2.resize(a, (480, 600), interpolation=cv2.INTER_AREA)))
def save(Z, p):
    for q in range(94, 40, -2):
        cv2.imwrite(str(p), Z, [cv2.IMWRITE_JPEG_QUALITY, q])
        if os.path.getsize(p) < 545000: return
Z = np.full((2 * 640 + 6, 4 * 486 - 6, 3), 255, np.uint8)
for k, (n, i, t, v, s) in enumerate(th): y, x = k // 4 * 643, k % 4 * 486; Z[y + 36:y + 636, x:x + 480] = s; cv2.putText(Z, f"{n:02d} {t.replace('_', ' ')}" + ("" if v == "pass" else "  (alternate)"), (x + 4, y + 25), F, .72, (0, 0, 0) if v == "pass" else (0, 0, 200), 2, cv2.LINE_AA)
save(Z, D / "sheets/contact_sheet.jpg")
src = (R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0]; exec(src)      # same alignment as the Instagram test
m = next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png")); _, mf, me, _, _ = face(m); cells = [("APPROVED V2 MASTER", mf)]; res = {}
for i, x in sorted(man.items()):
    if not x["character"]: continue
    _, f, e, how, h = face(Path(c["work"]) / "png" / x["file"]); d = None if e is None else round(float(np.linalg.norm(e - me)), 3); res[i] = dict(view=how, face_px=round(h), distance_to_v2_master=d); s = next((n for n, q in enumerate(SEL, 1) if q[0] == i), None)
    if s: cells.append((f"{s:02d} {how} {d:.2f}", f))
Z = np.full((2 * 436, 4 * 346 - 6, 3), 255, np.uint8)
for k, (t, f) in enumerate(cells): y, x = k // 4 * 436, k % 4 * 346; Z[y + 32:y + 432, x:x + 340] = f; cv2.putText(Z, t, (x + 4, y + 23), F, .62, (0, 0, 190) if k == 0 else (0, 0, 0), 1, cv2.LINE_AA)
save(Z, D / "sheets/faces_vs_master.jpg"); json.dump(res, open(D / "settings/face_distances.json", "w"), indent=1); shutil.copy(R / "configs/post01_malibu.json", D / "settings/prompts_seeds_settings.json"); shutil.copy(Path(c["work"]) / "manifest.json", D / "settings/manifest.json"); shutil.copytree(Path(c["work"]) / "run/sent", D / "settings/sent_jobs"); shutil.copytree(Path(c["work"]) / "wf", D / "settings/workflows"); json.dump([dict(slide=n, attempt=i, name=t, result=v) for n, (i, t, v) in enumerate(SEL, 1)], open(D / "settings/selection.json", "w"), indent=1)
P = [p for p in sorted(D.rglob("*")) if p.is_file()]; (D / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(D)}\n" for p in P)); print("FINAL_OK", len(P), "files |", {k: v["distance_to_v2_master"] for k, v in res.items()}); print([(p.name, os.path.getsize(p)) for p in sorted((D / "exports_1080x1350").iterdir())])

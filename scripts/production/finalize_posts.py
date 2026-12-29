#!/usr/bin/env python3
"""Posts 02-08: one folder per post with originals, 1080 x 1350 exports (exact 4:5 scale, no retouching), contact sheet, aligned faces, settings. configs/posts02_08_selection.json: {"P02": [[attempt id, "pass"|"alternate"|"fail", note] x 8]}. Failed slides get no export and stay marked."""
import hashlib, json, os, shutil
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[2]; c = json.load(open(R / "configs/posts02_08.json")); W = Path(c["work"]); D = W / "deliver"; shutil.rmtree(D, ignore_errors=True); man = {x["id"]: x for x in json.load(open(W / "manifest.json"))}; S = json.load(open(R / "configs/posts02_08_selection.json")); F = cv2.FONT_HERSHEY_SIMPLEX
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(Z, p):
    for q in range(94, 40, -2):
        cv2.imwrite(str(p), Z, [cv2.IMWRITE_JPEG_QUALITY, q])
        if os.path.getsize(p) < 545000: return
exec((R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0]); W = Path(c["work"])      # face(): same alignment as before
_, mf, me, _, _ = face(next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png"))); allf = {}
for P, sel in S.items():
    n = int(P[1:]); T = D / f"Post_{P[1:]}_{c['titles'][str(n)].replace(' ', '_')}"; assert len(sel) == 8
    for d in ("originals_selected", "all_attempts", "exports_1080x1350", "sheets", "settings"): (T / d).mkdir(parents=True)
    mine = [x for x in man.values() if x["post"] == n]; dist = {}; Z = np.full((2 * 640 + 6, 4 * 486 - 6, 3), 255, np.uint8); cells = [("APPROVED V2 MASTER", mf)]
    for x in mine: assert sha(W / "png" / x["file"]) == x["sha256"]; shutil.copyfile(W / "png" / x["file"], T / "all_attempts" / x["file"])
    for x in mine:
        if x["character"]: _, f, e, how, h = face(W / "png" / x["file"]); dist[x["id"]] = dict(view=how, face_px=round(h), distance_to_v2_master=None if e is None else round(float(np.linalg.norm(e - me)), 3)); x["_f"] = f
    for k, (i, v, note) in enumerate(sel):
        x = man[i]; assert x["post"] == n and x["slide"] == k + 1 and v in ("pass", "alternate", "fail"); a = cv2.imread(str(W / "png" / x["file"])); assert a.shape == (1280, 1024, 3)
        if v != "fail":
            shutil.copyfile(W / "png" / x["file"], T / "originals_selected" / f"{k + 1:02d}_{v}.png" if v != "pass" else T / "originals_selected" / f"{k + 1:02d}.png"); cv2.imwrite(str(T / "exports_1080x1350" / (f"{k + 1:02d}.jpg" if v == "pass" else f"{k + 1:02d}_{v}.jpg")), cv2.resize(a, (1080, 1350), interpolation=cv2.INTER_LANCZOS4), [cv2.IMWRITE_JPEG_QUALITY, 95])
        y, q = k // 4 * 643, k % 4 * 486; Z[y + 36:y + 636, q:q + 480] = cv2.resize(a, (480, 600), interpolation=cv2.INTER_AREA); cv2.putText(Z, f"{P} / {k + 1:02d}" + ("" if v == "pass" else f"  ({v})"), (q + 4, y + 25), F, .72, (0, 0, 0) if v == "pass" else (0, 0, 200), 2, cv2.LINE_AA)
        if x["character"] and x.get("_f") is not None: r = dist[i]; cells.append((f"{k + 1:02d} {r['view']} {r['distance_to_v2_master']:.2f}", x["_f"]))
    save(Z, T / "sheets/contact_sheet.jpg"); Z = np.full((2 * 436, 4 * 346 - 6, 3), 255, np.uint8)
    for k, (t, f) in enumerate(cells): y, q = k // 4 * 436, k % 4 * 346; Z[y + 32:y + 432, q:q + 340] = f; cv2.putText(Z, t, (q + 4, y + 23), F, .62, (0, 0, 190) if k == 0 else (0, 0, 0), 1, cv2.LINE_AA)
    save(Z, T / "sheets/faces_vs_master.jpg"); allf.update(dist)
    for x in mine: x.pop("_f", None); shutil.copy(W / "run/sent" / (Path(x["file"]).stem + ".json"), T / "settings"); 
    json.dump(dict({k: v for k, v in c.items() if k not in ("attempts", "titles", "hair")}, title=c["titles"][str(n)], attempts=mine), open(T / "settings/prompts_seeds_settings.json", "w"), indent=1); json.dump(dist, open(T / "settings/face_distances.json", "w"), indent=1); json.dump([dict(slide=k + 1, attempt=i, result=v, note=t) for k, (i, v, t) in enumerate(sel)], open(T / "settings/selection.json", "w"), indent=1)
json.dump(allf, open(D / "face_distances_posts02_08.json", "w"), indent=1); P = [p for p in sorted(D.rglob("*")) if p.is_file()]; (D / "SHA256SUMS_posts02_08").write_text("".join(f"{sha(p)}  {p.relative_to(D)}\n" for p in P)); print("FINAL_OK", len(P), "files | exports", len(list(D.glob("*/exports_1080x1350/*"))))
print({i: allf[i]["distance_to_v2_master"] for s in S.values() for i, v, _ in s if i in allf})

#!/usr/bin/env python3
"""Hair-only edits for the final V2 set (owner request 2026-12-26): at most two attempts each. Only the hair area is redrawn with Klein 4B; the locked face
and everything outside the edit area are written back exactly. Sources are only read.   hair_edits.py ID[:guide] ...  |  hair_edits.py repair"""
import json, sys, time, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation
Q = Path("/workspace/qira_v2"); O = Q / "dataset/hair_edits"; O.mkdir(parents=True, exist_ok=True); (O / "tmp").mkdir(exist_ok=True); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
A2, V1, FR = Q / "dataset/accepted40_v2", Q / "audit/v1/dataset/final_v2/images", Q / "face_refs"
def find(n): r = sorted(Q.glob(f"face_refs/**/{n}.png")); assert r, n; return r[0]
SRC = {"E1": lambda: A2 / "QV2-054.png", "E2": lambda: A2 / "QV2-056.png", "E3": lambda: V1 / "qira_16.png", "E4": lambda: V1 / "qira_19.png", "E5": lambda: V1 / "qira_10.png", "E6": lambda: V1 / "qira_08.png", "E7": lambda: find("left34_2"), "E8": lambda: find("smile_2")}
KEEP = "Edit only the hair in the first image. Everything else stays exactly the same: same woman, same face and expression, same head position, same clothes, same light, same background. "
END = " Natural hairline, individual hair strands, natural skin texture, sharp realistic photo."
NB = " No bangs: her whole forehead and natural hairline are visible, with the same hairline as in the second image."
WB = " Her soft curtain bangs stay exactly as they are."
T = {"E1": "Her dark brown hair is now pulled up into a casual messy bun on top of her head, a few thin loose strands beside the ears, ears and neck visible, no hair on her shoulders." + NB,
     "E2": "Her dark brown hair is now pinned up in a casual messy bun on top of her head, neck and shoulders free of hair, ear visible." + WB,
     "E3": "Her dark brown hair is now perfectly straight and sleek, long smooth lengths falling in front of both shoulders." + WB,
     "E4": "Her dark brown hair is now perfectly straight and sleek with a middle part, long smooth lengths falling behind her shoulder." + NB,
     "E5": "Her dark brown hair is now tied back in a ponytail, smooth at the sides, the tail falling behind her back, ears and neck visible, no hair on her shoulders." + WB,
     "E6": "Her dark brown hair is now tied back tightly in a high ponytail, the tail falling behind her, ear visible, no hair on her shoulders." + NB,
     "E7": "Her dark brown hair is now soaking wet and combed straight back flat against her head, glossy with comb lines, falling behind her neck, ear visible, bare shoulders with blue bikini straps." + NB,
     "E8": "Her dark brown hair is now wet after swimming: damp, heavy and flat on the head, tucked behind both ears and falling behind her shoulders, with damp separated curtain bangs on the forehead. Bare shoulders with blue bikini straps."}
HR = {"bun": "4_messy_bun", "straight": "2_straight_middle_part", "ponytail": "3_high_ponytail", "wet": "5_wet_slicked_back"}
def ras(cs, w, h): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(c, np.int32) for c in cs], 1); return m > 0
def edit(k, start=1.0):
    import body3 as b
    M = json.loads(Path("configs/v2_hair_edits_masks.json").read_text())[k]; n = len(list(O.glob(f"{k}_a?.png"))) + 1; assert n <= 2, (k, "two attempts used"); s = SRC[k](); im = np.asarray(Image.open(s).convert("RGB")).astype(float); h, w = im.shape[:2]; assert [w, h] == M["size"], (w, h)
    ed, lk = ras(M["edit"], w, h), ras(M["lock"], w, h); ed &= ~lk; x0, y0, x1, y1 = M["box"] or (0, 0, w, h); size = (1024, round(1024 * (y1 - y0) / (x1 - x0) / 16) * 16); t = O / "tmp"
    q = lambda a, p: Image.fromarray(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(size, Image.LANCZOS).save(p); f = O / f"{k}_a{n}.png"; q(im, t / f"{f.stem}_i.png"); q(binary_dilation(ed, iterations=6) * 255., t / f"{f.stem}_m.png")
    refs = [t / f"{f.stem}_i.png"]
    if not M["fringe"]: g = O / "tmp" / f"href_{M['style']}.png"; Image.open(next(Q.glob(f"hair_refined/final/*{HR[M['style']]}.png"))).convert("RGB").crop((376, 10, 856, 610)).resize((1024, 1280), Image.LANCZOS).save(g); refs.append(g)
    tx = KEEP + T[k] + END; sd = 2650000 + n * 100 + int(k[1:]); tm = time.time(); b.gen(t / f"{f.stem}_r.png", tx, refs, sd, start, t / f"{f.stem}_i.png", t / f"{f.stem}_m.png", *size)
    r = im.copy(); r[y0:y1, x0:x1] = np.asarray(Image.open(t / f"{f.stem}_r.png").convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)); keep = (~binary_dilation(ed, iterations=10)).astype(float); D = gaussian_filter((im - r) * keep[..., None], (14, 14, 0)) / np.maximum(gaussian_filter(keep, 14), .05)[..., None]; r = r + np.clip(D, -12, 12)     # tone met at the border
    a = np.clip(gaussian_filter(ed.astype(float), 2.2) * 2 - 1, 0, 1) * ed; out = np.clip(np.rint(im * (1 - a[..., None]) + r * a[..., None]), 0, 255).astype(np.uint8); Image.fromarray(out).save(f); d = np.abs(out.astype(int) - im.astype(int)).max(-1)
    rec = dict(id=f.stem, source=s.name, source_sha256=sha(s), style=M["style"], fringe=M["fringe"], attempt=n, model="FLUX.2 klein 4B", steps=4, start=start, seed=sd, prompt=tx, seconds=round(time.time() - tm, 1), locked_face_changed_px=int((d[lk] > 0).sum()), outside_edit_changed_px=int((d[~ed] > 0).sum()), edited_pct=round(100 * float(ed.mean()), 1), sha256=sha(f))
    with open(O / "provenance.jsonl", "a") as g: g.write(json.dumps(rec) + "\n")
    print("MADE", rec["id"], rec["seconds"], rec["locked_face_changed_px"], rec["outside_edit_changed_px"], flush=True)
if __name__ == "__main__":
    for a in sys.argv[1:]: k, *s = a.split(":"); edit(k, float(s[0]) if s else 1.0)
    print("EDITS_DONE", flush=True)

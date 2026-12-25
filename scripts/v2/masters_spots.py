#!/usr/bin/env python3
"""Remove only small dark dots on body skin (and the side cheek); refill keeps local grain. Face/hair of the front are never touched.   masters_spots.py MASTERS/final"""
import sys, json, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion, find_objects, gaussian_filter, label
from masters import rgb, lum, person, X, Y, H, W
def spots(a, name):
    s = gaussian_filter((a[..., 2] - a[..., 0] > 30).astype(float), .8) > .4; L = gaussian_filter(lum(a), 1.0); hair = gaussian_filter(lum(a), 2) < 84; hands = (Y > 1085) & (Y < 1340) & ((np.abs(X - 612) > 255) if name != "side" else (X > 460) & (X < 625))
    z = binary_erosion(person(a) & ~binary_dilation(s, iterations=5) & ~binary_dilation(hair, iterations=8), iterations=8) & ~hands & (Y > (600 if name == "front" else 440)); z &= ~((np.abs(X - 545 if name == "three_quarter" else X - 612) < 45) & (Y > 930) & (Y < 1030)) | (name in ("side", "back"))
    if name == "side": z |= (X > 505) & (X < 585) & (Y > 262) & (Y < 372)
    bh = cv2.morphologyEx(np.clip(L, 0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(float); l, n = label((bh > 11) & z); m = np.zeros((H, W), bool); c = 0
    for i, sl in enumerate(find_objects(l), 1):
        q = l[sl] == i; h, w = q.shape
        if 3 <= q.sum() <= 90 and max(h, w) <= 13 and max(h, w) <= 2.6 * min(h, w) and bh[sl][q].max() > 14: m[sl] |= q; c += 1
    m = binary_dilation(m, iterations=3); f = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), (m * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float); n = np.random.default_rng(3).normal(0, 1, (H, W)); n = gaussian_filter(n, .6); w = gaussian_filter(m.astype(float), .8)[..., None]
    return np.clip(np.rint(a * (1 - w) + (f + (n / n.std() * 2.6)[..., None]) * w), 0, 255).astype(np.uint8), c
if __name__ == "__main__":
    D = Path(sys.argv[1]); R = json.loads((D / "report.json").read_text())
    for n in ("front", "three_quarter", "side", "back"):
        p = D / f"QIRA_V2_master_{n}.png"; o, c = spots(rgb(p), n); Image.fromarray(o).save(p); R[n].update(dots_removed=c, sha256=hashlib.sha256(p.read_bytes()).hexdigest()); print(n, c)
    (D / "report.json").write_text(json.dumps(R, indent=1)); print("SPOTS_DONE")

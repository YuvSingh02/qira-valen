#!/usr/bin/env python3
"""Refine the approved hairstyle references. Locked face, forehead shape and body never change; the wavy master is not opened for writing.
  hair_refine.py temple|styles|final FRONT PLATE HAIRDIR OUT [picks]"""
import sys, json, hashlib
from pathlib import Path
_a = sys.argv[:]; sys.argv = [_a[0], "none", _a[2], _a[3], _a[4]]
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, binary_erosion, binary_closing, distance_transform_edt as edt, gaussian_filter
import hair_test as T, masters as M
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
cmd, HD, O = _a[1], Path(_a[4]), Path(_a[5]); O.mkdir(parents=True, exist_ok=True); F, P, PROT, FORE, HC = T.F, T.P, T.PROT, T.FORE, T.HC; BOX, SIZE = T.BOX, T.SIZE
NAME = {2: "2_straight_middle_part", 3: "3_high_ponytail", 4: "4_messy_bun", 5: "5_wet_slicked_back"}
def src(n):
    p = HD / "final" / f"QIRA_V2_hair_{NAME[n]}.png"; return rgb(p if p.exists() else p.with_suffix(".webp"))
FACE = poly(T.FACE, .1) > .5; soft = lambda m, s=1.5: gaussian_filter(np.asarray(m, float), s)
SKINREF = T.nb(F, (PROT & (Y > 240)).astype(float), 4)
# ---- shared repairs
TL = [(528, 178), (556, 178), (562, 206), (572, 214), (560, 224), (548, 236), (538, 249), (530, 262), (520, 262), (519, 236), (521, 205)]; TR = [(662, 215), (676, 216), (690, 228), (694, 244), (688, 250), (680, 236), (668, 226)]
def temple_guide(a):
    """even skin at both temples, tapered brow ends, a few baby hairs along the approved hairline"""
    ok = ((a[..., 0] - a[..., 2] > 34) & (lum(a) > 112) & (Y > 165) & (Y < 300) & ~((X > 519) & (X < 560) & (Y > 200) & (Y < 262)) & (X > 512) & (X < 712)); ok = binary_erosion(ok, iterations=2).astype(float); sk = T.nb(a, ok, 16)
    zl = poly(TL, 2.5) * (1 - soft(PROT, 1)); z = np.maximum(zl, poly(TR, 2.0) * (1 - soft(PROT, 1))); hair = soft((lum(gaussian_filter(a, (1, 1, 0))) < 82) & ((X < 531) | (X > 694)), 1.2); g = over(a, zl * (1 - hair), sk + (a - gaussian_filter(a, (2, 2, 0))) * .5); br = np.array([84., 62., 50.])
    return g, z
def jaw(a):
    """clean antialiased jaw edge outside the locked pixels"""
    d = edt(~FACE); band = (Y > 300) & (Y < 380) & (d < 6) & ~PROT; far = ((d > 7) & (d < 16)).astype(float); left, right = (X < 613), (X >= 613); bg = np.where(left[..., None], T.nb(a, far * left, 3.5), T.nb(a, far * right, 3.5)); al = np.clip(1.5 - d / 1.5, 0, 1); al = np.where(FACE, 1, al); v = SKINREF * al[..., None] + bg * (1 - al[..., None]); w = soft(band, .7) * band; return over(a, w, v)
SUIT = (F[..., 2] - F[..., 0] > 60) & (Y > 640) & (Y < 800)
def straps(a):
    s = (a[..., 2] - a[..., 0] > 40) & (Y > 440) & (Y < 652); s &= np.abs(a - F).max(-1) > 0; w = soft(s, 1.0) * binary_dilation(s, iterations=1) * (np.abs(a - F).max(-1) > 0); l = lum(a); k = float(lum(F)[SUIT & (Y < 730)].mean() / l[s].mean()) if s.sum() > 50 else 1; x = np.clip(l * min(k, 1.0), 5, 200); L = lum(F)[SUIT]; V = F[SUIT]; mid, col = [], []
    for p in range(30, 120, 10):
        q = (L >= p) & (L < p + 10)
        if q.sum() > 80: mid.append(p + 5); c = V[q].mean(0); col.append(c / (c @ [.299, .587, .114]))
    return over(a, w, x[..., None] * np.stack([np.interp(x, mid, np.array(col)[:, i]) for i in range(3)], -1)), k
def grain(a, m, s): n = np.random.default_rng(s).normal(0, 1, (H, W)); n = gaussian_filter(n, .55); n -= gaussian_filter(n, 1.2); return a + (n / n.std() * 1.7 * m)[..., None]
def lockback(a, b, m): r = np.where((m > 0)[..., None], a, b); r[PROT] = F[PROT]; return r
# ---- hand-built strand painting (drawn at 4x, reduced), used as guide or for the few fine hairs
def strands(a, lines, box):
    """lines: (points Nx2, colour rgb, width px, opacity); each tapers to its tip"""
    x0, y0, x1, y1 = box; k = 4; h, w = (y1 - y0) * k, (x1 - x0) * k; col = cv2.resize(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); col = np.clip(col, 0, 255).astype(np.uint8); org = col.copy()
    for op in sorted({l[3] for l in lines}):
        lay = col.copy()
        for pts, c, wd, o in lines:
            if o != op: continue
            p = (np.asarray(pts, float) - (x0, y0)) * k; n = len(p)
            for i in range(n - 1): cv2.line(lay, tuple((p[i] * 16).astype(int).tolist()), tuple((p[i + 1] * 16).astype(int).tolist()), tuple(float(v) for v in c), max(1, int(round(wd * k * (1 - .75 * max(0, i / n - .55) / .45)))), cv2.LINE_AA, 4)
        col = cv2.addWeighted(lay, op, col, 1 - op, 0)
    d = (col.astype(np.float32) - org.astype(np.float32)); r = a.copy(); r[y0:y1, x0:x1] += cv2.resize(d, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); return r
def along(P_, n):
    P_ = np.asarray(P_, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; t = np.linspace(0, s[-1], n); q = np.stack([np.interp(t, s, P_[:, j]) for j in (0, 1)], 1); return gaussian_filter(q, (n / 40, 0), mode="nearest")
def brows(a):
    """replace the thin brow ends by short soft hairs that taper"""
    R = np.random.default_rng(5); ls = []
    for pts, w, n in (([(563, 221.5), (556, 224), (549, 228.5), (543, 234)], 5.0, 75), ([(664, 220.5), (671, 223.5), (679, 229), (687, 237)], 5.4, 85)):
        q = along(pts, 60); s = 1 if pts[0][0] > 613 else -1
        for _ in range(n):
            t = R.random() ** 1.25; i = int(t * 50); off = R.normal(0, .30) * w * (1 - t) ** .7; d = q[min(i + 6, 59)] - q[i]; d /= np.hypot(*d); nrm = np.array([-d[1], d[0]]); st = q[i] + nrm * off; L = R.uniform(3.2, 5.6) * (1 - .35 * t); e = d + nrm * (-off * .10); ls.append(([st, st + e * L * .5, st + e * L], np.array([72., 53., 44.]) * R.uniform(.85, 1.25), .55, [.30, .42][R.integers(2)] if t < .75 else .22))
    return strands(a, ls, (530, 205, 700, 250))
def babyhair(a):
    """subtle fine hairs that start inside the real hairline and bend back along it"""
    R = np.random.default_rng(9); L_ = gaussian_filter(lum(a), 1); ls = []
    for _ in range(120):
        th = R.uniform(-1.62, 1.62); d = np.array([np.sin(th), -np.cos(th)]); c = None
        for r in range(30, 125):
            p = np.array([613., 215.]) + d * r
            if L_[int(p[1]), int(p[0])] < 88: c = p; break
        if c is None or c[1] > 245 or (abs(d[0]) > .9 and c[1] > 232): continue
        s = 1 if d[0] > 0 else -1; tg = np.array([s * -d[1], s * d[0]]); L = R.uniform(4, 9); st = c + d * R.uniform(1, 4); mid = c - d * L * .35 + tg * R.uniform(.5, 2); en = c - d * L * .5 + tg * R.uniform(3, 7); ls.append((along([st, mid, en], 12), np.array([80., 60., 49.]) * R.uniform(.9, 1.3), .42, [.18, .28, .36][R.integers(3)]))
    return strands(a, ls, (500, 90, 726, 270))
HAIRPTS = [(531, 236), (537, 208), (542, 182), (556, 160), (580, 146), (613, 141), (646, 146), (670, 160), (683, 182), (688, 206), (693, 230)]
def edgefix(a):
    """dark dots along the jaw edge outside the locked pixels"""
    b = cv2.morphologyEx(np.clip(lum(a), 0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); d = edt(~FACE); z = binary_dilation((b > 9) & (d < 7) & (Y > 300) & (Y < 392), iterations=1) & ~PROT; return np.where(z[..., None], cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), (z * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(float), a)
def shared(n, tb, mt):
    """temple repair + brow ends + straps + jaw edge, the same pixels in every style where hair does not cover them"""
    a = src(n); B3 = src(3); own = np.zeros((H, W))
    if n != 3: df = lum(gaussian_filter(a, (1, 1, 0))); own = soft(binary_dilation((df < 92) & (Y < 300) & ((X < 536) | (X > 690)), iterations=2), 1.2)
    r = over(a, (mt > 0) * (1 - own), tb); r = brows(r); r, k = straps(r); r = cheekfix(edgefix(r)); r[PROT] = F[PROT]; return r
def cheekfix(a):
    """thin brown line at the outer right cheek, outside the locked pixels"""
    b = cv2.morphologyEx(np.clip(gaussian_filter(lum(a), .7), 0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))); z = binary_dilation((b > 3.5) & (X > 680) & (X < 703) & (Y > 236) & (Y < 306) & (lum(a) > 95), iterations=2) & ~PROT; f = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), (z * 255).astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(float); return grain(np.where(z[..., None], f, a), z.astype(float), 21)
def two(o, i, u, n):
    """flow line between an outer and an inner border curve"""
    return along(o, n) * (1 - u) + along(i, n) * u
def straight_guide(clean):
    """soft long straight hair from a middle part: overlapping locks, uneven light, tapered ends"""
    R = np.random.default_rng(31); ls = []; fill = []
    for s in (-1, 1):
        O_ = [(613, 86), (582, 90), (548, 104), (520, 134), (503, 178), (495, 240), (488, 330), (481, 430), (476, 530), (474, 640)]; I_ = [(613, 139), (600, 143), (578, 157), (552, 186), (536, 224), (527, 268), (532, 322), (547, 372), (557, 440), (556, 636)]
        if s > 0: O_ = [(1226 - x + 3, y) for x, y in O_]; I_ = [(1226 - x + 1, y) for x, y in I_]
        fill.append(np.r_[along(O_, 80)[:74], along(I_, 80)[:74][::-1]]); K = 26; cb = R.uniform(.55, 1.5, K); ph = R.uniform(0, 6.3, K); am = R.uniform(1.0, 3.6, K); en = R.uniform(.90, 1.0, K)
        for j in range(900):
            u = R.random(); k = min(int(u * K), K - 1); q = two(O_, I_, u, 70); t = np.linspace(0, 1, 70); q[:, 0] += am[k] * np.sin(t * 7 + ph[k]) * t ** 1.5 + (R.normal(0, 1.6)) * t; q = q[:int(70 * en[k] * R.uniform(.93, 1.0))]; ls.append((q, HC * cb[k] * R.uniform(.65, 1.6), R.uniform(.5, 1.3), [.35, .55][R.integers(2)]))
        for j in range(26): u = R.choice([-.02, 1.02]) + R.normal(0, .03); q = two(O_, I_, u, 70); q[:, 0] += R.normal(0, 4) * np.linspace(0, 1, 70) ** 2; a0 = R.integers(15, 45); ls.append((q[a0:a0 + R.integers(15, 25)], HC * 1.3, .4, .35))
    m = np.zeros((H, W))
    for f in fill: m = np.maximum(m, poly([tuple(p) for p in f], 1.6))
    m = np.maximum(m, poly([(603, 85), (627, 85), (622, 141), (607, 141)], 1.2)); m = m * np.clip((655 - Y + 14 * np.sin(X / 5.3) + 9 * np.sin(X / 2.1)) / 34, 0, 1); g = over(clean, m, HC * .72); sh = soft(m, 7) * (1 - m) * BODYZ; g = g * (1 - .28 * sh)[..., None]; g = strands(g, ls, (430, 60, 800, 680)); pl = np.exp(-((X - 614.5 - .6 * np.sin(Y / 6)) / 1.1) ** 2) * (Y > 88) * (Y < 140); g = over(g, pl * .55, np.array([150., 112., 90.])); band = np.exp(-((Y - 165) / 26) ** 2) * .38 + np.exp(-((Y - 400) / 70) ** 2) * .16; g = g * (1 + band * m)[..., None]; g[PROT] = F[PROT]; return g, m
BODYZ = T.BODY
def wet_guide(base, clean):
    """wet hair combed back: continuous glossy locks on the scalp and, behind the neck, without gaps"""
    R = np.random.default_rng(41); ls = []; hl = along(HAIRPTS, 300); ol = along([(519, 258), (513, 225), (512, 190), (521, 150), (546, 112), (578, 92), (613, 86), (648, 92), (680, 112), (705, 150), (714, 190), (713, 225), (707, 258)], 300)
    cp = poly([tuple(p) for p in np.r_[ol[::6], hl[::-6]]], 1.5); g = over(clean, cp, HC * .55); bl = poly([(530, 292), (521, 330), (513, 392), (505, 462), (566, 462), (572, 372), (545, 340)], 1.6); br = poly([(698, 292), (706, 330), (714, 392), (722, 462), (662, 462), (656, 372), (682, 340)], 1.6); bk = np.maximum(bl, br) * (1 - T.BODY) * (1 - soft(FACE, .8)); ear = (T.isk0(base) & (Y > 235) & (Y < 306) & ((X < 532) | (X > 694))).astype(float); bk = bk * (1 - soft(ear, 1)); g = over(g, bk, HC * .5)
    K = 44; cb = R.uniform(.4, 1.5, K)
    for j in range(1100):
        u = R.random(); i = int(u * 299); k = int(u * K); a, b = hl[i], ol[min(max(int(150 + (i - 150) * R.uniform(.80, .98)), 0), 299)]; m1 = (a + b) / 2 + np.array([-(613 - a[0]) * .05, -3]); v = R.random(); wet = v < .10; c = np.array([150., 146., 146.]) * R.uniform(.6, 1) if wet else HC * cb[k] * R.uniform(.4, 1.5); q = along([a + R.normal(0, 1.2, 2), m1, b], 24); q = q[R.integers(3, 9):R.integers(12, 22)] if wet else q; ls.append((q, c, .5 if wet else R.uniform(.6, 1.3), .35 if wet else .55))
    lk = []
    for s in (-1, 1):
        for j in range(320):
            u = R.random(); x0 = 613 + s * (92 - 34 * u); k = int(u * 9); q = along([(x0 - s * 4, 290), (x0 + s * (3 + k % 3), 370), (x0 + s * (10 - 14 * u + 2 * np.sin(k)), 470)], 40); wet = R.random() < .12; c = np.array([128., 124., 124.]) * R.uniform(.5, 1) if wet else HC * (.5 + .16 * (k % 4)) * R.uniform(.5, 1.5); a0 = R.integers(0, 25) if wet else 0; lk.append((q[a0:a0 + 13] if wet else q, c, .6 if wet else 1.3, .35 if wet else .55))
    h = strands(over(clean, np.ones((H, W)) * 1.0, HC * .5), lk, (480, 270, 746, 480)); g = over(g, bk, h); g = strands(g, ls, (496, 70, 730, 280)); inner = soft(binary_erosion(FORE, iterations=3) | PROT, 1.0); g = over(g, inner, base); g[PROT] = F[PROT]; return g, np.maximum(cp, bk), bk
PT = poly([(566, 104), (556, 4), (720, 2), (855, 50), (855, 464), (728, 457), (684, 446), (667, 430), (663, 402), (664, 380), (683, 354), (698, 320), (704, 304), (719, 296), (720, 240), (716, 196), (706, 150), (690, 116)], 1.5) * (1 - PROT)
def no_tail(b3):
    """ponytail removed, right ear kept whole, head outline clean"""
    a = bunfix(over(b3, PT * (1 - T.BODY * (Y > 440)), P)); a = np.where(((X > 706) & (X < 740) & (Y > 226) & (Y < 316))[..., None], P, a); a = over(a, poly([(700, 252), (707, 251.5), (714, 241.5), (720.5, 238), (724, 242), (724, 254), (722, 270), (718, 286), (712, 299.5), (706, 303), (700, 301)], .8), b3)
    er = poly([(702, 256), (707, 251.5), (714, 241.5), (720.5, 238), (724, 242), (724, 254), (722, 270), (718, 286), (712, 299.5), (706, 303), (702, 300)], 1.2); x = lum(a); c0 = SKINREF[330, 700] / (SKINREF[330, 700] @ [.299, .587, .114]); a = over(a, er * .5, (x * 1.12 + 6)[..., None] * c0)
    rim = (T.SKULL < .35) & (Y < 236) & (Y > 60) & (X > 640) & (lum(a) < 128); return over(a, np.clip(soft(rim, 1) * 1.6, 0, 1) * (T.SKULL < .4), P)
def temple_final(a):
    """even skin with the real grain of the forehead beside it; no generation needed"""
    g, z = temple_guide(a); hp = a - gaussian_filter(a, (2.2, 2.2, 0)); q = hp[152:192, 580:644]; q = np.stack([np.block([[q[..., i], q[:, ::-1, i]], [q[::-1, :, i], q[::-1, ::-1, i]]]) for i in range(3)], -1); t = np.tile(q, (H // 80 + 1, W // 128 + 1, 1))[:H, :W]; return over(a, z, gaussian_filter(g, (.6, .6, 0)) + t * .8), z
def tailfix(a):
    """skin-coloured gaps between the lower tail strands become dark hair"""
    z = soft((X > 690) & (X < 775) & (Y > 300) & (Y < 458) & (a[..., 0] - a[..., 2] > 26) & (lum(a) > 70) & (edt(~FACE) > 8) & (T.BODY < .4) & ~((X < 722) & (Y < 306)), .8); near = soft(binary_closing((lum(a) < 60) & (X > 690) & (Y > 300), iterations=4), 1); return over(a, np.clip(z * 1.6, 0, 1) * near, HC * 1.25)
def bunfix(a):
    """dark sliver behind the right jaw becomes wall"""
    z = soft((X > 684) & (X < 708) & (Y > 303) & (Y < 372) & (edt(~FACE) > 2.0) & ((lum(a) < 135) | (lum(a) > 170)) & ((Y > 309) | ((X < 701) & (lum(a) < 80))), 1.0) * ~PROT; return over(a, np.clip(z * 1.8, 0, 1), P)
def tone(r, zone, k=.8):
    """hair colour follows the master's own dark brown; light and shadow of every strand stay"""
    x = lum(r); u = x[..., None] * np.stack([np.interp(x, T._mid, T._col[:, i]) for i in range(3)], -1); return over(r, zone * k, u)
def post(n, r, clean, g, m, h):
    """the render itself is kept; only hair colour and, for wet hair, bright gaps behind the neck are corrected"""
    x = gaussian_filter(lum(r), .8); skin = (r[..., 0] - r[..., 2] > 24) & (x > 88)
    ear = soft(binary_dilation((r[..., 0] - r[..., 2] > 18) & (np.abs(X - 613) > 86) & (np.abs(X - 613) < 116) & (Y > 234) & (Y < 308), iterations=1), .8)
    if n == 2: core = binary_erosion(h > .5, iterations=5) & ~((np.abs(X - 613) < 108) & (Y > 268) & (Y < 316) & (np.abs(X - 613) > 78) & skin); z = soft(core | ((x < 92) & ~skin), 1.5); r = tone(r, z * (1 - soft(PROT, 1)) * ~((clean[..., 2] - clean[..., 0] > 40) & (r[..., 2] - r[..., 0] > 48)))
    else:
        core = binary_erosion(h > .5, iterations=4) & (Y > 306); gap = binary_dilation(core & (x > 62), iterations=2) & core; r = over(r, soft(gap, .9), g * .9); scalp = (Y < 262) & (T.SKULL > .4) & ~binary_erosion(FORE, iterations=2); z = soft(((x < 112) & ~skin & (r[..., 2] - r[..., 0] < 40)) & (scalp | (Y > 262) | (T.SKULL < .4)), 1.2); r = tone(r, z * (1 - soft(PROT, 1)) * (1 - ear), .75)
    if n == 2:
        zz = soft(core & (Y < 640), 1.5); x = lum(r); y = np.where(x > 104, 104 + (x - 104) * .62, x); r = over(r, zz, r * (.75 * y / np.maximum(x, 1))[..., None])                     # pale streaks and sparkle calmed, strands kept
        gap = binary_dilation((r[..., 0] - r[..., 2] < 34) & (lum(r) > 98) & (X > 654) & (X < 686) & (Y > 352) & (Y < 424) & (edt(~FACE) > 1.5) & ~PROT, iterations=3) & ~PROT; f = cv2.inpaint(np.clip(r, 0, 255).astype(np.uint8), (gap * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float); r = np.where(gap[..., None], grain(f, gap.astype(float), 8), r)          # pale sliver inside the neck edge
        q = np.random.default_rng(6); e = gaussian_filter(q.normal(0, 1, W), .8); e2 = gaussian_filter(q.normal(0, 1, W), 3.5); ye = 598 - 5 * np.abs(e / e.std()) - 6 * np.abs(e2 / e2.std()); cut = np.clip((Y - ye[None]) / 11, 0, 1) ** 1.3 * (Y > 560); r = over(r, cut, clean)          # uneven natural ends
    if n == 5: c1 = gaussian_filter(clean, (5, 5, 0)); c1 = c1 / np.maximum(lum(c1), 1)[..., None]; tz = soft((X > 526) & (X < 556) & (Y > 168) & (Y < 258) & (gaussian_filter(lum(r), 1) > 104) & (lum(clean) > 100), 1.5); r = over(r, tz * .9, lum(r)[..., None] * c1)                      # temple skin keeps the face tone
    d = np.abs(gaussian_filter(r, (1.5, 1.5, 0)) - gaussian_filter(clean, (1.5, 1.5, 0))).max(-1); same = gaussian_filter(binary_erosion((d < 34) & (lum(clean) > 95) & (Y > 440) & ~(binary_dilation(h > .4, iterations=3) & (Y < 585)), iterations=2).astype(float), 2); r = over(r, np.clip(same * 1.3, 0, 1), clean)       # chest, shoulders and neck: original skin wherever no hair covers it
    return lockback(over(clean, (m > 0) * 1.0, r), clean, m)
STX = {2: "Her hair is long, straight and healthy dark brown with a middle part and no bangs. Real straight hair with natural movement: thousands of fine individual strands, soft uneven locks, slight bends, a few flyaways, tapered natural ends, soft window light on the hair. It falls in front of both shoulders to the chest. The forehead between the two sides is bare.",
       5: "Her dark brown hair is soaking wet after a swim and combed straight back from the hairline, dense wet strands lying close together with fine comb lines and small soft wet highlights, no gaps; behind her neck it hangs down in heavy wet locks. No bangs. The whole forehead and natural hairline are visible, both ears are visible."}
if __name__ == "__main__" and cmd == "temple":
    B = src(3); g, z = temple_guide(B); hairband = np.maximum(poly([(516, 150), (545, 138), (556, 160), (540, 190), (536, 262), (514, 262)], 3), poly([(690, 150), (712, 160), (712, 262), (694, 262), (688, 200), (676, 165)], 3)); m = np.maximum(z, hairband * .999) * (1 - soft(PROT, 1)); m[PROT] = 0; png(g, O / "g_temple.png"); png(m * 255., O / "m_temple.png"); bx = (500, 128, 726, 320); ps = [O / "g_temple.png"]
    pr = "Extreme close-up photograph of a 25 year old woman's forehead, temples and eyes, hair pulled back. Keep everything as it is. Even natural skin with real pores at both temples, a few fine soft baby hairs along the natural hairline, no smudge, no bangs. Soft daylight from the left. Photorealistic, true-to-life colour."
    for i, (sd, t) in enumerate(((2613401, .72), (2613402, .82), (2613403, .88), (2613404, .92), (2613405, .95))):
        p = O / f"temple_{'abcde'[i]}.png"; M.crop_gen(p, B, g, m, bx, [], pr, sd, t, (1136, 960)); T.S0 = B; r = T.membrane(rgb(p), m); r = lockback(grain(r, m, 4), B, m); png(r, p); ps.append(p)
    S = Image.new("RGB", (3 * 760, 2 * 652)); [S.paste(Image.open(q).crop(bx).resize((754, 641), Image.LANCZOS), (i % 3 * 760, i // 3 * 652)) for i, q in enumerate(ps)]; S.save(O / "round_temple.jpg", quality=90); print("TEMPLE_DONE")

if __name__ == "__main__" and cmd == "styles":
    tb, mt = temple_final(src(3)); b3 = shared(3, tb, mt); clean = no_tail(b3); png(clean, O / "clean.png"); png(tailfix(babyhair(b3)), O / "r3.png"); png(bunfix(shared(4, tb, mt)), O / "r4.png"); ps = [O / "r3.png", O / "r4.png"]
    g2, h2 = straight_guide(clean); m2 = soft(binary_dilation(h2 > .3, iterations=9), 2); g5, h5, bk = wet_guide(b3, clean); m5 = soft(binary_dilation(h5 > .3, iterations=8), 2) * (1 - soft(binary_erosion(FORE, iterations=5) | PROT, 1.5)); m2 = m2 * (1 - soft(PROT, 1)); m2[PROT] = 0; m5[PROT] = 0
    for n, g, m in ((2, g2, m2), (5, g5, m5)):
        png(g, O / f"g{n}.png"); png(m * 255., O / f"m{n}.png"); ps.append(O / f"g{n}.png")
        for i, t in enumerate((.984, .986, .985) if n == 2 else (.96, .97, .965)):
            p = O / f"s{n}_{'abc'[i]}.png"; M.crop_gen(p, clean, g, m, BOX, [], T.BASE + STX[n] + T.END, 2613500 + n * 10 + i, t, SIZE); a = post(n, rgb(p), clean, g, m, h2 if n == 2 else bk); png(a, p.with_name(p.stem + "_f.png")); ps.append(p.with_name(p.stem + "_f.png"))
    S = Image.new("RGB", (4 * 484, 3 * 724)); [S.paste(Image.open(q).convert("RGB").crop(BOX), (i % 4 * 484, i // 4 * 724)) for i, q in enumerate([ps[0], ps[1], ps[2], ps[6], *ps[3:6], ps[6], *ps[7:]])]; S.save(O / "round_styles.jpg", quality=91); print("STYLES_DONE")

if __name__ == "__main__" and cmd == "final":                                    # final S2 S5 ; no generation
    import shutil
    D = O / "final"; D.mkdir(exist_ok=True); tb, mt = temple_final(src(3)); b3 = shared(3, tb, mt); clean = no_tail(b3); g2, h2 = straight_guide(clean); m2 = soft(binary_dilation(h2 > .3, iterations=9), 2) * (1 - soft(PROT, 1)); m2[PROT] = 0
    g5, h5, bk = wet_guide(b3, clean); m5 = soft(binary_dilation(h5 > .3, iterations=8), 2) * (1 - soft(binary_erosion(FORE, iterations=5) | PROT, 1.5)); m5[PROT] = 0
    new = {2: post(2, rgb(O / f"s2_{_a[6]}.png"), clean, g2, m2, h2), 3: tailfix(babyhair(b3)), 4: bunfix(shared(4, tb, mt)), 5: post(5, rgb(O / f"s5_{_a[7]}.png"), clean, g5, m5, bk)}; A, B, REP = {}, {}, {}; q1 = D / "QIRA_V2_hairref_1_original_wavy.png"; shutil.copyfile(_a[2], q1); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    A[1] = B[1] = np.asarray(Image.open(q1).convert("RGB")); REP["original_wavy"] = dict(sha256=sha(q1), byte_identical_to_front_master=sha(q1) == sha(_a[2])); m3 = rgb(HD / "mask_total_3.png")[..., 0] > 0; suit = F[SUIT & (Y < 730)].mean(0); core = binary_erosion(FORE, iterations=8) & ~FACE
    for n in (2, 3, 4, 5):
        em = m3.copy()
        if n != 3: em |= rgb(HD / f"mask_style_{n}.png")[..., 0] > 0
        if n == 2: em |= m2 > 0
        if n == 5: em |= m5 > 0
        em &= ~PROT; a = np.clip(np.rint(new[n]), 0, 255).astype(np.uint8); a[~em] = F[~em].astype(np.uint8); q = D / f"QIRA_V2_hairref_{NAME[n]}.png"; Image.fromarray(a).save(q); a = np.asarray(Image.open(q)); A[n] = a; B[n] = src(n).astype(np.uint8); d = np.abs(a.astype(int) - F.astype(int)).max(-1); st = lambda v: [round(float(t), 1) for t in v[((v[..., 2].astype(int) - v[..., 0]) > 40) & (Y > 470) & (Y < 600)].mean(0)]
        ys = np.where((d > 0).any(1))[0].max(); REP[NAME[n][2:]] = dict(sha256=sha(q), size=[W, H], locked_face_pixels=int(PROT.sum()), locked_changed_pixels=int((d[PROT] > 0).sum()), locked_max_difference=int(d[PROT].max()), changed_pixels_outside_edit_mask=int((d[~em] > 0).sum()), lowest_changed_row=int(ys), rows_below_identical=int(H - 1 - ys), forehead_max_diff_vs_ponytail=int(np.abs(a.astype(int) - A.get(3, a).astype(int)).max(-1)[core].max()) if n > 3 else None, strap_mean_rgb_before=st(B[n]), strap_mean_rgb_after=st(a), master_top_mean_rgb=[round(float(t), 1) for t in suit], changed_vs_before_pct=round(100 * float((np.abs(a.astype(int) - B[n].astype(int)).max(-1) > 2).mean()), 1))
    (D / "verification.json").write_text(json.dumps(REP, indent=1)); ft = ImageFont.load_default(size=34); L = {1: "1 ORIGINAL WAVY (unchanged)", 2: "2 STRAIGHT", 3: "3 HIGH PONYTAIL", 4: "4 MESSY BUN", 5: "5 WET HAIR"}; im = lambda v, b=None: Image.fromarray(v) if b is None else Image.fromarray(v).crop(b)
    def grid(cols, w, h, out, tags=("BEFORE", "AFTER")):
        S = Image.new("RGB", (len(cols) * (w + 10), len(tags) * (h + 52)), (12, 12, 12)); dr = ImageDraw.Draw(S)
        for i, (t, ims) in enumerate(cols):
            for r_, v in enumerate(ims): S.paste(v.resize((w, h), Image.LANCZOS), (i * (w + 10), r_ * (h + 52) + 48)); dr.text((i * (w + 10) + 8, r_ * (h + 52) + 5), f"{t}  {tags[r_]}", fill=(255, 210, 0), font=ft)
        S.save(out, quality=90)
    bu, bf, bh = (376, 0, 856, 720), (492, 70, 734, 410), (500, 120, 730, 275); N4 = (2, 3, 4, 5); grid([(L[n], [im(B[n], bu), im(A[n], bu)]) for n in N4], 720, 1080, D / "sheet_1_before_after.jpg"); grid([(L[n], [im(B[n], bf), im(A[n], bf)]) for n in N4], 726, 1020, D / "sheet_2_faces_before_after.jpg"); grid([(L[n], [im(B[n], bh), im(A[n], bh)]) for n in N4], 920, 620, D / "sheet_3_temples_and_brows.jpg")
    grid([(L[n], [im(A[n])]) for n in (1, *N4)], 760, 1070, D / "sheet_4_all_five.jpg", ("",)); df = lambda n: Image.fromarray(np.where(PROT[..., None], np.clip(np.abs(A[n].astype(int) - A[1].astype(int)) * 8, 0, 255), np.clip(np.abs(A[n].astype(int) - A[1].astype(int)) * 2, 0, 255) // 2 + 30).astype(np.uint8)); lk = Image.fromarray(np.where(PROT[..., None], A[1], 20).astype(np.uint8))
    grid([("LOCKED PIXELS", [lk])] + [(L[n], [df(n)]) for n in N4], 600, 845, D / "sheet_5_pixel_difference.jpg", ("",)); print("FINAL", json.dumps(REP))

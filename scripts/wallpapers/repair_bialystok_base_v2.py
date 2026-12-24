#!/usr/bin/env python3
"""Bialystok, Branicki Palace BASE V2: local repair of our own master (magenta original of 2026-11-29). No generation, no photo pixels.

1. Side galleries shortened from the full frame width to short porticoes next to the palace; bare trees taken out of BASE (they come
   back as TRUNKS and seasons); a clipped hedge wall from our own hedge texture closes the garden behind the statues and cones.
2. Basin reduced to about x 53-91% of the frame, made symmetrical and set in an oval lawn (own PKiN lawn material); neutral water.
3. True alpha computed from the chroma key, spill removed. Purple soil and bleached hedge top toned to match their surroundings.
4. Hard ownership: hedge wall / palace with porticoes / garden with statues, cones and basin.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/bialystok-palac-branickich-local-intake-bb5c599a3584ba3d/master.png'
LAWN = REPO / 'assets/wallpapers/scenes/warszawa-pkin/base_reference.png'
W, H = 1672, 941
LUM = np.array([.299, .587, .114], np.float32)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def poly(p, f=.4, k=4):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in p], fill=255)
    m = np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), f) if f else m
def mix(o, c, m): return o * (1 - m[..., None]) + np.asarray(c, np.float32) * m[..., None]
def lum(o): return (o @ LUM)[..., None]
def noise(s, seed): n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32), (0, 0), s); return n / n.std()

def matte(c):
    key = np.median(c[5:200, 5:900].reshape(-1, 3), 0); s = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; s0 = min(key[0], key[2]) - key[1]
    bg = s > .5 * s0; near = ndi.distance_transform_edt(~bg) < 4.5
    al = np.where(near, 1 - np.clip((s - 6) / (s0 * .93 - 6), 0, 1), 1.); al = np.where(al < .06, 0, np.where(al > .95, 1, al))
    a = np.maximum(al, .12)[..., None]; f = np.where((al < 1)[..., None], np.clip((c - (1 - a) * key) / a, 0, 255), c)
    solid = (al >= 1) & (s < 14); i = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); n = c[i[0], i[1]]
    t = np.clip((.9 - al) / .5, 0, 1)[..., None]; f = f * (1 - t) + n * t
    zone = ndi.distance_transform_edt(~bg) < 9; ex = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1] - 1, 0, None) * zone; f[..., 0] -= ex; f[..., 2] -= ex
    return f, al

# object silhouettes on the untouched master
STAT_L = [(222, 474), (230, 472.5), (236, 477), (236, 487), (232, 492), (241, 495), (243, 505), (248, 516), (249, 526), (246.5, 534), (246.5, 543), (243, 541), (242, 552), (242, 568), (245, 581), (251, 585), (251, 591), (263, 591.5), (261, 599), (257, 602), (257, 645), (265, 650), (265, 662), (216, 665), (198, 664), (198, 650), (204, 645), (204, 600), (197, 594), (197, 591), (208, 590), (208, 583), (212, 580), (212, 563), (208, 552), (208, 536), (209, 520), (212, 503), (217, 496), (226, 492), (222, 484)]
STAT_R = [(1449, 492), (1455, 489), (1461, 492), (1460, 498), (1457, 503), (1463, 506), (1466, 515), (1469, 526), (1467, 534), (1463, 537), (1462, 548), (1464, 568), (1468, 572), (1469, 577), (1480, 577.5), (1478, 583), (1475, 585), (1475, 614), (1477, 623), (1476, 626), (1440, 626), (1434, 623), (1436, 612), (1436, 586), (1432, 581), (1434, 578), (1442, 576), (1443, 571), (1446, 566), (1444, 553), (1446, 540), (1443, 528), (1445, 514), (1449, 507), (1452, 503), (1450, 498)]
CONE_L = [(150.5, 530), (154, 530), (160, 540), (164, 550), (168.5, 560), (172, 570), (176, 580), (180, 590), (183, 600), (185.5, 612), (185, 620), (178, 625), (128, 625), (120, 621), (118.5, 614), (121, 602), (125, 591), (129, 581), (134, 570), (139, 560), (143, 550), (147, 540)]
CONE_R = [(1580.5, 530), (1584, 530), (1590, 540), (1594, 550), (1597.5, 560), (1601, 570), (1604, 580), (1607, 590), (1610, 600), (1612.5, 609), (1611, 615), (1604, 617.5), (1559, 617.5), (1552, 613), (1552, 606), (1554.5, 598), (1558, 589), (1561, 580), (1564, 570), (1568, 560), (1571.5, 550), (1575, 540)]
def cone(c, p):
    d = poly(p, .8); a = np.clip((d + noise(1.0, 51) * .10 - .42) / .30, 0, 1); inner = poly(p, 0) > .99; inner = ndi.binary_erosion(inner, iterations=2); i = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    return np.where((inner | (Y > 600))[..., None], c, c[i[0], i[1]]), a

def cut(c, p, green):
    """tight silhouette from the outline and the colour of the object"""
    hard = poly(p, 0) > .5; grow = ndi.binary_dilation(hard, iterations=3); core = ndi.binary_erosion(hard, iterations=3)
    x0, y0 = int(min(q[0] for q in p)) - 14, int(min(q[1] for q in p)) - 14; x1, y1 = min(int(max(q[0] for q in p)) + 14, W), int(max(q[1] for q in p)) + 14
    g = np.where(core, 1, np.where(hard, 3, np.where(grow, 2, 0))).astype(np.uint8)[y0:y1, x0:x1]
    cv2.setRNGSeed(5); cv2.grabCut(cv2.cvtColor(c[y0:y1, x0:x1].clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = (g == 1) | (g == 3)
    m = ndi.binary_opening(ndi.binary_fill_holes(m | core), np.ones((2, 2))) | core; lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n + 1)); m = lab == int(np.argmax(sz)) + 1
    a = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), .9) - .30) / .55, 0, 1)
    inner = ndi.binary_erosion(m, iterations=2); i = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True); d = np.clip(ndi.distance_transform_edt(m) / 2.2, 0, 1)[..., None]
    return c * d + c[i[0], i[1]] * (1 - d), a

def hedge_tex(c, top, bottom, seed):
    """clipped hedge wall: quilted patches of our own hedge face, half size, lit top edge, darker base"""
    face = c[896:934, 760:1500]; r = cv2.resize(face, None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA); h, w = r.shape[:2]; rng = np.random.default_rng(seed); o = np.zeros((H, W, 3), np.float32); ws = np.full((H, W, 1), 1e-4, np.float32)
    ph, pw = 16, 34; win = (np.hanning(ph + 2)[1:-1, None] * np.hanning(pw + 2)[None, 1:-1])[..., None] ** 1.0; win = np.clip(win * 2.6, 0, 1).astype(np.float32) ** 3
    for y in range(int(top) - 12, int(bottom) + 8, 8):
        for x in range(-20, W, 15):
            a, b = rng.integers(0, h - ph + 1), rng.integers(0, w - pw); q = r[a:a+ph, b:b+pw]; q = q[:, ::-1] if rng.random() < .5 else q; q = q - q.mean((0, 1)) + r.mean((0, 1)); xx = x + rng.integers(-4, 5)
            x0, x1 = max(xx, 0), min(xx + pw, W)
            if x1 - x0 < 3: continue
            o[y:y+ph, x0:x1] += q[:, x0-xx:x1-xx] * win[:, x0-xx:x1-xx]; ws[y:y+ph, x0:x1] += win[:, x0-xx:x1-xx]
    o /= ws; t = np.clip((Y - top) / (bottom - top), 0, 1); g = lum(o); o = g + (o - g) * .72; o = (o - r.mean((0, 1))) * .70 + o.mean((0, 1)) * 0 + (lum(r).mean() + (r.mean((0, 1)) - lum(r).mean()) * .72)
    return o * (1.12 - .42 * t ** 1.4 + .30 * np.exp(-np.clip(Y - top, 0, None) / 3.) + .035 * noise(22, seed + 1))[..., None] + np.array([5, 7, 6], np.float32)

HT, HB = 541., 588.
def hedge(c):
    e = noise(1.6, 21)[300] * .8 + noise(9, 22)[300] * .5
    m = np.clip(Y - (HT + e[None]), 0, 1) * np.clip(HB + noise(2, 23)[310][None] * .6 - Y + .5, 0, 1); side = np.clip(396 + noise(2, 24)[:, 5][:, None] * .7 - X, 0, 1) + np.clip(X - 1321 - noise(2, 25)[:, 5][:, None] * .7, 0, 1)
    return hedge_tex(c, HT, HB, 7), m * np.clip(side, 0, 1)

BAX, BCX, BCY, BS = 1252., 1204., 668., .77
LCX, LCY, LA, LB = 1204., 679., 396., 58.
BAS = [(840, 634), (851, 630.5), (905, 627), (985, 621), (1002, 619.5), (1253, 618.5), (1253, 717.6), (1094, 718), (1040, 713.6), (939, 705.6), (936, 701.5), (896, 701.5), (838.5, 659), (838, 651), (840, 645)]
def basin(c):
    """left half of our basin mirrored about its axis, reduced, with neutral water"""
    m = poly(BAS, .3); o = np.dstack([c * m[..., None], m]); q = o.copy(); ax = int(BAX); n = W - ax - 1; q[:, ax+1:ax+1+n] = o[:, ax-n:ax][:, ::-1]
    f = q[..., :3] / np.maximum(q[..., 3:], 1e-3); wpoly = [(894, 646), (1002, 641), (1030, 637.5), (1110, 635), (1394, 635), (1474, 637.5), (1502, 641), (1610, 646), (1555, 663), (1460, 671.5), (1400, 674.5), (1104, 674.5), (1044, 671.5), (949, 663)]
    wm = poly(wpoly, .8) * np.clip((f[..., 2] - f[..., 0] + 26) / 20, 0, 1); wm = cv2.GaussianBlur(wm, (0, 0), 1.0); l = lum(f); lo = cv2.GaussianBlur(l[..., 0], (0, 0), 9)[..., None]; core = poly(wpoly, 2) > .9; mean = float(l[core].mean())
    # own ripples kept, large light patches (baked reflections) flattened
    w = (l - lo) * 1.15 + mean * .80 + 10 * (np.clip((Y - 636) / 38, 0, 1)[..., None] - .5); w = np.clip(w, 24, 190) * np.array([.86, 1.0, 1.10], np.float32); f = mix(f, w, np.clip(wm * 1.15, 0, 1))
    M = np.float32([[BS, 0, BCX - BS * BAX], [0, BS, BCY - BS * 668]]); a = q[..., 3:]; r = cv2.warpAffine(np.dstack([f * a, a, wm * a[..., 0]]), M, (W, H), flags=cv2.INTER_AREA)
    al = np.clip(r[..., 3], 0, 1); return r[..., :3] / np.maximum(al, 1e-3)[..., None], al, np.clip(r[..., 4], 0, 1)

def lawn_mask(grow=0., f=.7):
    e = (np.abs((X - LCX) / (LA + grow * 2.2)) ** 2.6 + np.abs((Y - LCY) / (LB + grow)) ** 2.6) ** (1 / 2.6); return cv2.GaussianBlur((e < 1).astype(np.float32), (0, 0), f)

def ground(c):
    o = c.copy()
    # gravel under the old basin: mirrored gravel from the left side of the same rows, then broad tone match
    src = c.copy(); g = o.copy(); t = X.copy(); per = 78.; u = np.abs(((X - 834) % (2 * per)) - per); u = 752 + u * (76 / per); mp = cv2.remap(src, (u + noise(14, 31) * 5).astype(np.float32), (Y + noise(10, 32) * 1.2).astype(np.float32), cv2.INTER_CUBIC)
    old = np.clip(poly(BAS, 0) + poly([(1250, 616), (1520, 625), (1672, 645), (1672, 700), (1622, 716), (1250, 722)], 0), 0, 1); old = (ndi.binary_dilation(old > .2, iterations=9)).astype(np.float32); old[:616] = 0
    m = cv2.GaussianBlur(old, (0, 0), 3) * (Y > 612); keep = poly([(1432, 570), (1481, 570), (1479, 626), (1433, 626)], .3); m *= 1 - keep; o = mix(o, mp, np.clip(m * 1.25, 0, 1))
    return o

def lawn(o):
    p = np.asarray(Image.open(LAWN).convert('RGB'), np.float32); q = p[770:935, 1290:1660]; sx, sy = 1.0, 130 / 165.; r = cv2.resize(q, (int(370 * .72), 122), interpolation=cv2.INTER_AREA); w = r.shape[1]; u = np.abs((X - 800) % (2 * (w - 1)) - (w - 1)); g = cv2.remap(r, (u).astype(np.float32), np.clip(Y - 618, 0, 121).astype(np.float32), cv2.INTER_LINEAR)
    lo = cv2.GaussianBlur(g, (0, 0), 14); g = (g - lo) * 1.1 + lo[640:720, 900:1500].mean((0, 1)); g = lum(g) + (g - lum(g)) * .85; g *= (1 + .04 * noise(26, 41) + .05 * np.clip((Y - 679) / 58, -1, 1))[..., None]
    o = o * (1 - .20 * (lawn_mask(2.2, 1.0) - lawn_mask(0, 1.0)).clip(0, 1))[..., None]; e = noise(1.1, 43) * .35; m = np.clip(lawn_mask(0, .8) + e * lawn_mask(1, 1) * (1 - lawn_mask(-1.5, 1)), 0, 1); return mix(o, g, m)

def tone(o):
    """purple soil and bleached hedge top in the right-hand parterre"""
    s = poly([(1140, 812), (1285, 812), (1385, 885), (1262, 886)], 4) * np.clip((np.minimum(o[..., 0], o[..., 2]) - o[..., 1] + 8) / 10, 0, 1); l = lum(o); ref = c0 = np.array([1.17, .955, .87], np.float32); o = mix(o, l * ref, s * .85)
    h = poly([(1296, 786), (1326, 790), (1478, 878), (1440, 884), (1400, 868), (1330, 832)], 3); l = lum(o); lo = cv2.GaussianBlur(l[..., 0], (0, 0), 7)[..., None]; k = np.clip((l - 60) / 60, 0, 1)[..., 0] * h
    return mix(o, np.clip((l - lo) * .9 + 64 + (lo - 78) * .22, 12, 130) * np.array([1.02, 1.05, .52], np.float32), np.clip(k * 1.3, 0, 1) * .85)

PAL = [(515, 0), (1190, 0), (1190, 347), (1178, 362), (1178.5, 476), (1329.5, 476), (1330, 495), (1329, 499), (1327, 502), (1327, 578.5), (391, 578.5), (391, 502), (388.5, 499), (388, 495), (388.5, 476), (524, 476), (523.5, 362), (515, 347)]
def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c); pal = poly(PAL, .25)
    # tree line and leftover urns above the porticoes
    por = poly([(380, 478.3), (523.6, 478.3), (523.6, 600), (380, 600)], .3) + poly([(1178.4, 478.3), (1340, 478.3), (1340, 600), (1178.4, 600)], .3); body = poly([(500, 0), (1200, 0), (1200, 347), (1178.4, 362), (1178.4, 600), (523.6, 600), (523.6, 362), (500, 347)], .25); pa = al * pal * np.clip(por + body, 0, 1)
    col = f.copy(); z = np.clip(por, 0, 1) * (Y < 487); ex = np.clip(np.minimum(col[..., 0], col[..., 2]) - col[..., 1], 0, None) * z; col[..., 0] -= ex; col[..., 2] -= ex
    # end faces of the porticoes: soft shade on the free edge
    ed = np.exp(-np.clip(X - 391, 0, None) / 2.2) * (X < 420) + np.exp(-np.clip(1327 - X, 0, None) / 2.2) * (X > 1300); col *= (1 - .22 * ed * (Y > 500) * (Y < 579))[..., None]
    st = np.zeros((H, W), np.float32)
    for q in ([(525, 303), (570, 303), (568, 341), (527, 341)], [(766, 292), (782, 292), (797, 292), (799, 322), (780, 326), (766, 326)], [(812, 286), (838, 286), (842, 256), (870, 256), (872, 286), (898, 286), (901, 322), (856, 304), (811, 323)], [(914, 290), (936, 290), (936, 324), (914, 324)], [(1122, 306), (1140, 306), (1141, 344), (1122, 344)], [(1154, 306), (1177, 306), (1177, 343), (1156, 343)]): st = np.maximum(st, poly(q, .5))
    st *= 1 - np.clip((col[..., 1] - col[..., 0] - 26) / 14, 0, 1) * (Y > 318); sl_ = lum(col); col = mix(col, sl_ * np.array([1.05, 1.0, .90], np.float32), st * .92)
    out = np.zeros((H, W, 4), np.float32); own = np.zeros((H, W), int)
    def put(rgb, a, k):
        A = out[..., 3]; n = a + A * (1 - a); out[..., :3] = (rgb * a[..., None] + out[..., :3] * (A * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None]; out[..., 3] = n; own[a > .5] = k; own[(own == 0) & (n > 0)] = k
    hr, hm = hedge(c); put(hr, hm, 1); put(col, pa, 2)
    sl, al_ = cut(c, STAT_L, 0); sr, ar_ = cut(c, STAT_R, 0); cl, acl = cone(c, CONE_L); cr, acr = cone(c, CONE_R)
    g = ground(c); g = lawn(g); g = tone(g); br, ba, wm = basin(c)
    sh = cv2.GaussianBlur(ba, (0, 0), 3.0) * np.clip((Y - 640) / 30, 0, 1); g = g * (1 - .34 * sh * (1 - ba))[..., None]; g = mix(g, br, ba)
    # garden starts at the foot of the palace and at the foot of the hedge wall
    lim = np.interp(X[0], [0, 380, 386, 390.5, 391, 780, 800, 910, 930, 1327, 1328, 1336, 1337, W], [HB - 1, HB - 1, HB - 1, HB - 1, 577.4, 577.4, 578.5, 578.5, 577.4, 577.4, HB - 1, HB - 1, HB - 1, HB - 1]); gm = np.clip(Y - lim[None] + .5, 0, 1)
    fill = np.repeat(g[592:593], H, 0)
    shade = 1 - .30 * np.exp(-np.clip(Y - HB, 0, None) / 3.) * np.clip(hm[575:576] * 1., 0, 1); put(g * shade[..., None], gm, 3)
    small = np.zeros((H, W), np.float32)
    for p in ([(426, 578), (427, 566), (429, 560), (425, 548), (425, 531), (432, 524), (432, 517.5), (438, 517.5), (438, 525), (444, 532), (445, 548), (442, 552), (443, 566), (447, 570), (448, 578)], [(1239, 578), (1238, 572), (1243, 566), (1247, 555), (1243, 540), (1244, 530), (1248, 525), (1248, 517.5), (1253, 517.5), (1254, 525), (1258, 531), (1256, 550), (1257, 565), (1262, 570), (1262, 578)], [(693, 578), (692, 569), (697, 564), (699, 556), (696, 545), (696, 535), (700, 530), (702, 524), (705, 530), (707, 540), (705, 555), (707, 564), (711, 569), (711, 578)], [(488, 578), (496, 553), (503, 528), (508, 519), (514, 530), (522, 552), (530, 574), (531, 578)], [(1056, 578), (1064, 553), (1072, 525), (1075, 521), (1079, 526), (1087, 550), (1095, 578)]): small = np.maximum(small, poly(p, 0))
    own[(small > .5) & (Y < 580)] = 3
    for rgb, a in ((sl, al_), (sr, ar_), (cl, acl), (cr, acr)): put(rgb, a, 3)
    a = out[..., 3]; a = np.where(a < .06, 0, np.where(a > .97, 1, a)); lab, n = ndi.label(a > 0, np.ones((3, 3))); sz = ndi.sum(a > 0, lab, range(1, n + 1)); a[(lab > 0) & (lab != int(np.argmax(sz)) + 1)] = 0
    m = np.dstack([out[..., :3], a * 255]); m[a == 0] = 0; own = np.where(a > 0, own, 0); return m.round().clip(0, 255).astype(np.uint8), own.astype(np.uint8), wm

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    m, own, _ = build(); Image.fromarray(m).save(q.out / 'master.png', optimize=True); a = m[..., 3]
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png')
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

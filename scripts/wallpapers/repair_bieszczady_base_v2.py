#!/usr/bin/env python3
"""Bieszczady, Polonina Carynska BASE V2: the real ridge from the reference photo by Pudelek, CC BY-SA 4.0. No generation. The result carries CC BY-SA 4.0.

1. Sky removed along the traced skyline (true alpha), evening haze and golden light brought to neutral daylight, far ridges darkened in steps.
2. Two hikers removed: mountain behind them continued, path and grass cloned from the same crest.
3. Broad-leaved herbs of the foreground lifted into their own layer (seasons); under them dry tussock grass of the project's own Beskidy BASE V2.
4. Grain of the beech forest on the hazy slope: the project's own master of 24 November 2026.
Ownership: back = mountains beyond the valley, main = the convex meadow spur, front = the near ridge with grass, path and herbs.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; CAND = REPO / 'assets/wallpapers/candidates'; SRC = CAND / 'bieszczady-base-v2-20261225/source-polonina-carynska-pudelek-cc-by-sa-4.0-1920.jpg'
OWN = CAND / 'region-bieszczady-v1/source_master.png'; TURF = REPO / 'assets/wallpapers/scenes/region-beskidy/base_reference.png'
H, W = 941, 1672; TOP = 70; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
SKY = [(0, 201), (45, 199), (75, 203), (100, 203), (150, 192), (170, 190), (205, 190), (230, 184), (250, 184), (280, 187), (305, 186), (335, 177), (360, 176), (400, 180), (425, 183), (445, 188), (465, 186), (480, 183), (495, 182.5), (512, 186), (520, 185), (545, 174), (560, 168), (605, 169), (635, 183), (668, 185), (690, 176), (715, 172), (735, 170), (750, 166), (764, 169), (782, 177), (786, 176), (804, 177), (846, 184), (886, 186), (922, 181), (956, 179.5), (979, 180), (1022, 182), (1056, 182.5), (1083, 180), (1096, 182), (1116, 180), (1139, 175.5), (1169, 175), (1195, 181), (1219, 178), (1252, 178), (1279, 181), (1312, 184), (1345, 181), (1379, 184), (1412, 185), (1439, 189), (1459, 185.5), (1469, 183), (1489, 182.5), (1512, 185), (1545, 179), (1572, 175.5), (1605, 176), (1672, 178)]
SPUR = [(0, 700), (100, 647), (200, 592), (240, 568), (330, 535), (370, 515), (400, 498), (430, 489), (500, 491), (520, 498), (600, 487), (640, 473), (700, 452), (740, 440), (790, 410), (850, 399), (900, 404), (950, 414), (1010, 428), (1060, 444), (1120, 468), (1190, 505), (1260, 540), (1310, 565), (1360, 588), (1400, 605), (1440, 625), (1475, 632), (1510, 606), (1560, 610), (1600, 628), (1672, 640)]
RIDGE = [(0, 1000), (100, 937), (200, 900), (300, 860), (400, 815), (480, 772), (560, 735), (640, 698), (680, 676), (740, 669), (800, 668), (835, 660), (880, 650), (940, 636), (1010, 608), (1060, 602), (1120, 592), (1180, 575), (1230, 578), (1290, 584), (1350, 592), (1400, 605), (1440, 625), (1475, 632), (1510, 606), (1560, 610), (1600, 628), (1672, 640)]
HERBS = [(540, 941), (620, 880), (680, 845), (745, 808), (785, 760), (835, 715), (860, 678), (915, 645), (990, 615), (1080, 604), (1150, 606), (1230, 618), (1300, 640), (1400, 648), (1500, 664), (1600, 700), (1660, 752), (1672, 780), (1672, 941)]


def noise(s, seed):
    v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def poly(p, f=.6):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float)).astype(np.int32)], 255); return g(m / 255., f).astype(np.float32)


def trace(c, pts, r, sx, lam=.6):
    """Row of the strongest bright-to-dark step in each column, kept continuous, at most r px from the traced points."""
    pr = np.interp(X[0], *zip(*pts)); s = g(c, (1., sx)); gr = np.zeros_like(s); gr[1:-1] = s[:-2] - s[2:]; b = np.round(pr).astype(int); n = 2 * r + 1; k = np.arange(-r, r + 1); band = gr[np.clip(b[None] + k[:, None], 0, H - 1), np.arange(W)[None]]; band = band / (ndi.maximum_filter1d(band.max(0), 31)[None] + .3)
    cost, back = -3 * band[:, 0], np.zeros((W, n), int)
    for x in range(1, W):
        best = np.full((5, n), 1e9)
        for j, d in enumerate(range(-2, 3)): i = np.arange(n) + b[x] - b[x - 1] + d; ok = (i >= 0) & (i < n); best[j, ok] = cost[i[ok]] + lam * abs(d)
        back[x] = best.argmin(0); cost = best.min(0) - 3 * band[:, x] + .004 * k ** 2
    y = np.zeros(W); i = int(cost.argmin())
    for x in range(W - 1, -1, -1):
        y[x] = b[x] - r + i
        if x: i = int(np.clip(i + b[x] - b[x - 1] + back[x, i] - 2, 0, n - 1))
    return y


def guided(l, m, r, eps):
    """Edge-keeping level of light inside mask m."""
    k = lambda v: cv2.blur(v.astype(np.float32), (r, r)); w = np.maximum(k(m), 1e-3); a, b = k(l * m) / w, k(l * l * m) / w; q = np.maximum(b - a * a, 0) / (np.maximum(b - a * a, 0) + eps); return k(q * m) / w * l + k((a - q * a) * m) / w


def build():
    p = np.array(Image.open(SRC).convert('RGB')); c = cv2.resize(p, (W, 1115), interpolation=cv2.INTER_AREA)[TOP:TOP + H].astype(np.float32); lu = c @ L
    top = trace(lu, SKY, 3, 2.5); soft = ndi.gaussian_filter1d(top, 4.5); top = np.where((X[0] > 514) & (X[0] < 783), ndi.gaussian_filter1d(top, .9), soft); top = ndi.gaussian_filter1d(top, .6)
    # hikers: the crest under them is drawn first, its grass comes from 84 px to the right
    crest = trace(ndi.median_filter(lu - 1.4 * (c[..., 0] - c[..., 2]), (3, 7)), SPUR, 9, 1.4) + .5; hk = (X[0] > 1420) & (X[0] < 1534); crest = np.where(hk, np.interp(X[0], *zip(*SPUR)), crest); crest = ndi.gaussian_filter1d(ndi.median_filter(crest, 7), 1.2).astype(np.float32); up = Y - crest[None]
    cx = np.interp(X[0] + 92, X[0], crest); cl = cv2.remap(c, X + 92, (up + cx[None]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); hm = poly([(1428, 480), (1530, 480), (1530, 604), (1512, 612), (1500, 640), (1474, 646), (1430, 640)], 2.2)
    # mountain behind the near ground: mirrored above the crest, smooth level under the hikers
    base = ndi.minimum_filter1d(crest, 41) - 26; mir = np.where(Y > base[None], 2 * base[None] - Y, Y); mir = np.maximum(mir, top[None] + 3); far = cv2.remap(c, X, mir.astype(np.float32), cv2.INTER_LINEAR); wide = (hm > .01) | ((X > 1420) & (X < 1534) & (Y > 480)); fm = 1. - ndi.binary_dilation(wide, iterations=6); fl = np.dstack([g(far[..., i] * fm, (14, 30)) / np.maximum(g(fm, (14, 30)), 1e-3) for i in range(3)]); hw = g(ndi.binary_dilation(wide, iterations=6) * 1., 4)[..., None]; grain = (c - g(c, (2, 2, 0)))[:, ::-1]; far = far * (1 - hw) + (fl + np.roll(c - g(c, (2, 2, 0)), -170, 1)) * hw
    c2 = c * (1 - hm[..., None]) + cl * hm[..., None]; mloc = g(far, (5, 8, 0)); dist = np.abs(c2 - mloc).max(2)
    dl = mloc @ L - c2 @ L; warm = (c2[..., 0] - c2[..., 2]) - (mloc[..., 0] - mloc[..., 2]); near = np.maximum(ss(14, 46, dl), ss(12, 38, warm)) * ss(-30, -16, up); near[up > 3] = 1; near = np.where(up < -3, near * ss(.12, .3, g(near, (3, 1.2))), near); near[near < .06] = 0; near = np.where(X < 1340, np.clip(up + .5, 0, 1), near)
    fg = np.clip((c2 - (1 - near[..., None]) * mloc) / np.maximum(near, .25)[..., None], 0, 255); c2 = np.where((near > .06)[..., None] & (up < 3)[..., None], fg, c2)
    # mountains in neutral daylight: tone curve by depth, evening yellow out, detail back
    f = np.dstack([cv2.bilateralFilter(far[..., i].astype(np.float32), 7, 9, 2.2) for i in range(3)]); l = f @ L; t = np.interp(l, [40, 75, 95, 125, 160, 190, 215, 245], [48, 76, 90, 107, 120, 131, 138, 143]); t = t + 1.3 * np.clip(t - g(t, 5), -2.5, 2.5) + .22 * np.clip(t - g(t, 26), -14, 8); depth = ss(120, 200, g(l, 3))[..., None]
    dev = f - l[..., None]; dev = (dev - g(dev, (50, 70, 0))) * .9; hue = np.array([.92, 1.01, .84]) * (1 - depth) + np.array([.92, 1.01, 1.04]) * depth; m = t[..., None] * hue / (hue @ L)[..., None] + dev * (1 - .5 * depth)
    own = np.array(Image.open(OWN).convert('RGB')).astype(np.float32)[462:582, 0:352] @ L; own = own - g(own, 5); own = cv2.resize(own, (282, 96), interpolation=cv2.INTER_AREA); fx, fy = np.minimum(np.arange(282), np.arange(282)[::-1]), np.minimum(np.arange(96), np.arange(96)[::-1]); win = (np.minimum(fx / 40., 1)[None] * np.minimum(fy / 24., 1)[:, None]) ** 2 + 1e-4; tl, tw = np.zeros((H + 200, W + 600)), np.zeros((H + 200, W + 600)); rn = np.random.default_rng(3)
    for y0 in range(0, H + 60, 38):                                          # overlapping patches at random places: no visible repeat
        for x0 in range(-int(rn.integers(0, 120)), W + 200, 118): x1, y1 = max(x0 + int(rn.integers(-20, 20)), 0), y0 + int(rn.integers(0, 24)); w = win ** rn.uniform(1, 5); tl[y1:y1 + 96, x1:x1 + 282] += own * w; tw[y1:y1 + 96, x1:x1 + 282] += w
    tl = (tl / np.maximum(tw, 1e-6))[60:60 + H, 60:60 + W]; tl = tl * (g(np.abs(own), 9).mean() / np.abs(tl).mean())
    slope = np.interp(X[0], [0, 100, 230, 330, 430, 520, 640, 725, 800, 940, 1040, 1100, 1200, 1300, 1500, 1672], [420, 392, 352, 306, 262, 240, 214, 196, 212, 250, 262, 245, 258, 268, 312, 346]); slope = ndi.gaussian_filter1d(trace(lu, list(zip(X[0], slope)), 9, 2.), 1.5)[None]; wood = ss(-1, 9, Y - slope) * (1 - ss(128, 150, g(l, 6))) * (1 - ss(6, 16, g(f[..., 0] - f[..., 2], 5) - g(f[..., 0] - f[..., 2], 60))); m = m + (tl * wood * (.50 + (.62 * ss(260, 560, Y))))[..., None] * np.array([.95, 1.02, .85])
    m = m + (tl[:, ::-1] * (1 - wood) * (1 - ss(128, 165, g(l, 6))) * .30)[..., None]
    al = np.clip(Y - top[None] + .5, 0, 1); ins = np.minimum(np.maximum(Y, top[None] + 1.6), H - 1).astype(np.float32); m = cv2.remap(m.astype(np.float32), X, ins, cv2.INTER_LINEAR)
    # near ground: evening light evened out, warm cast and saturation down
    nm = (up > 2) * 1.; ln = c2 @ L; lit = np.maximum(guided(ln, nm, 61, 260), 18); k = np.clip((108 / lit) ** .58, .6, 2.1); kc = cv2.remap(k.astype(np.float32), X, np.minimum(np.maximum(Y, crest[None] + 7), H - 1).astype(np.float32), cv2.INTER_LINEAR); k = np.clip(np.where(up > 7, k, g(kc, (0, 5))), .8, 1.95); inner = cv2.remap(c2.astype(np.float32), X, np.minimum(np.maximum(Y, crest[None] + 1.7), H - 1).astype(np.float32), cv2.INTER_LINEAR); c2 = np.where((X < 1180)[..., None], inner, c2); cool = ss(.45, .95, c2[..., 2] / np.maximum(c2 @ L, 8)); n = np.clip(c2, 0, 255) * k[..., None] * np.dstack([.90 + .14 * cool, 1.02 - .02 * cool, 1.30 - .50 * cool]); nl = (n @ L)[..., None]; n = nl + (n - nl) * .70; n = np.where(n > 178, 178 + (n - 178) * .45, n)
    pink = g(ndi.maximum_filter(ss(8, 22, n[..., 0] - n[..., 1]) * ss(-3, 7, n[..., 2] - n[..., 1]) * (Y > 800) * (X < 760), 3), .7); n = n * (1 - pink[..., None]) + nl * np.array([1.06, 1., .72]) * pink[..., None]                                           # late flowers belong to no BASE
    ridge = np.interp(X[0], *zip(*RIDGE))[None]; r0 = np.where(X < 1370, trace(-lu, RIDGE, 6, 2.)[None], ridge); r0 = np.where((X > 60) & (X < 830), ndi.gaussian_filter1d(r0[0], 3)[None], ridge); q = Y - r0; hump = g(ndi.median_filter(ln, (1, 61)), (3, 12)); tip = ss(10, 26, ln - np.roll(hump, 16, 0)) * ss(-22, -10, q) * (X > 830); front = np.clip(np.maximum(ss(-1.5, 1.5, q + 1.6 * noise((2, 4), 6)), tip), 0, 1) * near; front = np.where((X > 1370), near, front)
    # broad-leaved herbs: green against the straw of the grass, dense inside the bed
    green = c[..., 1] - c[..., 0]; bed = poly(HERBS, 2); deep = ndi.distance_transform_edt(np.pad(bed > .5, ((0, 60), (0, 60)), mode='edge'))[:H, :W]; den = g(ss(-6, 8, green) * bed, (9, 11)); core = np.maximum(ss(.14, .30, den + .05 * noise((3, 4), 7)), ss(44, 74, deep + 8 * noise((6, 6), 9))) * bed; leaf = ss(-2, 9, g(green, .7)) * ss(.03, .12, den) * bed; herb = np.clip(np.maximum(core, leaf), 0, 1) * (hm < .5); herb = g(herb, .5) * front
    d = np.array(Image.open(TURF).convert('RGB')).astype(np.float32); dx = 250 + (X - 600) * 1.2; dy = 941 - (941 - Y) * .95 - 1; dy = np.where(dx < 0, 940, dy); do = cv2.remap(d, dx.astype(np.float32), dy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); do = do * np.array([1.0, .96, .93]); dw = ss(700, 590, X)
    under = ss(.12, .42, g(herb, 3) + .06 * noise((2, 3), 8)) ; dol = do @ L; do = do * (90 / np.maximum(g(dol, 45), 30))[..., None] ** .8; b = n * (1 - under[..., None]) + do * under[..., None]
    rgba = lambda v, a: np.dstack([np.clip(v, 4, 244), a * 255]).round().clip(0, 255).astype(np.uint8)
    F = rgba(m, al * (up < 60)); N = rgba(b, near); F[F[..., 3] == 0] = 0; N[N[..., 3] == 0] = 0; im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=near, front=front), photo=n, raw=c2, herb=herb, wood=wood, slope=slope, crest=crest[None], ridge=r0, top=top, under=under, depth=depth[..., 0])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

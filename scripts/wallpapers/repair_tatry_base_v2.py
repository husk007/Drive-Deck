#!/usr/bin/env python3
"""Tatry, Morskie Oko BASE V2: real view from the north shore built from two licensed photographs. No generation.

1. Frame, lake, forest, shore boulders, Mnich and the walls below the cloud: Erik Cross (Amerikaan314), CC BY 3.0, right part of his panorama.
2. Summits hidden there by cloud (Mieguszowieckie Szczyty, Cubryna): Malgorzata Gajecka, CC BY-SA 3.0, registered on the rock walls visible in both photos
   (registration.json), May snow turned into scree and grass ledges, colour matched to the first photo.
3. Sky removed with true alpha, thin cloud on the walls removed, old snow patches, people and their reflections removed, bright reflections of snow and cloud softened.
The result carries CC BY-SA 4.0. Ownership: back = massif behind the lake, main = lake and right wooded slope, front = near bank with dwarf pine and boulders.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/tatry-base-v2-20261225'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
lum = lambda c: c @ L


def poly(p, f=.6):
    m = np.zeros((H * 4, W * 4), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float) * 4 + 1.5).astype(np.int32)], 255); return g(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) / 255., f).astype(np.float32)


def noise(s, seed):
    v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def photos():
    r = json.loads((SRC / 'registration.json').read_text()); rd = lambda n: np.array(Image.open(next(SRC.glob(n))).convert('RGB')); n = 2
    def wp(im, M, bd): return cv2.resize(cv2.warpPerspective(im, np.diag([n, n, 1.]) @ np.array(M), (W * n, H * n), flags=cv2.INTER_CUBIC, borderMode=bd), (W, H), interpolation=cv2.INTER_AREA)
    b = wp(rd('*cross*'), r['photo_to_scene']['cross'], cv2.BORDER_REPLICATE); a = wp(rd('*gajecka*'), r['photo_to_scene']['gajecka'], cv2.BORDER_CONSTANT); C = np.array(r['gajecka_residual_cubic'])
    def f(P):
        x = P[..., 0] / 800 - 1; y = np.maximum(P[..., 1], 150) / 300 - 1; return np.stack([0 * x + 1, x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y], -1) @ C
    G = np.stack([X, Y], -1).astype(float); I = G.copy()
    for _ in range(12): I = G - f(np.clip(I, -500, 2500))
    I = I.astype(np.float32); return b.astype(np.float32), cv2.remap(a, I, None, cv2.INTER_CUBIC).astype(np.float32)


def bare(c, snow, seed, tex, level=104):
    """Snow to pale scree with grass between: own shading kept, compressed; fine grain from the clear rock of the first photo."""
    l = lum(c); n = noise((2.5, 5), seed) + .8 * noise((8, 16), seed + 1); grass = .4 * ss(-.1, 1.3, n)[..., None]
    t = (level + .20 * (l - 200) + 5 * noise(1.2, seed + 2) + 5 * n + tex)[..., None]; new = t * (np.array([1.02, 1.0, .95]) * (1 - grass) + np.array([.92, .95, .66]) * grass); return c * (1 - snow[..., None]) + new * snow[..., None]


def clone(c, box, dx, dy=0, f=3.):
    """Neighbouring texture over a person or a reflection, soft edge, level matched at the rim."""
    x0, y0, x1, y1 = box; m = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f); s = np.roll(c, (-dy, -dx), (0, 1)); rim = np.clip(g(m, 4) * 3, 0, 1) * (m < .1); k = [np.average(c[..., i], weights=rim + 1e-9) / np.average(s[..., i], weights=rim + 1e-9) for i in range(3)]; m = np.clip(m * 1.5 - .1, 0, 1)[..., None]; return c * (1 - m) + s * np.clip(k, .75, 1.3) * m


SHORE = [(1000 + x / 2.6, 540 + y / 2.6) for x, y in [(-225, 440), (-150, 455), (0, 470), (90, 468), (200, 477), (240, 490), (370, 492), (450, 505), (560, 517), (598, 548), (600, 575), (660, 592), (740, 608), (850, 607), (840, 668), (870, 692), (900, 707), (970, 695), (1030, 727), (1008, 752), (1110, 792), (1190, 770), (1290, 777), (1176, 872), (1270, 912), (1240, 962), (1300, 992), (1370, 990), (1362, 932), (1400, 930), (1390, 992), (1450, 1012), (1550, 1010), (1510, 1035), (1495, 1060)]]
SLOPE = [(1700, 214), (1672, 230), (1600, 268), (1540, 290), (1480, 304), (1400, 338), (1300, 380), (1200, 424), (1130, 462), (1060, 492), (1000, 524), (950, 556), (918, 592), (905, 625), (898, 657)]
BANK = [(914, 712), (916, 668), (948, 632), (1000, 604), (1080, 590), (1170, 572), (1260, 556), (1400, 540), (1540, 512), (1700, 470)]


def build():
    b, a = photos(); valid = ndi.binary_erosion(a.sum(2) > 0, iterations=4); la, lb = lum(a), lum(b)
    for v in (a,): v[:, :10] = v[:, 20:10:-1].copy()
    valid[:, :10] = valid[:, 20:10:-1]; la = lum(a)
    # skyline of the second photo: first row that differs from the smooth sky above it
    sky = cv2.blur(np.where(valid[..., None], a, 235), (25, 5)); top = np.zeros(W); tone = np.abs(a - np.roll(sky, 7, 0)).max(2) + 2.5 * np.abs(la - g(la, 2))
    for x in range(W):
        q = np.where((tone[:, x] > 20) & valid[:, x] & (Y[:, x] > 60))[0]; q = q[q > (np.where(valid[:, x])[0][0] + 9 if valid[:, x].any() else 0)]; top[x] = q[0] if len(q) else H
    t2 = ndi.median_filter(top, 5); top = np.where(np.abs(top - t2) > 4, t2, top); top = ndi.gaussian_filter1d(top, .9); top = np.maximum(top, np.interp(X[0], [1099, 1100, 1118, 1132, 1146, 1156, 1164, 1172], [0, 177, 192, 205, 220, 233, 247, 262])); la2 = np.clip(Y - top[None] + .5, 0, 1) * valid
    # cloud on the walls of the first photo: level of the darkest stones nearby
    dark = g(ndi.percentile_filter(lb, 12, (15, 21)), 6); near = Y > np.interp(X[0], *zip(*SLOPE[::-1])).clip(0, H)[None]; air = np.clip((dark - 62) / 172., 0, .97) * ss(400, 300, Y + .12 * X) * ~near; clear = ss(.46, .14, air); t = np.minimum(air, .55)[..., None]; bd = (b - 236 * t) / (1 - t); grey = lum(bd)[..., None]; k = np.maximum(ss(.0, .16, air), .62 * ss(560, 420, Y) * ~near)[..., None] * .8; grey = grey + 0; bd = bd * (1 - k) + grey * np.array([1.015, 1.0, .965]) * k; bright = g(ndi.percentile_filter(lb, 25, (9, 9)), 1.2); veil = ss(118, 92, bright) * (Y < 355) + (Y >= 355); clear = np.minimum(clear, np.where(X < 1215, np.where(ndi.maximum_filter(dark, 25) > 100, veil, 1), 1)); clear = np.where((X > 1172) | (X > 1158) & (Y > 246) | near, 1, g(clear, 1.2))
    # summits: snow away, purple cast away, levels of the clear walls
    snow = ss(84, 138, la); hp = lb - g(lb, 7); tile = hp[285:430, 880:1130]; tile = np.hstack([tile, tile[:, ::-1]]); tile = np.vstack([tile, tile[::-1]]); big = np.tile(tile, (4, 5)); m1 = ss(-.6, .6, noise(28, 40)); tex = big[37:37 + H, 90:90 + W] * m1 + big[120:120 + H, 310:310 + W][:, ::-1] * (1 - m1)
    rk = 1 - ss(70, 100, la); loc = g(la * rk, 9) / np.maximum(g(rk, 9), .02); wide = g(la * rk, 45) / np.maximum(g(rk, 45), .02); rel = np.clip(la / np.maximum(loc, 20), .5, 1.6); box = (Y > 220) & (Y < 420) & (X > 300) & (X < 1100) & valid & (clear > .9); mean = np.median(lum(bd)[box])
    n = .7 * noise((2, 6), 41) + noise((9, 20), 42); ledge = ss(-.2, 1.5, n)[..., None]; flat = mean * np.clip(loc / np.maximum(wide, 20), .7, 1.12) ** .4; rock = flat * .93 * rel ** 1.5; scree = flat * (1.24 + .0012 * (la - 190)); l = rock * (1 - snow) + scree * snow + tex * (.72 + .15 * snow); tint = np.array([1.01, 1.0, .97]) * (1 - ledge * .6) + np.array([.97, 1.0, .72]) * ledge * .6; tint = np.array([1.01, 1.0, .98]) * (1 - snow[..., None]) + tint * snow[..., None]
    far = ss(280, 90, Y)[..., None] * .12; aa = l[..., None] * tint; aa = aa * (1 - far) + np.array([150, 158, 166.]) * far
    w = np.where(valid, clear, 1)[..., None]; c = bd * w + aa * (1 - w)
    # alpha: rock of the second photo, or clear dark rock of the first one (Mnich, right ridge)
    sk = g(ndi.maximum_filter(lb, 91), 9); ab = ss(.26, .52, (sk - lb) / np.maximum(sk - 70, 1)) * (X > 1150); ab = np.where(Y > 330, 1, ab); solid = np.zeros((H, W), bool)
    al = np.maximum(la2 * (X < 1172), ab); fill = np.maximum.accumulate(al > .95, 0) & (Y > ndi.minimum_filter1d(np.argmax(al > .95, 0), 1)[None] + 3); al = np.where(fill, 1, al); lab, _ = ndi.label(al > .05); s = np.bincount(lab.ravel()); s[0] = 0; al = np.where(lab == s.argmax(), al, 0)
    edge = (al > 0) & (al < 1); idx = ndi.distance_transform_edt(~(ndi.binary_erosion(al >= 1, iterations=2)), return_distances=False, return_indices=True); rim = (al > 0) & ~ndi.binary_erosion(al >= 1, iterations=2) & (Y < 420); c = np.where(rim[..., None], c[idx[0], idx[1]] * .6 + np.minimum(c, c[idx[0], idx[1]]) * .4, c)
    # old snow patches of the first photo
    lc = lum(c); sat = c.max(2) - c.min(2); patch = np.zeros((H, W))
    for x0, y0, x1, y1 in ((640, 468, 742, 540), (425, 284, 515, 310), (0, 372, 32, 430), (724, 344, 746, 360), (60, 335, 110, 360)): patch[y0:y1, x0:x1] = 158 if y0 > 460 else 128
    old = g(ndi.binary_dilation((lc > patch) & (patch > 0), iterations=2) * 1., .9); c = bare(np.where((old > .3)[..., None], np.clip(c, 150, 235), c), old, 51, tex)
    # people and their reflections
    for q in (((1048, 654, 1080, 700), -36), ((1156, 648, 1188, 664), 0, -20), ((1180, 628, 1204, 656), -30, -6), ((1184, 655, 1200, 668), 12, 6), ((1216, 640, 1264, 674), 44, 6), ((1216, 578, 1262, 648), -86, 2), ((1256, 578, 1310, 662), 78, -14), ((1050, 718, 1082, 782), -38), ((1182, 738, 1206, 792), -30), ((1222, 772, 1262, 812), -44)): c = clone(c, *q)
    # stitched corner without picture
    void = ndi.binary_dilation((lum(b) < 6) & (Y > 925), iterations=3); void[:, :1500] = 0; j = np.where(void, 2 * (np.argmax(void, 0)[None] - 2) - Y, Y).clip(0, H - 1).astype(int); c = c[j, X.astype(int)]
    # lake: glare of snow and cloud softened, reflections of rock and wood stay
    lake = poly([(-9, 658.5), (913, 656.5), (915.5, 700)] + SHORE[2:] + [(1575, 960), (-9, 960)], .5) * ss(655, 659, Y); lc = lum(c); base = np.minimum(g(lc, (9, 26)), 74 + 0 * lc); over = np.clip(lc - base - 6, 0, None); c = c * (1 - lake[..., None] * (1 - ((lc - .62 * over) / np.maximum(lc, 1))[..., None]))
    tuft = g(lum(c), 1.5) - g(lum(c), 9); wob = noise((1, 7), 61)[470:471] * 3.5 + noise((1, 26), 62)[470:471] * 6; bank = Y + .45 * np.clip(tuft, -16, 16) > np.interp(X[0], *zip(*BANK)).clip(0, H)[None] + wob * ss(916, 990, X[:1]); bank = ndi.binary_opening(ndi.binary_closing(bank, np.ones((3, 3))), np.ones((3, 3))); bank &= (X > 914); own = np.where(lake > .5, 2, np.where(bank & (lake <= .5), 3, np.where(near & (X > 898), 2, 1))); own = np.where((X > 898) & (X < 916) & (Y > 655) & (own == 1), 2, own); own = np.where(((Y > 700) | (X > 1476)) & (own == 1), 2, own)
    m = np.dstack([np.clip(c, 4, 244), al * 255]).round().clip(0, 255).astype(np.uint8); m[m[..., 3] == 0] = 0; own = np.where(m[..., 3] > 0, own, 0).astype(np.uint8); winter = ss(96, 165, la) * valid * al; return m, own, dict(lake=lake * (own == 2), may_snow=winter, valid=valid, top=top)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

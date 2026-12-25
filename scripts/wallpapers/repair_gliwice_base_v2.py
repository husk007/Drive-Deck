#!/usr/bin/env python3
"""Gliwice, radio tower BASE V2: local repair of our own master (magenta original of 2026-12-02). No generation, no photo pixels.

After photos published by the city of Gliwice (gliwice.eu, looked at only):
1. Slender tower: every row of our own timber lattice is resampled to the concave outline read from the photo, bays are stacked so that the upper half has more and smaller panels.
2. Flat top with a small deck and four slanted aerial rods instead of a viewing gallery with a spire; 50 px of clearance. Weathered dark brown timber instead of orange.
3. Broadleaf trees, red shrubs and scattered bits taken out of BASE (trees come back in TRUNKS and seasons); clipped hedge along the park, distant woodland and houses.
4. Funnel-shaped park lamps at heights that fit the perspective, so that the tower keeps its scale. True alpha also between the beams, spill removed.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/gliwice-radiostacja-local-intake-527c9afc5262d6ea/master.png'
HEDGE = REPO / 'assets/wallpapers/scenes/mszczonow-kosciol/terrain_far.png'
AX, TOP, LEG, FOOT = 625., 66., 832., 861.
# outer edges of the legs on the master, platforms left out
SY = [100, 130, 166, 202, 226, 274, 310, 346, 382, 406, 442, 478, 514, 550, 586, 622, 658, 694, 730, 766, 826]
SL = [614.5, 612.5, 609, 606, 604, 598, 594, 589, 584, 580, 574, 568, 561, 554, 546, 537, 526, 516, 504, 492, 472]
SR = [638, 640, 643, 646, 649, 654, 658, 663, 668, 672, 678, 684, 691, 698, 705, 713, 723, 732, 743, 754, 772]
# half width of the real tower as a share of its height (photo from the entrance axis)
TF, TW = [0, .244, .467, .593, .778, 1], np.array([.023, .037, .074, .101, .152, .222]) * 1.08 / 2 * (LEG - TOP)
# target rows <- rows of the master; bays are stacked at horizontal beams
BAYS = [(72, 162, 103, 243), (162, 250, 103, 243), (250, 264, 240, 266), (264, 344, 300, 410), (344, 424, 300, 410), (424, 440, 406, 432), (440, 519, 432, 571), (519, 532, 568, 594), (532, 638, 596, 716), (638, 742, 596, 716), (742, LEG, 712, 826), (LEG, FOOT + 3, 826, 864)]
LAMPS = [(142, 878, 150), (388, 858, 66), (806, 858, 66), (1105, 860, 78), (1322, 870, 118), (1515, 908, 226)]      # foot x, foot y, height
HB = 848.                                                                                                             # foot of the clipped hedge
half = lambda y: np.interp((np.asarray(y, float) - TOP) / (LEG - TOP), TF, TW)
BUILDING = [(1078, 801.5), (1125.5, 801), (1125.5, 798), (1159, 783.5), (1224, 782.6), (1298, 796.5), (1298, 799), (1293.5, 800), (1293.5, 848), (1078, 848)]
BAND = lambda x0, y0, x1, y1, w: [(x0 - w, y0), (x0 + w, y0), (x1 + w, y1), (x1 - w, y1)]
LEGS = [[(503.5, 730), (523, 730), (494.5, 827), (473, 827)], [(568, 733), (583, 733), (571.5, 826), (553, 826)], [(688, 730), (707, 730), (724.5, 828), (706, 828)], [(731, 730), (743, 730), (772.5, 827), (757, 827)],
        BAND(602, 727, 494, 812, 5.5), BAND(547, 730, 500, 795, 4), BAND(527, 730, 557, 824, 4), BAND(662, 729, 572, 813, 5.5), BAND(615, 727, 706, 815, 5.5), BAND(655, 731, 694, 766, 4.5), BAND(708, 733, 762, 820, 4), BAND(732, 733, 721, 790, 3.5), BAND(722, 789, 760, 819, 4.5)]
PLINTHS = [[(462.5, 827), (502, 827), (505.5, 858), (457, 860)], [(544, 827), (578, 827), (580.5, 853.5), (541.5, 854.5)], [(698, 828.5), (737.5, 828.5), (740.5, 861), (695.5, 862)], [(751, 827), (782.5, 827), (784.5, 855), (749, 855)]]


def tower(c, f, al):
    """Tower alone, premultiplied, resampled at 4 x 4 samples per pixel."""
    low = np.maximum.reduce([poly(p, .3) for p in LEGS + PLINTHS]); t = np.clip((Y - 764) / 4, 0, 1); a = al * (1 - t) * (X > 440) * (X < 800) + low * t; s = np.where((t > 0)[..., None], c, f)
    ex = np.clip(np.minimum(s[..., 0], s[..., 2]) - s[..., 1] * .92, 0, None); s = s.copy(); s[..., 0] -= .5 * ex; s[..., 2] -= ex                                       # violet bolts and wires become grey iron
    a = np.where(Y < 100, 0, a); core = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2.2); wire = (a < .8) & (core < .30) & (Y < 764); a = np.where(wire, 0, a)                      # loose half-transparent wires
    p = np.dstack([s * a[..., None], a]); k = 4; x0, x1, y0, y1 = 500, 750, 60, 866; ys, xs = np.mgrid[y0 * k:y1 * k, x0 * k:x1 * k]; ys, xs = (ys + .5) / k, (xs + .5) / k; sy = np.full(ys.shape, 20.)
    for a0, a1, b0, b1 in BAYS: m = (ys >= a0) & (ys < a1); sy = np.where(m, b0 + (ys - a0) / (a1 - a0) * (b1 - b0), sy)
    l, r = np.interp(sy, SY, SL), np.interp(sy, SY, SR); u = (xs - AX) / half(np.minimum(ys, LEG)); sx = (l + r) / 2 + u * (r - l) / 2; q = np.dstack([ndi.map_coordinates(p[..., i], [sy - .5, sx - .5], order=1, cval=0) for i in range(4)]).reshape(y1 - y0, k, x1 - x0, k, 4).mean((1, 3))
    o = np.zeros((H, W, 4), np.float32); o[y0:y1, x0:x1] = q; a = o[..., 3]; rgb = o[..., :3] / np.maximum(a, 1e-3)[..., None]; g = lum(rgb); wood = np.clip((rgb[..., 0] / np.maximum(rgb[..., 2], 1) - 1.25) / .3, 0, 1) * (Y < LEG + .5)
    side = np.clip((X - AX) / np.maximum(half(np.clip(Y, TOP, LEG)), 1), -1, 1); lo = cv2.GaussianBlur((g[..., 0] * a), (0, 0), 1.2) / np.maximum(cv2.GaussianBlur(a, (0, 0), 1.2), .05); g2 = (g[..., 0] + .5 * (g[..., 0] - lo)) * (1.0 - .09 * side) * (1 + .05 * noise(4, 801)); v = np.clip(9 + .86 * g2, 14, 150)[..., None] * np.array([1.24, .97, .76], np.float32)
    blue = np.clip((rgb[..., 2] - rgb[..., 0] + 6) / 12, 0, 1); rgb = mix(rgb, g * .8, blue); rgb = mix(rgb, v, wood * .92); con = (Y >= LEG); rgb = np.where(con[..., None], lum(rgb) * np.array([1.02, 1.0, .95]) * .94, rgb); a = np.clip(a * 1.12, 0, 1); a = np.where(a < .05, 0, a); return rgb, a


def top(c, al):
    """Small dark deck, thin railing and four slanted aerial rods."""
    dk, md, lt = (52, 42, 34), (78, 62, 48), (112, 92, 72); it = []
    for s in (-1, 1):
        for tx, ty in ((27, 58), (25.5, 93.5)): x0, y0, x1, y1 = AX + s * 5, 75.5, AX + s * tx, ty; n = np.hypot(x1 - x0, y1 - y0); dx, dy = -(y1 - y0) / n * .62, (x1 - x0) / n * .62; it.append(('p', [(x0 + dx, y0 + dy), (x1 + dx * .8, y1 + dy * .8), (x1 - dx * .8, y1 - dy * .8), (x0 - dx, y0 - dy)], (64, 58, 54)))
    it += [('r', (AX - 8.2, 67, AX + 8.2, 82), dk), ('r', (AX - 8.2, 67, AX - 5.6, 82), md), ('r', (AX - 7.4, 67, AX - 6.6, 82), lt), ('r', (AX + 2, 70, AX + 4, 80), md), ('r', (AX - 3.4, 69.6, AX - .6, 74), (150, 160, 170)), ('r', (AX - 10.4, 65.4, AX + 10.4, 67.8), md), ('r', (AX - 10.4, 65.4, AX + 10.4, 66.2), lt), ('r', (AX - 9.6, 80.6, AX + 9.6, 82.6), md)]
    it += [('r', (x - .45, 59.4, x + .45, 65.6), dk) for x in (AX - 9.8, AX - 4.9, AX, AX + 4.9, AX + 9.8)] + [('r', (AX - 10.2, 59, AX + 10.2, 59.9), dk), ('r', (AX - 10.2, 62.2, AX + 10.2, 62.8), dk), ('r', (AX - .5, 51, AX + .5, 60), dk)]
    return sticker(c, al, AX - 30, 50, AX + 30, 97, it, seed=802)


def lamp(c, al, x, f, h, seed):
    """Tall slim post with a funnel-shaped glass head under a flat cap, as in the park."""
    k = h / 226.; t = f - h; dk, md, lt = (40, 47, 50), (66, 75, 78), (118, 128, 130); w = max(2.5 * k, .85); r = lambda y0, y1, q: [('r', (x - q, y0, x + q, y1), dk), ('r', (x - q * .75, y0, x - q * .1, y1), md), ('r', (x - q * .55, y0, x - q * .25, y1), lt)]
    it = r(t + 33 * k, f, w) + r(f - 46 * k, f - 1, max(4.2 * k, 1.2)) + r(f - 2 * k, f + .6, max(6.5 * k, 1.8)) + r(t + 30 * k, t + 36 * k, max(3.6 * k, 1.1))
    g = [(x - 13.5 * k, t + 5 * k), (x + 13.5 * k, t + 5 * k), (x + 4 * k, t + 31 * k), (x - 4 * k, t + 31 * k)]; it += [('p', g, dk), ('p', [(x - 11.6 * k, t + 6.5 * k), (x - .6 * k, t + 6.5 * k), (x - .5 * k, t + 29 * k), (x - 3 * k, t + 29 * k)], (206, 211, 208)), ('p', [(x + .6 * k, t + 6.5 * k), (x + 11.6 * k, t + 6.5 * k), (x + 3 * k, t + 29 * k), (x + .5 * k, t + 29 * k)], (180, 187, 187))]
    it += [('p', [(x - 17 * k, t + 5.4 * k), (x + 17 * k, t + 5.4 * k), (x + 14 * k, t + 1.6 * k), (x - 14 * k, t + 1.6 * k)], dk), ('p', [(x - 14 * k, t + 3 * k), (x + 6 * k, t + 3 * k), (x + 4 * k, t + 1.6 * k), (x - 13 * k, t + 1.6 * k)], md)]
    return sticker(c, al, x - 20 * k - 2, t - 2, x + 20 * k + 2, f + 3, it, seed=seed)


def glass(i): x, f, h = LAMPS[i]; k = h / 226.; t = f - h; return [(x - 11.6 * k, t + 6.5 * k), (x + 11.6 * k, t + 6.5 * k), (x + 3 * k, t + 29 * k), (x - 3 * k, t + 29 * k)]


def ground(c0):
    c = c0.copy(); tri = lambda x, a, n: a + n - np.abs((x - a) % (2 * n) - n)
    u = tri(X + 5 * noise(20, 811), 618, 70); v = cv2.remap(c0, u.astype(np.float32), Y, cv2.INTER_LINEAR); r2 = tri(Y, 858.5, 3); pv = cv2.remap(c0, u.astype(np.float32), r2.astype(np.float32), cv2.INTER_LINEAR); lw = cv2.remap(c0, (tri(X + 3 * noise(20, 812), 984, 44)).astype(np.float32), tri(Y, 848.5, 2.5).astype(np.float32), cv2.INTER_LINEAR)
    v = mix(v, pv, np.clip(857 - Y, 0, 1)); v = mix(v, lum(pv) * np.array([1.0, .98, .93]) * .86, (abs(Y - 853) < .6) * 1.); v = mix(v, lw, np.clip(853 - Y, 0, 1))                          # far edge of the paving with a kerb, lawn behind it
    m = np.clip((X - 200) / 3, 0, 1) * np.clip((948 - X) / 3, 0, 1) * (Y > 836) * np.clip((873.5 - Y) / 2, 0, 1); c = mix(c, v, m)                                   # paving and lawn under the old tower and beds
    def shift(x0, x1, y0, y1, dx, dy=0):
        n = np.arange(x1 - x0); w = np.clip((np.minimum(n, n[::-1]) + 1) / 4, 0, 1)[None, :, None]; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - w) + c0[y0 + dy:y1 + dy, x0 + dx:x1 + dx] * w
    shift(136, 150, 840, 882, 15); shift(1103, 1117, 838, 860, -15); shift(1249, 1266, 838, 866, 17, 1); shift(1506, 1526, 858, 914, -21, -6); shift(1506, 1526, 838, 858, -21); shift(1266, 1310, 857, 864, 0, -7); shift(1526, 1584, 884, 905, 62)
    for x0, x1, a, b in ((0, 203, 852, 861), (946, 1080, 850, 855), (1296, 1672, 849, 868)):                              # lawn right at the hedge without beds
        w = b - a
        for y in range(836, a): yy = a + (a - 1 - y) % (2 * w); yy = yy if yy < b else 2 * b - 1 - yy; c[y, x0:x1] = c0[yy, x0:x1]
    c[838:856, 944:971] = c[838:856, 973:1000].copy()
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; pk = np.clip((np.minimum(r, b) - g - 2) / 8, 0, 1) * (Y > 836); c = mix(c, lum(c) * np.array([1.02, 1.0, .95]), pk)
    red = np.clip((r - g - 16) / 14, 0, 1) * (Y > 836) * (Y < 885); c = mix(c, lum(c) * np.array([1.10, .98, .82]), red * .85); green = np.clip((c[..., 1] - c[..., 2] - 24) / 30, 0, 1); return mix(c, (lum(c) * .30 + c * .70) * np.array([1.0, .965, .98]), green)


BOXES = [(212, 334), (846, 938)]


def boxes(c0, c):
    """Two low clipped box hedges beside the paving, texture of our own box."""
    tx = c0[849:866, 848:936]; tx = np.concatenate([tx, tx[:, ::-1]], 1); z = np.zeros((H, W), np.float32); n = noise(2.2, 845) * .5
    for i, (a, b) in enumerate(BOXES):
        t = 851.5 + n; q = (Y - 851) / 16.5; v = np.dstack([ndi.map_coordinates(tx[..., k], [np.clip(q, 0, 1) * 16, np.mod(X - a + 40 * i, 175)], order=1) for k in range(3)]); v = (lum(v) * .3 + v * .7) * np.array([.86, .92, .86]); v = v * (1.22 - .62 * np.clip(q, 0, 1) - .12 * np.clip((X - b + 5) / 5, 0, 1))[..., None]
        s = np.clip((Y - 864) / 2, 0, 1) * np.clip((871 - Y) / 3, 0, 1) * np.clip((X - a) / 3, 0, 1) * np.clip((b + 7 - X) / 5, 0, 1); c = c * (1 - .32 * s)[..., None]; e = n[::-1]; m = np.clip(Y + .5 - t, 0, 1) * np.clip(867.5 + .5 * n - Y, 0, 1) * np.clip(X + .5 - a - e, 0, 1) * np.clip(b + e - X, 0, 1); c = mix(c, v, m); z = np.maximum(z, m)
    return c, z


def house(x, y, w, h, roof, wall, seed, gable):
    e = y - .46 * h; it = [('p', [(x - w / 2, e - 1), (x + w / 2, e - 1), (x + w / 2, y), (x - w / 2, y)], wall)]; R = np.array(roof)
    if gable: it += [('p', [(x - w * .54, e), (x - w * .30, y - h), (x + w * .42, y - h), (x + w * .54, e)], R), ('p', [(x - w * .5, y), (x - w * .5, e), (x - w * .30, y - h + 1.5), (x - w * .10, e), (x - w * .10, y)], np.array(wall) * .90), ('p', [(x - w * .54, e + .6), (x - w * .30, y - h - .4), (x - w * .07, e + .6), (x - w * .10, e + .6), (x - w * .30, y - h + 1.6), (x - w * .5, e + .6)], R * .8)]
    else: it += [('p', [(x - w * .55, e), (x - w * .28, y - h), (x + w * .28, y - h), (x + w * .55, e)], R), ('p', [(x + w * .28, y - h), (x + w * .55, e), (x + w * .22, e)], R * .82)]
    it += [('r', (x + w * .20, y - h - 2.4, x + w * .27, y - h + 2), R * .72), ('r', (x - w * .5, e, x + w * .5, e + .9), np.array(wall) * .72)]
    for q in ((-.35, -.24), (.02, .11), (.20, .29), (.36, .45)): it.append(('r', (x + w * q[0], e + .12 * h, x + w * q[1], e + .30 * h), (74, 82, 92)))
    return it


HOUSES = [(352, 846, 58, 36, (92, 94, 100), (206, 200, 186), 1, False), (455, 846, 44, 29, (142, 84, 66), (214, 204, 186), 2, True), (795, 846, 46, 30, (134, 78, 62), (210, 202, 188), 3, False), (968, 846, 54, 33, (96, 92, 94), (212, 200, 180), 4, True), (1404, 846, 56, 35, (140, 82, 64), (212, 204, 190), 5, True)]


def far(c0):
    """Distant woodland, a few houses and the clipped hedge along the park, hazier than the tower."""
    e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); src = c0[792:818, 2:108]; g = lum(src)[..., 0]; g = (g - g.mean()) / g.std(); g = np.concatenate([g, g[:, ::-1]], 1); h, w = g.shape; n = noise(16, 821)[400] * 2.6 + noise(4, 822)[400] * 1.5 + noise(1.3, 823)[400] * .8 + 1.8 * np.sin(X[0] / 210)
    t = 824.5 - n - 3 * np.clip((X[0] - 1330) / 300, 0, 1); d = ndi.map_coordinates(g, [np.clip((Y - t) * .9, 0, h - 1), (X * 1.5) % (w - 1)], order=1); a = np.clip(Y + .5 - t, 0, 1) * (Y < HB); e = mix(e, np.array([112, 121, 118]) + d[..., None] * np.array([8.5, 9, 8]) - (np.clip((Y - t) / 22, 0, 1) * 10)[..., None], a); z = np.maximum(z, a)
    for q in HOUSES:
        x, y, w0, h0, roof, wall, sd, gb = q; b, m = sticker(np.zeros_like(e), np.zeros_like(z), x - w0, y - h0 - 6, x + w0, y + 1, house(x, y, w0, h0, roof, wall, sd, gb), seed=830 + sd); b = b * .84 + np.array([150, 157, 160]) * .16; e = mix(e, b, m); z = np.maximum(z, m)
    D = np.asarray(Image.open(HEDGE).convert('RGBA')).astype(np.float32); ys, xs = np.nonzero((D[..., 3] > 250) & (D[..., 1] > D[..., 2] * 1.2) & (D[..., 1] > D[..., 0])); y0 = int(np.percentile(ys, 4)); sel = xs[(ys > y0) & (ys < y0 + 14)]; x0 = int(np.median(sel[sel < W // 2])) - 60; tx = D[y0:y0 + 34, x0:x0 + 120, :3]; tx = np.concatenate([tx, tx[:, ::-1]], 1); hh, ww = tx.shape[:2]
    ht = hedge_top(); a = np.clip(Y + .5 - ht, 0, 1) * (Y < HB) * (1 - (X > 1076) * (X < 1294)); v = np.dstack([ndi.map_coordinates(tx[..., i], [np.clip((Y - ht) / (HB - ht), 0, 1) * (hh - 1), (X * 1.35) % (ww - 1)], order=1) for i in range(3)]); v = v * (.88 + .05 * noise(14, 825))[..., None] + 10; e = mix(e, v, a); return e, np.maximum(z, a), a


def hedge_top(): return (np.interp(X[0], [0, 1076, 1294, 1671], [831, 831.5, 830, 824]) + .7 * noise(3, 824)[300])[None, :] * np.ones((H, 1), np.float32)


def building(c0):
    c = c0.copy(); c[800:850, 1251:1270] = c0[800:850, 1226:1245]; c[782:800, 1252:1263] = c0[781:799, 1241:1252]; c[803:838, 1106:1116] = c0[803:838, 1096:1106][:, ::-1]; c[838:850, 1104:1117] = c0[838:850, 1090:1103]; c[795:803, 1104:1117] = c0[795:803, 1088:1101]       # lamp posts out
    pk = np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1] + 1) / 6, 0, 1) * (Y < 801); c = mix(c, lum(c) * [.96, 1.0, 1.03], pk); a = poly(BUILDING, .3); r = ndi.distance_transform_edt(~(poly(BUILDING, 0) > .99) | (np.minimum(c[..., 0], c[..., 2]) - c[..., 1] > 22), return_distances=False, return_indices=True); c = c[r[0], r[1]]
    c, a = sticker(c, a, 1160, 768, 1230, 790, [q for x in (1172, 1212) for q in (('r', (x - 3.4, 774, x + 3.4, 786), (132, 86, 68)), ('r', (x + .8, 774, x + 3.4, 786), (104, 68, 56)), ('r', (x - 4.2, 773, x + 4.2, 775), (150, 142, 130)))], seed=841); return c, a


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al0 = matte(c0); e, z, hd = far(c0); g = ground(c0); own = np.where(z > 0, 1, 0); c, al = e, z
    b, ba = building(c0); c = np.where((ba > 0)[..., None], (b * ba[..., None] + c * (al * (1 - ba))[..., None]) / np.maximum(ba + al * (1 - ba), 1e-4)[..., None], c); al = ba + al * (1 - ba); own = np.where(ba > .4, 2, own)
    line = np.where((X > 1077) & (X < 1294), 845.5, HB - .5); gm = np.clip(Y - line + .5, 0, 1); shade = .26 * np.exp(-np.clip(Y - line, 0, None) / 2.2); c = mix(c, g * (1 - shade)[..., None], gm); al = np.maximum(al, gm); own = np.where(gm > .5, 3, own)
    c, hb = boxes(c0, c)
    t, a = tower(c0, f, al0); sh = np.zeros((H, W), np.float32)                                                         # soft contact under the footings
    for p in PLINTHS: xs = [AX + (x - 622) * half(LEG) / 150 for x, _ in p]; yb = LEG + (max(y for _, y in p) - 826) * (FOOT + 3 - LEG) / 38; cx, w = (min(xs) + max(xs)) / 2, (max(xs) - min(xs)) / 2; sh = np.maximum(sh, np.clip(1.25 - np.hypot((X - cx - 3) / (w + 6), (Y - yb) / 3.4), 0, 1))
    c = c * (1 - .38 * np.clip(sh, 0, 1) * (Y > 848))[..., None]; n = a + al * (1 - a); c = np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c); al = n; own = np.where((a > .30) | ((a > 0) & (own == 0)), 2, own); c, al = top(c, al); own = np.where((al > 0) & (own == 0), 2, own)
    for i, (x, y, h) in enumerate(LAMPS):
        s = np.clip(1.2 - np.hypot((X - x - 3) / (4 + .05 * h), (Y - y) / (1 + .010 * h)), 0, 1) * (Y > HB); c = c * (1 - .35 * s)[..., None]; e0, z0 = lamp(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), x, y, h, 850 + i); n = z0 + al * (1 - z0); c = np.where((z0 > 0)[..., None], (e0 * z0[..., None] + c * (al * (1 - z0))[..., None]) / np.maximum(n, 1e-4)[..., None], c); al = n; own = np.where(z0 > .3, 3, np.where((z0 > 0) & (own == 0), 3, own))
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; return m, own.astype(np.uint8), dict(hedge=hd * (own == 1), tower=a, box=hb)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

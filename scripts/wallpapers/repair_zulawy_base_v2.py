#!/usr/bin/env python3
"""Zulawy, the Dutch windmill in Palczewo BASE V2: the project's own master of 10 December 2026 taken apart. No generation, no outside pixels.

1. Painted sky -> true alpha along the horizon, the cap and the broken timbers.
2. Trees behind the farm, shrubs and three lone field trees are lifted off as mattes; fields, walls and turf run on under them.
3. The scrolled coping of the passage becomes a plain round brick arch with short wing walls sunk in the turf of the mound, as in the photograph of 2022.
Planes: back = horizon and fields, main = yard, mound, farm and mill, front = near meadow.
"""
import argparse, json
import cv2
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_mazury_base_v2 import H, L, REPO, W, X, Y, g, line, noise, over, ss

SRC = REPO / 'assets/wallpapers/candidates/region-zulawy-local-intake-cb1b50c32489728d/master.png'; HOR = 481.; x_ = X[0]
MILL = [(903, 318), (897, 306), (1116, 302), (1104, 318), (1110, 330), (1132, 440), (1144, 484), (1156, 540), (1177, 588), (1191, 611), (1189, 613), (1184, 616), (1184, 690), (817, 690), (817, 613), (811, 607), (811, 603), (832, 556), (846, 524), (861, 470), (870, 440), (881, 390), (891, 340)]
CAP = [(888, 304), (898, 287), (917, 271), (932, 259), (948, 250), (967, 240), (1000, 230), (1030, 231), (1065, 240), (1094, 258), (1112, 264), (1117, 290), (1130, 293), (1126, 302), (1106, 308), (901, 314)]
HOUSE = [(130, 571), (371, 565), (453, 655), (443, 660), (443, 760), (218, 768), (72, 736), (72, 645), (52, 655), (46, 652)]
BARN = [(395, 584), (410, 566), (598, 560), (664, 629), (655, 634), (655, 722), (440, 722), (440, 640), (395, 588)]
MOUND = [(655, 668), (690, 660), (720, 649), (745, 645), (780, 640), (816, 637), (1000, 640), (1185, 637), (1230, 641), (1275, 655), (1315, 667), (1380, 685), (1460, 712), (1540, 733), (1640, 745), (1673, 748)]      # upper edge of the main plane
YARD = [(-1, 656), (60, 655), (130, 655), (400, 660), (655, 668)]
FRONT = [(0, 848), (150, 846), (200, 836), (300, 812), (420, 806), (620, 822), (800, 840), (1000, 850), (1180, 838), (1400, 836), (1520, 818), (1672, 780)]
CX, CY = 1207.5, 745.      # centre of the arch
FAR = [(1258, 24, 45, 476, 523), (1425, 33, -78, 472, 529), (1562, 32, 60, 476, 531), (366, 30, 0, 497, 562), (717, 27, 0, 473, 524)]      # lone trees of the fields: x, half width, shift of the donor, rows


def curve(p, s=6): return ndi.gaussian_filter1d(np.interp(x_, *zip(*p)), s, mode='nearest').astype(np.float32)


def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255


def big(m, n): lab, _ = ndi.label(m, np.ones((3, 3))); k = np.bincount(lab.ravel()); k[0] = 0; return k[lab] > n


def fill(c, ok): j = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); return c[j[0], j[1]]


def fold(v, n): return np.abs((v % (2 * n - 2)) - (n - 1)).astype(np.float32)


def mixin(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]


def sky_of(c):
    ok = (Y < 470) & (c[..., 2] > 170) & (c[..., 2] - c[..., 0] > 18); ok = ndi.binary_erosion(ok, iterations=2); q = np.stack([np.ones_like(X), X / W, Y / H, (Y / H) ** 2, X * Y / W / H, (X / W) ** 2, (Y / H) ** 3], -1); r = q[ok][::37]
    return np.stack([q @ np.linalg.lstsq(r, c[..., i][ok][::37], rcond=None)[0] for i in range(3)], -1).astype(np.float32)


def lone(c, F):
    """Lone field trees: matte from blue and brightness against the fields without them."""
    lu, lf = c @ L, F @ L; a = np.zeros((H, W), np.float32)
    for x, w, _, y0, y1 in FAR:
        e = np.clip(1 - np.maximum(np.hypot((X - x) / (w + 4), (Y - (y0 + y1) / 2) / ((y1 - y0) / 2 + 3)) - .86, 0) * 8, 0, 1); k = np.clip((lf - lu - 8) / 34, 0, 1) * e; k[(Y > y1) | (Y < y0 - 2)] = 0; a = np.maximum(a, k)
    return a


def fields(c, sky, busy):
    """Horizon and fields without the trees: visible parts stay, the rest runs on in rows of the same picture."""
    f = c.copy()
    for x, w, s, y0, y1 in FAR[:3]:      # same rows beside the tree
        m = np.clip((w + 9 - np.abs(X - x)) / 6, 0, 1) * np.clip((Y - y0 + 6) / 3, 0, 1) * np.clip((y1 + 3 - Y) / 3, 0, 1); d = np.roll(c, -s, 1); f = mixin(f, d, m)
    don = f[:, 1330:1672]; n = don.shape[1]; D = don[np.arange(H)[:, None], fold(x_ + 90, n).astype(int)[None]]      # stubble of the right side; hidden behind the farm
    yy = np.where(Y > 668, 668 - (Y - 668) % 60, Y).astype(int); D = D[yy, X.astype(int)]
    ok = (~busy & ((Y < 655) | (X > 1186))) * 1.; ok[:, 850:1190] = 0; w = g(ok, (.6, 70)); low = g(f * ok[..., None], (.6, 70, 0)) / np.maximum(w, 1e-4)[..., None]; dl = g(D, (.6, 70, 0)); t = np.clip(w * 30, 0, 1) * ss(558, 548, Y) * ss(540, 450, X); D2 = D + (low - dl) * t[..., None]
    m = np.clip(g(ok, 2.5) * 2.4 - 1.4, 0, 1); m = np.where(X > 1186, np.where(busy, 0, m), m); m = m * np.clip((curve(MOUND)[None] + 14 - Y) / 6, 0, 1); return mixin(D2, f, m), f


def turf(c):
    """Meadow of the yard laid in perspective; used under the shrubs and beside the passage."""
    s = g(c[772:842, 300:690], (.4, .4, 0)); s = s - g(s, (14, 40, 0)) + s.mean((0, 1)) * .4 + g(s, (14, 40, 0)) * .6; h, w = s.shape[:2]; z = np.maximum((Y - HOR) / (807 - HOR), .3); o = 0; t = 0
    for i, zi in enumerate((.62, .85, 1.15)): k = ss(.33, .02, np.abs(np.log(z / zi))) if i == 1 else ss(.33, .02, np.log(z / zi) * (1 if i == 0 else -1)); k = k[..., None] + 1e-4; o = o + k * cv2.remap(s.astype(np.float32), fold(X / zi + 131 * i, w), fold(Y / zi + 37 * i, h), cv2.INTER_CUBIC); t = t + k
    return o / t


def passage(c):
    """Plain round arch: voussoirs of the master laid once more as an outer ring, turf above it."""
    r0, r1 = 37., 50.; ex, ey = X - CX, (Y - CY) * 1.0; r, th = np.hypot(ex, ey), np.arctan2(ey, ex); R1 = 71.; up = Y < CY
    ring = np.clip(R1 - r + .5, 0, 1) * np.clip(r - R1 + 12.5, 0, 1) * np.clip(CY - Y + 12, 0, 1)
    s = th + np.pi; q = (np.abs(((s * R1 / 47.) % (2 * 2.3)) - 2.3) + (np.pi - 2.3) / 2) - np.pi; rr = 38 + (r - R1 + 12) * .95; o = c.copy(); v = cv2.remap(c.astype(np.float32), (CX + rr * np.cos(q)).astype(np.float32), (CY - 1 + rr * np.sin(q)).astype(np.float32), cv2.INTER_CUBIC); o = mixin(o, v * .93, ring * up)
    body = np.where(up, np.clip(R1 - r + .5, 0, 1), poly([(1133, 740), (1281, 740), (1281, 812), (1133, 822)])); lw = poly([(1134, 736), (1134, 824), (1116, 819), (1078, 806), (1080, 788), (1096, 778), (1112, 760)]); rw = poly([(1278, 742), (1286, 741), (1340, 776), (1340, 812), (1278, 812)])
    cop = poly([(1280, 741), (1287, 739), (1343, 775), (1341, 783), (1284, 748)]); o = mixin(o, np.roll(c, (30, -4), (0, 1)) * .97, cop * (1 - ring)); e = np.maximum.reduce([body, lw, rw, cop]); return o, e


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); sky = sky_of(c0); c = c0; lu = c @ L; green = c[..., 1] - np.maximum(c[..., 0] * .94, c[..., 2])
    mill, house, barn = poly(MILL), poly(HOUSE), poly(BARN); near = np.where(X < 655, curve(YARD)[None], curve(MOUND)[None]); near = near - np.where(X > 655, 3, 0) + 1.5 * line(3, 5)[None]
    # back trees and shrubs: blue of the leaves is far below that of sky and fields
    zone = np.zeros((H, W), bool); zone[340:700, :338] = 1; zone[395:700, 398:700] = 1; zone[455:700, 640:870] = 1; zone[572:668, 1180:1318] = 1; zone &= Y < near + 26; zone &= ~((X > 336) & (X < 398) & (Y < 565)); zone &= ~((X > 340) & (X < 432) & (Y < 535)); zone &= ~((X > 684) & (X < 742) & (Y < 530)); solid = np.maximum.reduce([mill, house, barn])
    busy = ndi.binary_dilation(zone & (c[..., 2] < 84) & (lu < 128), iterations=3); busy |= (lone(c, np.full_like(c, 150.)) > .3); busy[535:575, 330:404] = 1; busy[:, 640:860] |= (Y[:, 640:860] > 572); F, f = fields(c, sky, busy | (solid > .02))
    dsk = np.sqrt(((c - sky) ** 2).sum(2)); above = Y < 480; ref = np.where((Y < 482)[..., None], sky, F); num = (ref[..., 2] - c[..., 2]) / np.maximum(ref[..., 2] - 46, 20); tr = np.clip((num - .16) / .56, 0, 1) * zone * (1 - np.where(above, mill, 0)); tr = np.where(big(tr > .3, 24) | ndi.binary_dilation(big(tr > .3, 24)), tr, 0)
    low = (Y > 560) & zone; tr = tr * ss(.24, .42, g(tr, 5)); tr = np.where(low, np.clip(tr * 1.5, 0, 1), tr); tr[Y > near + 6] = 0; tr = np.where((X > 1180) & (Y > near), 0, tr); leaf = np.clip((c - (1 - tr[..., None]) * ref) / np.maximum(tr, .25)[..., None], 0, 225); leaf[..., 2] = np.minimum(leaf[..., 2], leaf[..., 1] * .82); vis = (tr > .6) & (solid < .02); inner = ndi.binary_dilation(solid > .02, iterations=2) & zone & (solid > 0); leaf = np.where(((solid > .02) | (tr < .3))[..., None], fill(leaf, vis), leaf)
    tr = np.where(solid > .02, np.where(inner, fill(tr[..., None], solid < .02)[..., 0], 0), tr)
    lone_a = lone(c, np.where((Y < 483)[..., None], sky, F)); lone_c = c
    # sky matte: horizon, cap and timbers
    hz = np.clip(((sky - F)[..., 2] - 9) / 22, 0, 1); hz = np.where(Y > 486, 1, np.where(Y < 466, 0, hz)); hz = np.where(big(hz > .3, 20000) | ndi.binary_dilation(big(hz > .3, 20000)), hz, 0); F = np.where(((hz > .02) & (hz < .98))[..., None], fill(F, (hz >= .98) & (Y < 492)), F)
    tim = np.clip((dsk - 14) / 104, 0, 1) * (Y < 480) * (X > 828) * (X < 1140) * (1 - zone * (X < 866) * (Y > 440)); tim = np.clip(g(tim, .55) * 1.1 - .03, 0, 1); tim = np.where(big(tim > .3, 60) | ndi.binary_dilation(big(tim > .3, 60)), tim, 0); core = ndi.binary_erosion(ndi.binary_closing(tim > .4), iterations=2); hull = np.maximum(ndi.binary_erosion(mill > .9, iterations=2), ndi.binary_erosion(poly(CAP) > .9, iterations=3)); mill = np.where(Y < 476, np.maximum.reduce([tim, core * 1., hull * 1.]), mill)
    mc = np.where(((mill > .02) & (mill < .97))[..., None], fill(c, ndi.binary_erosion(mill > .97, iterations=1)), c)
    # walls under the shrubs
    A = c.copy(); d = np.roll(c, (-10, 97), (0, 1)); m = poly([(334, 676), (374, 672), (428, 668), (428, 760), (334, 760)]); A = mixin(A, d, g(m, 1.2)); shrub_b = m
    pl = np.roll(np.roll(c, -72, 1), 0, 0); k = poly([(443, 641), (556, 637), (556, 740), (443, 740)]) * (X < 552) ; k2 = np.roll(c, -112, 1); wall = np.where((X < 487)[..., None], k2 * .80, pl * .96); A = mixin(A, wall, g(k, .8) * (house < .5)); ev = 641.5 - (X - 450) * .055; A = np.where(((np.abs(Y - ev) < 2.2) & (X > 446) & (X < 556))[..., None], np.array([58, 54, 50.]) * (1 + .05 * noise((.6, 4), 3))[..., None], A); under = ((Y > ev + 2) & (Y < ev + 9) & (X > 446) & (X < 552)); A = np.where(under[..., None], A * .72, A)
    rf = poly([(446, 612), (500, 612), (522, 640), (454, 641)]) * (Y < ev - 1.5); A = mixin(A, np.roll(c, (-2, -70), (0, 1)), g(rf, .7) * (house < .5))
    sl_ = (Y - HOR) * .0009; u = 228 + (X - 218) % 43; q = 28 - fold(Y - sl_ * (X - 218) - 700, 28); v = 700 + q - .11 * (u - 222); br = cv2.remap(c, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC) * .97; gm = np.maximum(poly([(50, 662), (128, 588), (131, 770), (50, 770)]), poly([(128, 588), (133, 588), (133, 632), (168, 640), (217, 684), (217, 770), (128, 770)])); A = mixin(A, br * (1 - .35 * ss(12, 0, Y - (571 + .964 * (130 - X)) - 11))[..., None], gm)
    vg = poly([(130, 571), (46, 652), (50, 659), (131, 582)]) * (X < 106); u = 103 + fold(X - 103, 24); A = mixin(A, cv2.remap(c, u.astype(np.float32), (Y - (u - X) * .964).astype(np.float32), cv2.INTER_LINEAR), vg); wn = cv2.resize(c[679:725, 272:310], (29, 41), interpolation=cv2.INTER_AREA); wm = np.zeros((41, 29), np.float32); wm[2:-2, 2:-2] = 1; wm = g(wm, 1)[..., None]; A[681:722, 138:167] = A[681:722, 138:167] * (1 - wm) + wn * wm
    arc = np.maximum(house, barn); arc_c = np.where(((arc > 0) & (arc < .97) & (barn < .02))[..., None], fill(A, house > .97), A)
    # main ground
    T = turf(c); grd = c.copy(); bush = poly([(-2, 600), (60, 600), (130, 640), (190, 650), (190, 830), (165, 868), (-2, 880)]); hid = np.maximum(g(bush, 3), g(poly([(440, 690), (556, 690), (556, 742), (440, 742)]), 1.5)); lowT = T; grd = mixin(grd, lowT, np.clip(hid * 1.6, 0, 1)); edge = ndi.binary_dilation(busy, iterations=2) & (Y > near - 2) & (Y < near + 34) & (X < 860); edge |= (X > 1180) & (X < 1330) & (Y > near - 5) & (Y < near + 15) & ndi.binary_dilation(lu < 74, iterations=2); grd = mixin(grd, T, g(edge * 1., 2))
    P, pe = passage(c); old = poly([(1072, 806), (1100, 690), (1094, 668), (1118, 660), (1175, 650), (1240, 650), (1304, 668), (1300, 705), (1396, 764), (1394, 806), (1340, 818), (1130, 826)]); mt = np.array(c); don = c[682:790, 868:1068][:, ::-1]; dh, dw = don.shape[:2]; mt = don[fold(Y - 640, dh).astype(int), fold(X - 1205, dw).astype(int)]; mt = mt * (g(lu, 30) * 0 + 1.02)[..., None]; grd = mixin(grd, mt, g(old, 2.2))
    contact = np.clip(g(pe, 5) * 1.5, 0, 1) * (1 - pe); grd = grd * (1 - .30 * contact)[..., None]
    # turf in front of the walls: blades keep their own outline
    ga = A[..., 1] - np.maximum(A[..., 0] * .94, A[..., 2]); gk = np.clip((np.where(X < 660, ga, green) + 2) / 9, 0, 1); gk = np.clip(g(gk, .6) * 1.3 - .1, 0, 1); base_y = np.interp(x_, [120, 218, 330, 443, 444, 655, 656, 816, 850, 900, 945, 1000, 1080, 1100, 1185, 1186], [738, 752, 742, 727, 707, 700, 662, 657, 663, 671, 674, 672, 671, 655, 640, 640])[None]; bl = 2.5 * line(1.6, 8)[None] + 2 * line(5, 9)[None]
    cut = np.clip(Y - base_y + bl + .5, 0, 1); cut = np.maximum(cut, gk * ss(-26, -10, Y - base_y)); arc, mil = arc * (1 - cut), mill * (1 - cut); blades = np.clip(Y - (np.interp(x_, [1078, 1132, 1133, 1170, 1171, 1246, 1247, 1281, 1340], [803, 818, 816, 815, 810, 811, 812, 808, 806])[None] + 1.8 * line(1.5, 14)[None]) + .5, 0, 1)
    tuft = noise((2.2, 2.0), 17); r = np.hypot(X - CX, Y - CY); lip = np.clip((1.5 * tuft + 2.2 - (71 - r)) * .7, 0, 1) * (Y < CY - 8); pe = pe * (1 - blades) * (1 - lip * .85)
    hidden = ndi.binary_erosion(np.maximum.reduce([arc, mil, pe]) > .98, iterations=3); grd = np.where(hidden[..., None], T, grd)      # no copy of the walls under the architecture
    n0 = np.clip(Y - near + .5, 0, 1); fr = curve(FRONT)[None] + 2 * line(4, 21)[None]; front = np.clip(Y - fr + .5, 0, 1)
    rgba = lambda v, q: (lambda z: np.where(z[..., 3:] == 0, 0, z))(np.dstack([np.clip(v, 4, 246), np.where(q < .02, 0, q) * 255]).round().clip(0, 255).astype(np.uint8))
    aa = over(np.dstack([arc_c, arc]).astype(np.float32), np.dstack([mc, mil]).astype(np.float32)); aa = over(aa, np.dstack([P, pe]).astype(np.float32)); Fa, N, AR = rgba(F, hz), rgba(grd, n0), rgba(aa[..., :3], aa[..., 3]); im = Image.fromarray(Fa); im.alpha_composite(Image.fromarray(N)); im.alpha_composite(Image.fromarray(AR)); B = np.array(im); B[B[..., 3] == 0] = 0
    # shrubs in front of the walls
    dark = np.clip((88 - lu) / 22, 0, 1) * (c[..., 0] - c[..., 1] < 9); yg = np.clip((c[..., 1] - c[..., 2] - 34) / 14, 0, 1) * (c[..., 0] - c[..., 1] < 8); key = np.maximum(dark, yg * ss(.25, .5, g(dark, 2.6))); rag = g(noise((3, 3), 31), 1) * 6; dome = lambda x, y, a, b, k: np.clip((1 - np.hypot((X - x) / a, (Y - y) / b)) * k + rag * .12, 0, 1)
    left = np.clip((Y - np.interp(x_, [0, 30, 60, 100, 130, 192], [616, 616, 636, 640, 632, 650])[None] + rag) / 4, 0, 1) * np.clip((np.interp(x_, [0, 100, 150, 192], [850, 850, 838, 820])[None] - Y + rag) / 5, 0, 1) * (X < 190); stem = poly([(16, 780), (24, 780), (38, 846), (30, 852)]) + poly([(56, 806), (62, 808), (50, 850), (40, 850)]); key_l = np.maximum(np.where((X < 100) & (Y > 668), np.maximum(key, np.clip(g(key, 2) * 2.2 - .5, 0, 1)), key), stem.clip(0, 1))
    bs = np.maximum.reduce([left * key_l, dome(490, 676, 48, 62, 9) * key * (Y > 622) * np.clip((c[..., 1] - c[..., 2] - 7) / 7, 0, 1), dome(379, 718, 45, 33, 7) * key * (Y > 688)]).astype(np.float32)
    bs = np.where(big(bs > .3, 12) | ndi.binary_dilation(big(bs > .3, 12)), bs, 0); sl = np.where((bs < .6)[..., None], fill(c, (bs > .85) & (c[..., 1] - c[..., 0] > -2)), c); sl = np.where((c[..., 0] - c[..., 1] > 6)[..., None], fill(c, (bs > .85) & (c[..., 1] - c[..., 0] > -2)), sl)
    return dict(base=B, far=Fa, near=N, arch=AR, occ=dict(back=Fa[..., 3] / 255., main=1 - (1 - N[..., 3] / 255. * 1.) * (1 - AR[..., 3] / 255.), front=np.maximum(front * (1 - AR[..., 3] / 255.), 0)), tree=tr, leaf=leaf, lone=lone_a, lone_c=c, shrub=bs, shrub_c=sl, mill=mil, house=arc * (house > .5), barn=arc * (house <= .5), portal=pe, d=Y - fr, near_y=near, fields=F)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'tree_px': int((r['tree'] > .5).sum()), 'shrub_px': int((r['shrub'] > .5).sum())}))

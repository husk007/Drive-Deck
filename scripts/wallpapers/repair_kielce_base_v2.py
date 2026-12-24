#!/usr/bin/env python3
"""Kielce, Palace of the Krakow Bishops BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

After the courtyard photo by Marcin Karpinski (looked at only):
1. Towers: slimmer and taller lanterns, thin rods with a ball in place of the ornate crosses; the frame moved down by DY rows, so the right tip gets air.
2. Main facade: nine window axes (three small, three large, three small), broken pediments over the windows, sgraffito friezes under the cornices.
3. Loggia in dark brown marble with entablature, balustrades in the side arches, three cartouches and four small obelisks.
4. Screen wall without the green roof behind it, with a portal and an obelisk. True alpha from the chroma key, spill and olive edges removed.
5. Hard ownership: rear lanterns / palace with towers and arcades / paving and lawns.
All coordinates in this file are rows of the untouched master; build() returns the shifted frame.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/kielce-palac-biskupow-local-intake-04a0dad205b33eed/master.png'
DY = 24
# axis, foot of the lantern, end of the flared roof, top of the new rod, centre and radius of its ball
TOWERS = dict(L=(290.5, 372, 408, 172, 181, 192), R=(1330, 299, 338, 42, 52, 72))
SLIM, TALL = .82, 1.12
# old windows: hood (x0, x1, y0, y1), frame, sill; new axes are placed with the width factor NARROW
NARROW = .90
OLD = dict(L1=((490, 540, 583.5, 592), (496.5, 536), (494.5, 535.5, 650.5, 655.5)), L2=((564.5, 613.5, 582, 591), (571, 609.5), (568, 611, 649.5, 655)), l1=((491.5, 539, 715, 721), (497, 535.5), (495, 535.5, 779, 784)), l2=((565.5, 613, 714, 720.5), (571, 609.5), (568.5, 610.5, 779, 784)),
           R1=((1024, 1077.5, 573, 581), (1030, 1072), (1028, 1074, 644.5, 650.5)), R2=((1100, 1154, 571, 579.5), (1106, 1149), (1104, 1151, 643.5, 650)), r1=((1025, 1077, 713, 719.5), (1030, 1072), (1028, 1074, 780.5, 786.5)), r2=((1101, 1154, 713, 719.5), (1106, 1149), (1104, 1151, 780.5, 786.5)))
NEW = [('L1', 496.5), ('L1', 543), ('L2', 589.8), ('l1', 496.5), ('l1', 543), ('l2', 589.8), ('R1', 1036.5), ('R1', 1089), ('R2', 1141.5), ('r1', 1036.5), ('r1', 1089), ('r2', 1141.5)]
CLEAN = [((483, 548, 616), 580, 657, -.012), ((483, 548, 616), 711, 787, -.004), ((1017, 1087, 1164), 569, 653, -.022), ((1017, 1087, 1164), 709, 789, 0)]
# hood lines that get a broken pediment besides the moved windows: large windows, tower windows
HOODS = [(669, 549, 748, 547, 9), (775, 547, 855, 543.5, 9), (883.5, 543.5, 965, 541, 9), (249, 578.8, 297, 578.8, 6.5), (341, 582.7, 374, 587.5, 5.5), (249.5, 713, 297.5, 713, 6.5), (341.5, 715, 376, 717.7, 5.5), (1314.5, 553, 1371, 552, 7.5), (1235.5, 565.5, 1272.5, 558.5, 6), (1314.5, 708.5, 1371, 708, 7.5), (1235.5, 712, 1272, 709.5, 6),
         (256, 459.3, 293, 458.6, 5.5), (342, 465.5, 366, 471.5, 4.5), (1320, 409, 1364.5, 407, 6.5), (1244, 428.5, 1270, 419, 5), (1411.5, 412.5, 1432, 419.5, 4.5)]
# frieze bands: polylines of the upper and the lower edge
FRIEZE = [([(463, 532.5), (617, 527)], [(463, 541.5), (617, 537)]), ([(628, 526), (990, 516.5)], [(628, 536.5), (990, 527.5)]), ([(1013, 516), (1192, 511.5)], [(1013, 526.5), (1192, 522)]),
          ([(202, 438.5), (223, 425.5), (324, 425.5), (379, 441)], [(202, 446.5), (223, 433.5), (324, 433.5), (379, 449)]), ([(200, 544.5), (221.5, 534.5), (326, 534), (386, 545.5)], [(200, 553), (221.5, 543), (326, 542.5), (386, 554)]),
          ([(1227, 387), (1287, 363.5), (1399, 359), (1441, 373.5)], [(1227, 399), (1287, 375.5), (1399, 371), (1441, 386.5)]), ([(1226, 514), (1287, 497.5), (1403, 494.5), (1446, 506)], [(1226, 525), (1287, 508.5), (1403, 505.5), (1446, 517.5)])]
ARCHES = [(668.8, 747.8, 688.5), (775, 854.5, 688), (884.5, 967.5, 687)]            # openings of the loggia: x0, x1, crown row
SLAB = lambda x: np.interp(x, [641, 992], [677, 674.5])
GONE = [[(388.5, 520), (446, 520), (460.5, 530), (460.5, 597.5), (388.5, 597.5)], [(1209.5, 500), (1207.5, 520), (1201, 540), (1194.5, 556), (1194.5, 582.5), (1222.3, 582.5), (1222.3, 500)]]
CHIMNEY = [[(1176.5, 456), (1205, 456), (1205, 489), (1192.5, 489), (1191, 476.5), (1185, 471.5), (1177.5, 466.5)], [(1134.3, 433.3), (1143.7, 433.3), (1143.7, 454), (1134.3, 446)]]            # stray chimneys of the rear lantern on the right
FOOT = ([0, 30, 31, 90, 131, 183, 218, 219, 392, 393, 625, 640, 672, 745, 777, 854, 882, 966, 990, 1008, 1220, 1221, 1393, 1426, 1427, 1467, 1468, 1515, 1521, 1580, 1606, 1671], [835, 835, 829, 829, 830, 826, 826, 826, 825, 822, 823, 823.5, 819, 823.5, 823, 822, 823.5, 819, 823.5, 825, 827, 831, 834, 839, 841, 841, 850, 850, 861, 861, 877, 878])
STONE = np.array([206, 168, 134.])


def sticker(c, al, x0, y0, x1, y1, items, k=8, seed=0):
    """Small drawn detail: list of (kind, geometry, colour) in frame coordinates, supersampled, with a faint grain."""
    x0, y0, x1, y1 = int(x0), int(y0), int(np.ceil(x1)), int(np.ceil(y1)); w, h = x1 - x0, y1 - y0; im = Image.new('RGBA', (w * k, h * k)); d = ImageDraw.Draw(im); q = lambda p: [((x - x0) * k, (y - y0) * k) for x, y in p]
    for kind, g, col in items:
        col = tuple(int(v) for v in col)
        if kind == 'p': d.polygon(q(g), fill=col + (255,))
        elif kind == 'e': a, b = q([(g[0], g[1]), (g[2], g[3])]); d.ellipse([*a, *b], fill=col + (255,))
        else: a, b = q([(g[0], g[1]), (g[2], g[3])]); d.rectangle([*a, *b], fill=col + (255,))
    v = np.asarray(im, np.float32); a = v[..., 3:] / 255; f = lambda z: z.reshape(h, k, w, k, -1).mean((1, 3)); a1 = f(a); rgb = f(v[..., :3] * a) / np.maximum(a1, 1e-4); a1 = a1[..., 0]
    s = np.s_[y0:y1, x0:x1]; rgb = rgb * (1 + .035 * noise(.8, 300 + seed)[s])[..., None]; c = c.copy(); al = al.copy(); under = al[s]; o = a1 + under * (1 - a1); c[s] = (rgb * a1[..., None] + c[s] * (under * (1 - a1))[..., None]) / np.maximum(o, 1e-4)[..., None]; al[s] = o; return c, al


def lanterns(f, al):
    """Openings cleared of the painted white, then the lantern warped about its axis: narrower and taller."""
    for x0, y0, x1, y1 in ((1282, 215, 1386, 285), (252, 308, 334, 360), (1127, 436, 1176, 457), (500, 446, 524, 472)):
        z = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1); bad = z & ((f[..., 1] < np.maximum(f[..., 0], f[..., 2]) - 5) & (lum(f)[..., 0] > 95) | (lum(f)[..., 0] > 196)); soft = cv2.GaussianBlur(bad.astype(np.float32), (0, 0), .6); al = al * (1 - np.clip(1.6 * soft, 0, 1)); g = z & ~bad; l = lum(f); f = np.where((z & (soft > .05))[..., None], np.minimum(l, 90) * np.array([.86, 1.02, .92]), f)
    p = np.dstack([f * al[..., None], al]); out = p.copy()
    for cx, y0, y1, tip, ball, stem in TOWERS.values():
        rod = np.clip(1.0 - abs(X + .5 - cx - .3) , 0, 1) * np.clip(Y - tip, 0, 1) * (Y < stem - 5); b = np.clip(2.6 - np.hypot(X + .5 - cx - .3, Y + .5 - ball), 0, 1); r = np.maximum(rod, b); z = (abs(X - cx) < 24) & (Y < stem - 6.5); p = np.where(z[..., None], 0, p); p = np.where((r * (Y < stem - 4))[..., None] > 0, np.dstack([np.broadcast_to(np.array([52, 60, 56.]), (H, W, 3)) * r[..., None], r]), p)
        half = 74 if cx > 1000 else 60; yy = np.where(Y < y0, y0 - (y0 - Y) / TALL, Y); sx = np.interp(yy, [y0, y1], [SLIM, 1]); q = np.dstack([ndi.map_coordinates(p[..., i], [yy, cx + (X + .5 - cx) / sx - .5], order=1) for i in range(4)]); z = (abs(X - cx) < 105) & (Y < y1) & (Y > y0 - (y0 - tip) * TALL - 6); out = np.where(z[..., None], q, out)
    al = np.clip(out[..., 3], 0, 1); return out[..., :3] / np.maximum(al, 1e-3)[..., None], al


def facade(c, al):
    s0 = c.copy(); n = 1 + .016 * noise(.8, 11) + .012 * noise(5, 12)
    for xs, y0, y1, k in CLEAN:      # plaster between clean columns; string course and joints follow the slope k
        col = []
        for x in xs: v = np.dstack([ndi.map_coordinates(s0[..., i], [Y + k * (x - X), np.full_like(X, x + d)], order=1) for d in (-2, -1, 0, 1, 2) for i in range(3)]).reshape(H, W, 5, 3).mean(2); col.append(v)
        t = np.clip((X - xs[0]) / (xs[1] - xs[0]), 0, 1)[..., None]; u = np.clip((X - xs[1]) / (xs[2] - xs[1]), 0, 1)[..., None]; v = np.where((X < xs[1])[..., None], col[0] * (1 - t) + col[1] * t, col[1] * (1 - u) + col[2] * u) * n[..., None]
        m = np.clip(np.minimum(X - xs[0], xs[2] - X) / 5, 0, 1) * np.clip(np.minimum(Y - y0, y1 - Y) / 3, 0, 1); c = mix(c, v, m)
    peds = list(HOODS)
    for key, cx in NEW:
        (a, b, y0, y1), (fa, fb), (sa, sb, s1, s2) = OLD[key]; old = (fa + fb) / 2; sl = -.012 if key[0] in 'L' else -.022 if key[0] == 'R' else 0; dy = sl * (cx - old); xx, yy = old + (X + .5 - cx) / NARROW - .5, Y - dy
        m = np.maximum.reduce([poly([(a, y0), (b, y0), (b - 1.5, y0 + 3.5), (fb, y1 + 1), (fa, y1 + 1), (a + 1.5, y0 + 3.5)], 0), poly([(fa, y1), (fb, y1), (fb, s1 + 1), (fa, s1 + 1)], 0), poly([(sa, s1), (sb, s1), (sb, s2), (sa, s2)], 0)]); w = lambda v: ndi.map_coordinates(v, [yy, xx], order=1); c = mix(c, np.dstack([w(s0[..., i]) for i in range(3)]), cv2.GaussianBlur(w(m), (0, 0), .4)); half = (b - a) / 2 * NARROW - .5; peds.append((cx - half, y0 + 2.2 + dy, cx + half, y0 + 1.2 + dy, 6.2))
    for i, (xa, ya, xb, yb, h) in enumerate(peds):
        at = lambda t, v: (xa + (xb - xa) * t, ya + (yb - ya) * t - v); t = 3.0 if h < 8 else 4.0; shade = [poly([at(a, h * .9), at(b, 0), at(b2, 0)], .8) for a, b, b2 in ((.43, .10, .43), (.57, .90, .57))]; c = c * (1 - .10 * np.maximum(*shade))[..., None]; it = []
        for a, b in ((0, .43), (1, .57)): d = .115 if a == 0 else -.115; it += [('p', [at(a, -.2), at(b, h), at(b, h - t), at(a + d, -.2)], (188, 154, 116)), ('p', [at(a, -.2), at(b, h), at(b, h - .9), at(a + d * .4, -.2)], (84, 76, 68))]
        c, al = sticker(c, al, xa - 2, min(ya, yb) - h - 2, xb + 2, max(ya, yb) + 2, it, seed=i)
    return c, al


def friezes(c, al):
    K = 4; ys, xs = [(np.mgrid[0:H * 1, 0:W][i])[..., None] for i in (0, 1)]; o = (np.arange(K) + .5) / K; oy, ox = [v.ravel() for v in np.meshgrid(o, o, indexing='ij')]
    for up, lo in FRIEZE:
        ax, ay, bx, by = *np.array(up).T, *np.array(lo).T; y0, y1, x0, x1 = int(min(ay)) - 1, int(max(by)) + 2, int(ax[0]), int(ax[-1]) + 1; yy, xx = ys[y0:y1, x0:x1] + oy, xs[y0:y1, x0:x1] + ox; t, b = np.interp(xx, ax, ay), np.interp(xx, bx, by); h = b - t; v = (yy - t) / h
        L = np.cumsum(np.r_[0, np.where(np.diff(ax) < 65, 1.25, 1.) * np.diff(ax)]); s = np.interp(xx, ax, L) / (2.3 * np.median(h)); inside = (v > 0) & (v < 1); px = 1 / h; lw = .85 * px / 2
        ink = abs(v - .5 - .27 * np.sin(2 * np.pi * s)) < lw * 1.1; ph = (s % .5) * 2 - .5; side = np.where((s % 1) < .5, 1, -1); dx, dv = ph * 1.15, v - .5 + .10 * side; r = np.hypot(dx, dv); ang = np.arctan2(dv * side, dx); ink |= abs(r - .27 + .05 * ang / np.pi) < lw; ink |= r < .08; ink |= (np.hypot(abs(ph) - .42, dv - side * .05) < .08); edge = (v < 1.1 * px) | (v > 1 - 1.1 * px)
        cov = inside.mean(-1); k = ((ink | edge) & inside).mean(-1); s2 = np.s_[y0:y1, x0:x1]; l = ndi.gaussian_filter(lum(c)[s2][..., 0], 5)[..., None] / 205.; l = np.clip(l * 1.3, .84, 1.); g = np.array([240, 228, 202.]) * l; q = c[s2]; q = q * (1 - cov[..., None]) + g * cov[..., None]; c = c.copy(); c[s2] = q * (1 - .66 * k[..., None]) + np.array([72, 62, 54.]) * .66 * k[..., None]
    return c, al


def opening(x0, x1, top, foot, grow=0):
    x0, x1, top = x0 - grow, x1 + grow, top - grow; r = (x1 - x0) / 2; return [(x0, foot)] + [((x0 + x1) / 2 - r * np.cos(t), top + r * 1.04 * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 40)] + [(x1, foot)]


def loggia(c, al):
    front = poly([(641, 678), (992, 675.5), (992, 823.5), (641, 824)], .3); hole = np.maximum.reduce([poly(opening(*a, 818), .3) for a in ARCHES]); base = np.maximum.reduce([poly([(a, 811), (b, 811), (b, 824), (a, 824)], .3) for a, b in ((639, 673), (744, 778.5), (852.5, 886), (964.5, 993))] + [poly([(a, 733), (b, 733), (b, 738.5), (a, 738.5)], .3) for a, b in ((640, 672), (744, 777.5), (852, 885), (966, 993))]); m = np.maximum(front * (1 - hole), base)
    l = lum(c); g = l - cv2.GaussianBlur(l[..., 0], (0, 0), 8)[..., None]; v = np.clip(.56 * l + .55 * g + 5 * noise(1.0, 21)[..., None] + 4 * noise(2.6, 22)[..., None], 26, 170); rise = np.clip((742 - Y) / 6, 0, 1)[..., None]; c = mix(c, v * (1 - .16 * rise) * np.array([1.22, .96, .80]), m * .96)
    it = []; e = lambda x, d: (x, SLAB(x) + d); it += [('p', [e(636, -5), e(997, -5), e(997, -2.4), e(636, -2.4)], (124, 106, 94)), ('p', [e(637.5, -2.6), e(995.5, -2.6), e(994, .5), e(639, .5)], (84, 70, 62)), ('p', [e(640, .4), e(993, .4), e(993, 5.5), e(640, 5.5)], (108, 84, 70)), ('p', [e(640, 5.2), e(993, 5.2), e(993, 6.4), e(640, 6.4)], (62, 52, 47))]
    c = c * (1 - .16 * poly([e(628, -4), e(636, -4), e(640, 8), e(640, 60), e(633, 40)], 2))[..., None]
    for x in (656, 761, 869, 980): t = SLAB(x) - 5; it += [('r', (x - 3, t - 3.5, x + 3, t), (150, 120, 96)), ('p', [(x - 2.1, t - 3.5), (x + 2.1, t - 3.5), (x + .5, t - 23), (x - .5, t - 23)], (216, 182, 150)), ('p', [(x + .3, t - 3.5), (x + 2.1, t - 3.5), (x + .5, t - 23), (x + .1, t - 23)], (170, 136, 108))]
    for a in ARCHES:                                                                                   # cartouche: plinth, scrolled shield, light oval, crown
        x = (a[0] + a[1]) / 2; t = SLAB(x) - 5; it += [('r', (x - 11, t - 7, x + 11, t), (92, 80, 72)), ('r', (x - 12, t - 8, x + 12, t - 6.6), (132, 116, 104)), ('e', (x - 7.6, t - 22, x + 7.6, t - 7), (76, 66, 60)), ('e', (x - 9, t - 14, x - 4, t - 8), (112, 98, 88)), ('e', (x + 4, t - 14, x + 9, t - 8), (90, 78, 70)), ('e', (x - 4.4, t - 20, x + 4.4, t - 9.6), (196, 178, 150)), ('e', (x - 2.2, t - 17.6, x + 2.2, t - 12), (148, 84, 62)), ('p', [(x - 4.6, t - 21), (x + 4.6, t - 21), (x + 5.4, t - 26), (x + 2.4, t - 23.6), (x, t - 27.5), (x - 2.4, t - 23.6), (x - 5.4, t - 26)], (190, 150, 74))]
    for j in (0, 2):                                                                                   # balustrades of the side arches
        a, b = ARCHES[j][0] + 1, ARCHES[j][1] - 1; y = 791.5; it += [('r', (a, y, b, y + 3.6), (126, 106, 94)), ('r', (a, y + 3, b, y + 4.6), (70, 58, 52)), ('r', (a, 813.5, b, 818.5), (108, 91, 81))]; n = 9; mid = (a + b) / 2
        for i in range(n): x = a + (i + .5) * (b - a) / n; it += [('r', (x - 2.2, y + 4.6, x + 2.2, y + 6.4), (112, 94, 84)), ('p', [(x - 1.2, y + 6), (x + 1.2, y + 6), (x + 2.7, y + 14), (x + 1.5, y + 19), (x + 2.2, 813.6), (x - 2.2, 813.6), (x - 1.5, y + 19), (x - 2.7, y + 14)], (134, 106, 90)), ('p', [(x + .4, y + 6), (x + 1.2, y + 6), (x + 2.7, y + 14), (x + 1.5, y + 19), (x + 2.2, 813.6), (x + .8, 813.6), (x + .5, y + 19), (x + 1.2, y + 14)], (86, 72, 64))]
        it += [('r', (mid - 5, y + 4.4, mid + 5, 814), (104, 88, 78)), ('e', (mid - 3.4, y + 8, mid + 3.4, y + 17.5), (150, 130, 114))]
        c = c * (1 - .30 * poly([(a, y + 4), (b, y + 4), (b, 818), (a, 818)], .8))[..., None]
    return sticker(c, al, 634, 640, 999, 820, it, seed=40)


def screen(c, al):
    for i, p in enumerate(GONE): al = al * (1 - poly(p, .25) * (1 if i else (Y < 597.4))) 
    q = 1 + .0 * X; it = [('p', [(389, 597), (460.5, 597), (460.5, 599.5), (389, 599.5)], (92, 84, 76)), ('p', [(389, 599.4), (460.5, 599.4), (460.5, 603), (389, 603)], (196, 164, 126))]
    it += [('r', (415, 590.5, 433, 597.4), (196, 166, 132)), ('r', (414, 589.4, 434, 591.4), (222, 196, 164)), ('e', (416.5, 585.4, 420.7, 589.8), (120, 100, 84)), ('e', (427.3, 585.4, 431.5, 589.8), (104, 88, 74)), ('p', [(416.8, 586), (431.2, 586), (426.3, 527), (424, 523.5), (421.7, 527)], (214, 178, 146)), ('p', [(424.6, 586), (431.2, 586), (426.3, 527), (424, 523.5)], (176, 142, 114))]
    # portal: surround of dressed stone, arched wooden door, broken pediment, two steps
    x, f = 424.5, 822; st, dk, lt = (206, 168, 132), (150, 118, 90), (226, 194, 158); it += [('r', (x - 21, 757, x + 21, f), st), ('r', (x - 21, 757, x - 19.6, f), lt), ('r', (x + 19.4, 757, x + 21, f), dk)]
    it += [('r', (x + s - 6.2 * (s < 0), y, x + s + 6.2 * (s > 0), y + .8), dk) for s in (-14.6, 14.6) for y in range(766, 818, 9)]
    it += [('p', opening(x - 15.4, x + 15.4, 760, f - 3), lt), ('p', opening(x - 13.4, x + 13.4, 762, f - 3), (70, 48, 34)), ('p', opening(x - 12.4, x + 12.4, 763.4, f - 3), (112, 74, 48))]
    it += [('r', (x + i * 4.1 - .35, 768 + abs(i) * 1.6, x + i * 4.1 + .35, f - 3), (76, 50, 34)) for i in (-2, -1, 1, 2)] + [('r', (x - .6, 764, x + .6, f - 3), (50, 34, 26)), ('r', (x - 12.4, 775, x + 12.4, 776.2), (80, 54, 38)), ('e', (x + 1.4, 796, x + 3.2, 797.8), (196, 168, 104))]
    it += [('r', (x - 24.5, 750.5, x + 24.5, 757.4), (196, 158, 122)), ('r', (x - 26, 748.6, x + 26, 751.4), lt), ('r', (x - 24.5, 756.4, x + 24.5, 757.6), dk)]
    for s in (-1, 1): it += [('p', [(x + s * 26.5, 748.8), (x + s * 5, 740), (x + s * 5, 744.6), (x + s * 14, 748.8)], (196, 158, 122)), ('p', [(x + s * 26.5, 748.8), (x + s * 5, 740), (x + s * 5, 741.2), (x + s * 23.5, 748.8)], (88, 78, 70))]
    it += [('r', (x - 23, f - 3, x + 23, f), (176, 140, 118)), ('r', (x - 23, f - 3, x + 23, f - 2.2), (214, 182, 156)), ('r', (x - 26, f, x + 26, f + 3.2), (166, 130, 110)), ('r', (x - 26, f, x + 26, f + .8), (210, 178, 152))]
    c = c * (1 - .16 * poly([(x + 20, 752), (x + 30, 756), (x + 26, 822), (x + 20, 822)], 1.6))[..., None]; return sticker(c, al, 388, 520, 462, 827, it, seed=60)


def tone(c, al, own):
    """Dressed stone less orange; olive chroma remnants on tower edges take the colour of the stone."""
    cu = (Y < 520) * np.clip((c[..., 1] - c[..., 0] - 4) / 10, 0, 1) * (ndi.distance_transform_edt(al > .5) < 14); k = np.dstack([np.maximum(c[..., 0], .66 * c[..., 1]), c[..., 1], np.maximum(c[..., 2], .84 * c[..., 1])]); c = mix(c, k * lum(c) / np.maximum(lum(k), 1), cu.astype(np.float32))
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; near = ndi.distance_transform_edt(al > .5) < 9; l = lum(c); ol = np.clip((.74 - b / np.maximum(g, 1)) / .08, 0, 1) * np.clip((g / np.maximum(r, 1) - .80) / .05, 0, 1) * (l[..., 0] > 55) * near * (own == 2) * (Y > 350) * (Y < 800); c = mix(c, l * np.array([1.13, .97, .78]), cv2.GaussianBlur((ol * (abs(X - 836) > 400)).astype(np.float32), (0, 0), .5))
    s = np.clip((c[..., 0] - c[..., 2] - 48) / 26, 0, 1) * np.clip((lum(c)[..., 0] - 90) / 40, 0, 1) * (own == 2) * (c[..., 0] - c[..., 1] > 14); s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), .5); return mix(c, c * np.array([1.01, .975, 1.03]), s)


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c); al = np.where(Y > 640, 1, al)
    for q in CHIMNEY: al = al * (1 - poly(q, .3))
    rear = (((X > 476) & (X < 549) & (Y < np.interp(X, [476, 486, 546, 549], [510, 506, 452, 449]))) | ((X > 1122) & (X < 1200) & (Y < np.interp(X, [1122, 1128, 1200], [430, 438, 494])))) & (Y > 300) & (al > 0)
    f, al = lanterns(f, al); f, al = facade(f, al); f, al = friezes(f, al); f, al = loggia(f, al); f, al = screen(f, al)
    foot = np.interp(X, *FOOT); own = np.where(Y >= foot, 3, 2); own = np.where(rear, 1, own); al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); f = tone(f, al, own)
    own = np.where(al > 0, own, 0); m = np.dstack([f, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    up = lambda v: np.concatenate([np.zeros_like(v[:DY]), v[:-DY]]); return up(m), up(own.astype(np.uint8)), {}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

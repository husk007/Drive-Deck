#!/usr/bin/env python3
"""Mazowsze, pollard willows by a field track BASE V2: the project's own master of 10 December 2026 taken apart. No generation, no outside pixels.

1. Painted sky -> true alpha: soft matte of the willow crowns and of the far tree line.
2. Six willows are lifted off: boles with their heads, withies, and leaves, each with its own alpha. Withies cut by leaves are closed along their own direction.
3. Under the willows run the far tree line, the field and the verge; two field willows by the track leave the horizon and get layers of their own.
4. White flowers of the verge leave BASE; they belong to spring and summer.
Planes: back = tree line and far fields, main = field, verge and track, front = nearest strip. Main fades in over back, so distant fog has no edge.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_mazury_base_v2 import H, L, REPO, W, X, Y, g, line, noise, over, ss

SRC = REPO / 'assets/wallpapers/candidates/region-mazowsze-local-intake-9286a93561a1cccf/master.png'; HOR = 621.; x_ = X[0]
BOLES = [  # nearest first
    [(185, 350), (170, 362), (165, 378), (169, 392), (181, 405), (180, 417), (189, 440), (194, 462), (195, 478), (187, 500), (185, 520), (179, 540), (177, 560), (181, 578), (183, 600), (179, 620), (175, 645), (169, 665), (162, 690), (154, 712), (144, 730), (134, 747), (140, 765), (170, 790), (200, 800), (260, 806), (310, 816), (330, 826), (370, 833), (390, 823), (425, 814), (430, 800), (446, 801), (480, 814), (503, 823), (515, 808), (521, 790), (505, 780), (480, 775), (462, 765), (450, 745), (440, 722), (430, 700), (423, 675), (413, 655), (403, 630), (402, 600), (405, 570), (414, 550), (432, 537), (440, 520), (463, 505), (467, 480), (479, 455), (492, 440), (511, 437), (521, 420), (512, 403), (500, 385), (478, 372), (470, 350), (455, 325), (440, 310), (415, 300), (395, 285), (370, 272), (350, 272), (340, 285), (315, 300), (300, 310), (270, 310), (240, 315), (215, 335)],
    [(667, 520), (680, 508), (700, 498), (740, 485), (760, 478), (800, 485), (830, 500), (845, 515), (853, 535), (853, 548), (843, 565), (839, 580), (826, 590), (818, 605), (818, 620), (823, 645), (824, 660), (818, 675), (822, 690), (831, 706), (815, 709), (805, 713), (780, 713), (755, 707), (740, 713), (720, 715), (704, 703), (712, 690), (718, 665), (714, 640), (711, 610), (700, 590), (690, 570), (683, 560), (679, 540)],
    [(897, 592), (905, 580), (920, 572), (938, 572), (948, 580), (958, 566), (945, 550), (950, 540), (975, 535), (1000, 538), (1030, 545), (1036, 560), (1031, 575), (1015, 580), (1010, 598), (1003, 610), (1000, 630), (1005, 650), (1012, 665), (1010, 683), (995, 681), (975, 676), (955, 661), (940, 656), (930, 640), (925, 625), (925, 610), (915, 606), (900, 601)],
    [(1040, 590), (1050, 580), (1095, 580), (1097, 595), (1085, 608), (1081, 625), (1085, 660), (1055, 657), (1050, 630), (1045, 615), (1038, 605)],
    [(1113, 600), (1125, 592), (1150, 600), (1150, 612), (1138, 625), (1133, 640), (1137, 654), (1120, 652), (1111, 648), (1118, 630), (1120, 615)],
    [(1162, 615), (1170, 605), (1185, 605), (1188, 615), (1178, 628), (1178, 645), (1183, 647), (1163, 646), (1163, 630)]]
HEADS = [(345, 330), (762, 520), (990, 562), (1068, 596), (1132, 606), (1176, 612)]
LINE = [(0, 573), (22, 573), (36, 578), (44, 592), (56, 592), (62, 582), (82, 582), (100, 592), (112, 584), (128, 582), (142, 588), (168, 584), (182, 584), (400, 584), (410, 570), (430, 568), (446, 573), (452, 578), (462, 570), (482, 568), (500, 570), (507, 588), (514, 599), (521, 598), (528, 583), (540, 573), (556, 573), (566, 588), (575, 596), (580, 583), (592, 578), (606, 578), (614, 593), (640, 600), (668, 606), (1225, 608)]      # tops of the left tree line
FAR = [(1286, 24, 588, 634), (1307, 17, 602, 633)]      # field willows by the track: x, half width, rows
HANG = [(500, 402), (560, 430), (640, 500), (690, 545), (690, 620), (400, 620), (400, 470)]      # below the head of the first willow only hanging shoots
LEAFY = [(214, -5), (262, -5), (262, 60), (252, 100), (264, 130), (262, 192), (232, 200), (218, 140), (222, 90), (232, 60)]      # wood of the master too much covered by leaves
TRACK = [(1200, 660), (1262, 640), (1300, 640), (1290, 655), (1330, 730), (1420, 800), (1570, 950), (740, 950), (940, 850), (1120, 740), (1150, 690)]
FRONT = [(0, 866), (120, 862), (260, 858), (420, 852), (560, 850), (700, 856), (850, 868), (1000, 872), (1200, 868), (1400, 862), (1560, 846), (1672, 826)]


def curve(p, s=0): v = np.interp(x_, *zip(*p)); return (ndi.gaussian_filter1d(v, s, mode='nearest') if s else v).astype(np.float32)


def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255


def big(m, n): lab, _ = ndi.label(m, np.ones((3, 3))); k = np.bincount(lab.ravel()); k[0] = 0; return k[lab] > n


def fill(c, ok): j = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); return c[j[0], j[1]]


def soft(c, ok, s): k = g(ok * 1., s); return g(c * ok[..., None], (s, s, 0)) / np.maximum(k, 1e-4)[..., None], k


def mixin(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]


def sky_of(c):
    ok = (c[..., 2] - c[..., 0] > 38) & (c @ L > 185) & (Y < 600); ok = ndi.binary_erosion(ok, iterations=2); x, y = X / W, Y / H; q = np.stack([np.ones_like(X), x, y, x * x, x * y, y * y], -1); r = q[ok][::29]
    return np.stack([q @ np.linalg.lstsq(r, c[..., i][ok][::29], rcond=None)[0] for i in range(3)], -1).astype(np.float32)


def matte(c, sky):
    """Leaves differ from the sky in blueness, wood in brightness; pale fringes between twigs count as sky."""
    bl = lambda v: v[..., 2] - (v[..., 0] + v[..., 1]) / 2; k = (bl(sky) - bl(c) - 9) / 58; l = (sky @ L - c @ L - 14) / 74; a = np.clip(np.maximum(k * ss(238, 205, c @ L), l), 0, 1); s = np.where(a > .985, 1, a); return np.where(s < .05, 0, s)


def rowfill(c, ok):
    """Hidden pixels from the same row, mirrored about the nearest open pixel."""
    out = c.copy(); x = np.arange(W)
    for y in range(H):
        o = ok[y]
        if o.all() or o.sum() < 9: continue
        i = np.nonzero(o)[0]; k = np.searchsorted(i, x); lo, hi = i[np.clip(k - 1, 0, len(i) - 1)], i[np.clip(k, 0, len(i) - 1)]; e = np.where(np.abs(x - lo) <= np.abs(hi - x), lo, hi); m = np.clip(2 * e - x, 0, W - 1); m = np.where(o[m], m, e); out[y] = np.where(o[:, None], c[y], c[y, m])
    return out


def close_along(w, c, n=13):
    """Closes gaps in thin wood along the local direction of the withies: orientation from the wood itself, steered to the head of the tree where it is unclear."""
    v = g(w, .8); gy, gx = np.gradient(v); s = 5.; xx, yy, xy = g(gx * gx, s), g(gy * gy, s), g(gx * gy, s); hx, hy = 0, 0; tot = 0
    for (a, b), r in zip(HEADS, (330, 260, 200, 110, 70, 60)): d = np.exp(-(np.hypot(X - a, Y - b) / r) ** 2) + 1e-6; q = np.hypot(X - a, Y - b) + 1; ux, uy = (X - a) / q, (Y - b) / q; hx, hy, tot = hx + d * (ux * ux - uy * uy), hy + d * 2 * ux * uy, tot + d
    e = np.median(xx + yy) * .35; th = .5 * np.arctan2(-2 * xy + e * hy / tot, -(xx - yy) + e * hx / tot); dx, dy = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)
    at = lambda m, t: cv2.remap(m.astype(np.float32), X + t * dx, Y + t * dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ln = np.stack([at(w, t) for t in range(-7, 8)]); er = np.sort(ln, 0)[4]; op = np.max(np.stack([at(er, t) for t in range(-5, 6)]), 0); w = np.minimum(w, op * 1.15) * ss(.25, .6, op)      # leaves are short, withies run on
    pw = w[..., None] * c; f = w.copy(); b = w.copy(); cs = pw.copy(); ws = w.copy()
    for t in range(1, n + 1):
        p, q = at(w, t), at(w, -t); fade = 1 - .35 * (t / n) ** 2; f, b = np.maximum(f, p * fade), np.maximum(b, q * fade); k = 1. / t; cs += k * (at(pw, t) + at(pw, -t)); ws += k * (p + q)
    w1 = ss(.28, .80, np.minimum(f, b)); return np.maximum(w1, w), cs / np.maximum(ws, 1e-3)[..., None], (dx, dy)


ROWS = [  # farthest first: outline of the head from which withies start, their number, width at the foot, centre of the head
    ([(1162, 606), (1172, 602), (1186, 603)], 26, 1.7, HEADS[5], 60), ([(1112, 596), (1130, 590), (1151, 598)], 34, 2.0, HEADS[4], 75), ([(1038, 588), (1052, 579), (1080, 577), (1097, 584)], 40, 2.5, HEADS[3], 110),
    ([(898, 588), (908, 577), (930, 570), (944, 574)], 26, 2.6, (922, 590), 70), ([(944, 556), (956, 541), (985, 535), (1012, 540), (1036, 556)], 66, 3.6, HEADS[2], 190), ([(668, 522), (690, 500), (735, 482), (775, 478), (815, 490), (852, 526)], 92, 4.7, HEADS[1], 270),
    ([(170, 372), (184, 350), (225, 330), (290, 306), (345, 282), (405, 294), (450, 318), (478, 356), (512, 400)], 84, 8.4, HEADS[0], 420)]


FIELD = [([(1277, 613), (1286, 608), (1296, 613)], 38, .9, (1286, 617), 17), ([(1302, 618), (1307, 614), (1313, 618)], 26, .8, (1307, 621), 11)]
FIELD_BOLES = [[(1278, 611), (1295, 611), (1291, 619), (1291, 634), (1281, 634), (1282, 619)], [(1303, 616), (1312, 616), (1310, 622), (1310, 633), (1304, 633), (1304, 622)]]


def strands(w, col, dxy, hull, rows=ROWS, seed=7):
    """Every withy drawn once along its true course: a line follows the direction of the wood in the master from the head to the outline of the crown, tapers, and takes its tone from the wood it passes."""
    Q, CW = 4, 1340; can = np.zeros((H * Q, CW * Q, 3), np.uint8); mk = np.zeros((H * Q, CW * Q), np.uint8); rng = np.random.default_rng(seed); dx, dy = dxy; lum = g(col @ L, 1.5)

    def draw(P, wd, tone):
        n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); N *= np.where(N[:, :1] > 0, 1, -1); iy, ix = P[:, 1].clip(0, H - 1).astype(int), P[:, 0].clip(0, W - 1).astype(int); lm = ndi.gaussian_filter1d(lum[iy, ix], 6, mode='nearest').clip(66, 128); grain = 1 + .11 * ndi.gaussian_filter1d(rng.normal(size=n), 1.2)
        for off, sh, f in ((0, .74, 1.), (-.14, 1.0, .74), (-.24, 1.16, .34)):
            for k in range(n - 1):
                c = np.array([1.10, 1.0, .70]) * (lm[k] * tone * sh * grain[k]); q = max(int(round(wd[k] * f * Q)), 1); a, b = (P[k] + N[k] * off * wd[k]) * Q, (P[k + 1] + N[k + 1] * off * wd[k + 1]) * Q; A, B = tuple(np.round(a * 16).astype(int).tolist()), tuple(np.round(b * 16).astype(int).tolist()); cv2.line(can, A, B, tuple(c.clip(0, 255).tolist()), q, cv2.LINE_8, 4); cv2.line(mk, A, B, 255, q, cv2.LINE_8, 4)

    def march(x, y, a, steer, lim, st=3.):
        P = [(x, y)]
        for _ in range(lim):
            xi, yi = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1)); u = np.array([dx[yi, xi], dy[yi, xi]]); v = np.array([np.cos(a), np.sin(a)]); u = u if u @ v > 0 else -u; k = .10 * steer * max(u @ v, 0) ** 8 * float(ss(rad * 1.15, rad * .7, np.hypot(x - hd[0], y - hd[1]))); v = v * (1 - k) + u * k; a = np.arctan2(v[1], v[0]) + rng.normal() * .008; x, y = x + st * np.cos(a), y + st * np.sin(a); P.append((x, y))
            if y < -14 or x < -14 or hull[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))] < .35: break
        return np.array(P)
    for ol, n, wide, hd, rad in rows:
        ol = np.array(ol, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(ol, axis=0).T))]; nb = int(n * .55)
        for k in range(n):
            back = k < nb; t = (k + rng.uniform(.1, .9)) / nb if back else (k - nb + rng.uniform(.1, .9)) / (n - nb); x, y = np.interp(t * d[-1], d, ol[:, 0]), np.interp(t * d[-1], d, ol[:, 1]) + (2 if back else rng.uniform(2, 12) * wide / 9) + (6 if wide < 3 and rad > 20 else 1); a = np.arctan2(y - (hd[1] + np.ptp(ol[:, 1]) * .55), x - hd[0]); a = a * .84 - .08 * np.pi if a < 0 else (-.25 if x > hd[0] else -2.9); P = march(x, y, a + rng.normal() * .05, 1, int(rad * 1.35 / (3. if wide > 3 else 1.6)), 3. if wide > 3 else 1.6)
            if len(P) < 7: continue
            out = P[-1][1] < -10; m = len(P) if out else max(int(len(P) * rng.uniform(.74, 1.)), 6); P = P[:m]; s = np.arange(m) / (m * 1.6 if out else m - 1); wd = wide * rng.uniform(.55, 1.) * (.72 if back else 1) * (1 - s) ** 1.05 + (.55 if wide > 3 else .42); tone = rng.uniform(.62, .84) if back else rng.uniform(.88, 1.06)
            if wide > 3:      # side shoots
                for _ in range(rng.integers(2, 6 if wide > 8 else 4)):
                    j = int(m * rng.uniform(.28, .9))
                    if j >= m - 2: continue
                    e = P[j + 1] - P[j]; r = march(*P[j], np.arctan2(e[1], e[0]) + rng.choice([-1, 1]) * rng.uniform(.16, .5), .5, int(rng.uniform(8, 34) * (wide / 9) ** .5)); q = np.arange(len(r)) / len(r); draw(r, np.minimum(wd[j] * .55, 2.4) * (1 - q) + .5, tone * .95)
            draw(P, wd, tone)
    al = cv2.resize(mk, (CW, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.; c = cv2.resize(can.astype(np.float32), (CW, H), interpolation=cv2.INTER_AREA) / np.maximum(al, .01)[..., None]; o = np.zeros((H, W, 4), np.float32); o[:, :CW, :3] = c; o[:, :CW, 3] = al; return o


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); lu = c @ L; sky = sky_of(c); a = matte(c, sky); gr, gb = c[..., 1] - c[..., 0], c[..., 1] - c[..., 2]; top = curve(LINE)[None]; left = np.where(Y < 597, X < 1240, X < 1226)
    rag = g(noise((1.4, 1.4), 5), .5)
    # boles: against the sky the matte draws the edge, below it the outline; herbs before the foot stay with the ground
    herb = np.clip((gr - 5 - 9 * ss(95, 60, lu)) / 9, 0, 1) * np.clip((gb - 22) / 14, 0, 1); herb = np.clip(g(herb, .6) * 1.5 - .2, 0, 1); bole = np.zeros((H, W), np.float32); own = np.zeros((H, W), int)
    for i, p in enumerate(BOLES):
        m = poly(p); wide = np.clip(g(ndi.grey_dilation(m, (5, 5)), 1.) * 1.3, 0, 1) * a * ss(5, -6, gr); yb = max(q[1] for q in p); up = ss(592, 572, Y) if i < 2 else ss(586, 572, Y) if i == 2 else ss(606, 600, Y); e = np.clip((g(m, 1.0) - .5) * 2.6 + .5 + .20 * rag * (m < .999), 0, 1); m2 = e * (1 - up) + np.maximum(wide, ndi.grey_erosion(m, (7, 7)) * ndi.grey_closing(a, (5, 5))) * up
        z = ss(650, 668, Y) * np.maximum(ss(276, 258, X) , ss(748, 762, Y)) * (1 - poly([(262, 672), (290, 672), (292, 724), (262, 724)])) if i == 0 else ss(yb - 26, yb - 14, Y); m2 = m2 * (1 - herb * z); keep = big(m2 > .4, 60); m2 = np.where(ndi.binary_dilation(keep, iterations=2), m2, 0); own = np.where((m2 > bole) & (own == 0), i + 1, own); bole = np.maximum(bole, m2)
    # crowns above the tree line, and what hangs or stands before it
    leafy = np.clip((gb - 46) / 22, 0, 1) * np.clip((lu - 84) / 16, 0, 1) * np.clip((gr + 3) / 7, 0, 1); low = left & (Y >= top) & (Y < 634); lk = leafy * low * ss(395, 410, X) * np.where(X < 700, ss(620, 606, Y + 3 * rag), 1); lk = np.where(big(lk > .4, 5) | ndi.binary_dilation(big(lk > .4, 5)), lk, 0); above = np.clip(top - Y + .5, 0, 1) * left; tf = ss(586, 594, Y) * ss(640, 690, X); cr = np.maximum(a * above * (1 - tf), np.maximum(lk, tf * above * np.maximum(leafy, np.clip((96 - lu) / 20, 0, 1) * (gr < 2)))) * (1 - bole)
    s = (gr + .12 * (lu - 115)); s = .6 * s + .4 * g(s, .7); wood = ss(5.5, .5, s) * ss(172, 150, lu); inside = np.zeros((H, W), np.float32)
    for p in BOLES[3:]: inside = np.maximum(inside, poly(p))
    face = np.clip((gb - 50) / 16, 0, 1) * np.clip((lu - 92) / 16, 0, 1) * inside      # leaves hanging before the farther heads
    F = np.clip((c - (1 - a[..., None]) * sky) / np.maximum(a, .3)[..., None], 0, 235); F[..., 2] = np.minimum(F[..., 2], np.minimum(F[..., 0], F[..., 1]) * .86); solid = a > .9
    w0 = cr * wood * (Y < top); w0 = np.where(big(w0 > .35, 14) | ndi.binary_dilation(big(w0 > .35, 14)), w0, 0); wc = F.copy(); wc = np.where((solid & (wood > .7) & (w0 > .6))[..., None], F, fill(F, solid & (wood > .7) & (w0 > .6))); seed = np.maximum(w0, bole * (Y < 600)); w1, wcol, dxy = close_along(seed, np.where((bole > .5)[..., None], c, wc)); hull = np.clip(g(ndi.binary_closing(np.pad(a * above > .3, 20, mode='edge'), iterations=8)[20:-20, 20:-20] * 1., 2) * 1.6 - .3, 0, 1); w1 = np.clip(w1 * hull * above, 0, 1); w1 = np.where(big(w1 > .3, 40) | ndi.binary_dilation(big(w1 > .3, 40)), w1, 0); wcol = mixin(wcol, wc, np.clip(w0 * 1.2, 0, 1))
    good = (w1 > .55) & (gr < 1) & (lu < 150) & (gb < 62); av, k = soft(wcol, good, 3.5); av = np.where((k > .03)[..., None], av, fill(np.where(good[..., None], wcol, 0), good)); bad = np.clip(np.maximum((gr - 0) / 5, np.maximum((wcol @ L - 142) / 18, (wcol[..., 1] - wcol[..., 2] - 58) / 14)), 0, 1) * (w1 < 2); av = av * np.clip((wcol @ L) / np.maximum(av @ L, 1), .75, 1.2)[..., None]; wcol = mixin(wcol, av, bad); wcol[..., 1] = np.minimum(wcol[..., 1], wcol[..., 0] * .965)
    wide = np.pad(a * above > .3, 60, mode='edge'); wide = ndi.binary_closing(wide[::3, ::3], iterations=11); wide = cv2.resize(wide.astype(np.float32), (W + 120, H + 120), interpolation=cv2.INTER_LINEAR)[60:-60, 60:-60]; wide = np.where(poly(HANG) > .5, 0, g(wide, 4)); ex = strands(w1, wcol, dxy, wide)
    keep = ndi.binary_opening(w1 > .6, ndi.iterate_structure(ndi.generate_binary_structure(2, 1), 2)) & (X < 640) & (Y < 420) & (poly(LEAFY) < .5); keep = np.clip(g(ndi.binary_dilation(big(keep, 150), iterations=2) * 1., .7) * 1.4, 0, 1); wcol[..., 1] = np.minimum(wcol[..., 1], wcol[..., 0] * .95); wcol[..., 2] = np.maximum(wcol[..., 2], wcol[..., 0] * .60); wood_ = over(ex, np.dstack([wcol, ss(.35, .75, w1) * keep]).astype(np.float32)); wcol, wfull = wood_[..., :3], wood_[..., 3]
    thick = ndi.binary_dilation(ndi.binary_opening(w1 > .5, np.ones((3, 3))), iterations=2); leaf = np.maximum(cr * np.clip(1 - w1 * (wood > .5), 0, 1), face * bole); lf = F[..., 1] - F[..., 2]; green = np.clip((lf - 34) / 12, 0, 1) * np.clip((F[..., 1] - F[..., 0] + 2) / 3, 0, 1); leaf = np.where(thick & (Y < top), leaf * green, leaf); leaf = np.where(leaf < .06, 0, leaf); gl = (leaf > .6) & solid & (gr > 1); lcol = np.where(gl[..., None], F, fill(F, gl)); lcol = np.where((leaf > .3)[..., None] & (gr > -2)[..., None], F * .7 + lcol * .3, lcol)
    bark = np.where((X > 1030) & (Y < 625), np.maximum(bole, ndi.grey_closing(bole, (5, 5))), bole); nb0 = ndi.binary_erosion((bole > .95) & (face < .05) & (lu < 150) & (c[..., 2] < c[..., 0])); bc = np.where(((face > .15) | (inside > .5) & (lu > 165))[..., None], fill(c, nb0), c); nb = (bole > .97) & (face < .05) & ((inside < .5) | (lu < 150) & (c[..., 2] < c[..., 0] + 2)); bc = np.where(((bark > 0) & ~nb)[..., None], fill(bc, ndi.binary_erosion(nb)), bc)
    # land: tree line and ground without the willows
    al = np.where(left, np.clip(np.maximum(a, ss(604, 612, Y)) * np.clip(Y - top + .5, 0, 1), 0, 1), np.where(Y > 612, 1, a * (Y > 586))); shape = np.maximum.reduce([poly(p) for p in BOLES]) > .02; hid = ndi.binary_dilation(shape | (bole > .02), iterations=3); seen = shape & (bole < .02) & (Y > 640); q = np.dstack([c, al * 255]); lk2 = ndi.binary_dilation(lk > .1, iterations=1) & (Y > top); d, k = soft(c, ~lk2 & ~hid & (al > .9), 2.6); hp = c - g(c, (2.2, 2.2, 0)); q[..., :3] = np.where((lk2 & (k > .03))[..., None], d + .5 * hp.mean(-1, keepdims=True), q[..., :3])
    
    t = np.clip((1226 - X) / 260, 0, 1); n = 336; dx = 1334 + np.abs((1226 - X + 40) % (2 * n - 2) - (n - 1)); don = cv2.remap(q, dx.astype(np.float32), (Y - 6 * t).astype(np.float32), cv2.INTER_LINEAR); k = ss(630, 668, X) * ss(1226, 1212, X) * ss(630, 624, Y); q = q * (1 - k[..., None]) + don * k[..., None]; hid = hid & ~((k > .98) & (Y < 625))      # tree line behind the row: the same far wood as on the right
    B = rowfill(q, ~hid); u = lambda a0, a1: cv2.remap(q, (a0 + np.abs(X % (2 * (a1 - a0)) - (a1 - a0))).astype(np.float32), Y, cv2.INTER_LINEAR)
    B1 = u(2, 126) * (1 - ss(270, 330, X))[..., None] + u(534, 684) * ss(270, 330, X)[..., None]; B2 = u(838, 890); far_, k = soft(q, ~hid & (Y > 626), 7); B = np.where(((X < 531) & hid)[..., None], B1, np.where(((X > 678) & (X < 1016) & (Y > 616))[..., None], B2, np.where((X > 1030)[..., None], far_ * .8 + B * .2, B)))
    bl = np.clip(g(hid * 1., 1.2) * 1.5, 0, 1); bl = np.where(hid, 1, bl); bl = np.where(seen, 0, bl); bl = np.where(seen | (hid & ndi.binary_dilation(seen, iterations=2)), np.minimum(bl, 1), bl)[..., None]; B = q * (1 - bl) + B * bl; al = B[..., 3] / 255.; al = np.where(Y > 616, 1, al); B = B[..., :3]
    # field willows by the track
    fa = np.zeros((H, W), np.float32); fcol = c; low_ = c.copy(); don = np.roll(c, -112, 1); da = np.roll(a, -112, 1); m = np.zeros((H, W), np.float32)
    for x, w, y0, y1 in FAR:
        e = np.clip((1.06 - np.hypot((X - x) / w, (Y - (y0 + y1) / 2 + 2) / ((y1 - y0) / 2 + 2))) * 9, 0, 1); dk = np.where(Y < 606, a, np.clip((142 - lu) / 26, 0, 1) if False else np.clip((np.where(Y > 620, 150, 128) - lu + 14 * (gb > 26)) / 24, 0, 1)); fa = np.maximum(fa, e * dk); m = np.maximum(m, np.clip((1.22 - np.hypot((X - x) / w, (Y - (y0 + y1) / 2) / ((y1 - y0) / 2 + 3))) * 8, 0, 1))
    fa = np.clip(g(fa, .5) * 1.25 - .1, 0, 1); B = mixin(B, don, m); al = al * (1 - m) + np.where(Y > 612, 1, da) * m
    fw = strands(w1, np.full_like(c, 96), dxy, m, FIELD, 9); fb = np.maximum(poly(FIELD_BOLES[0]), poly(FIELD_BOLES[1])); fb = np.clip(g(fb, .6) * 1.2, 0, 1); fbc = ((52 + 9 * noise((1.6, .7), 12)) * (1.18 - .5 * np.clip(np.where(X < 1299, (X - 1281) / 10, (X - 1304) / 6), 0, 1)))[..., None] * np.array([1.12, 1.0, .82]); fw = over(fw, np.dstack([fbc, fb]).astype(np.float32)); fw[..., :3] = fw[..., :3] * .84 + np.array([139, 143, 146]) * .16
    # colour of the sky out of the soft edge
    sol = ndi.binary_erosion(al > .97) & (Y > top) if False else (al > .97); B = np.where((al < .97)[..., None], fill(B, sol), B)
    # flowers
    sat = c.max(2) - c.min(2); trk = g(poly(TRACK), 2); fl = np.clip((lu - g(lu, 6) - 12) / 16, 0, 1) * np.clip((74 - sat) / 22, 0, 1) * (Y > 642) * ss(.45, .2, trk) * (X > 1240); fl = np.where(ndi.binary_dilation(fl > .35), fl, 0); d, _ = soft(B, fl < .1, 2.2); B = mixin(B, d, np.clip(ndi.grey_dilation(fl, (3, 3)) * 1.2, 0, 1))
    mk = ss(628, 652, Y + 1.5 * rag * 0); fr = np.clip(Y - (curve(FRONT, 14) + 2.4 * line(5, 21) + 1.2 * line(1.6, 22))[None] + .5, 0, 1); v = np.clip(B, 4, 246)
    rgba = lambda q: (lambda z: np.where(z[..., 3:] == 0, 0, z))(np.dstack([v, np.clip(q, 0, 1) * 255]).round().clip(0, 255).astype(np.uint8)); FA, N, A = rgba(al * (Y < 656)), rgba(mk), rgba(fr); im = Image.fromarray(FA); im.alpha_composite(Image.fromarray(N)); M = np.array(im); M[M[..., 3] == 0] = 0
    return dict(base=M, far=FA, near=N, occ=dict(back=FA[..., 3] / 255., main=N[..., 3] / 255., front=fr), bole=bark, bole_c=bc, own=own, wood=wfull, wood_c=wcol, wood0=w0, leaf=leaf, leaf_c=lcol, far_w=fw, far_t=fa, far_c=c, flower=fl, raw=c, sky=sky, a=a, d=Y - curve(FRONT, 14)[None], track=trk)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'bole_px': int((r['bole'] > .5).sum()), 'wood_px': int((r['wood'] > .5).sum()), 'leaf_px': int((r['leaf'] > .5).sum())}))

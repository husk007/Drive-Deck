#!/usr/bin/env python3
"""Koszalin Cathedral BASE V2: local repair of our own master (magenta original of 2026-12-07). No generation, no photo pixels.

After small previews of openly licensed photos on Wikimedia Commons (Category:Exterior of the Koszalin Cathedral, looked at only):
1. South side: a row of four chapels with steep transverse roofs and brick gables with pale lancet niches instead of low lean-to roofs.
2. Monument: bare head with a skullcap instead of a mitre, small crucifix staff instead of a large plain cross, bronze plaque on the pedestal.
3. Tower pressed 9% lower so that the cross clears the upper edge, second clock on the south face, vents in the copper roof, calmer brick.
4. Bare trees and shrubs taken out of BASE (trees come back in TRUNKS and seasons); spruces and clipped hedges stay, houses and paving behind the old trunks rebuilt from the same picture.
5. True alpha, spill removed, three park lanterns.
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
SRC = REPO / 'assets/wallpapers/candidates/koszalin-katedra-local-intake-b9d10df6e38614b7/master.png'
VX, VY, VL = 1904., 733., -1270.                                              # vanishing points of the south wall and of the east side, horizon
take = lambda c, sx, sy: cv2.remap(c.astype(np.float32), np.float32(sx * np.ones((H, W))), np.float32(sy * np.ones((H, W))), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
rect = lambda x0, y0, x1, y1, f=.6: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f)
tri = lambda x, a, n: a + n - np.abs((x - a) % (2 * n) - n)

NAVE = [(183, 941), (183, 700), (186, 700), (186, 573), (206, 552), (206, 415), (230, 396), (240, 366), (232, 354), (437, 141.5), (729, 253), (740, 236), (739, 206), (741, 188), (752, 188), (755, 206), (757, 236), (768, 256), (1113, 391.5), (1146, 409), (1168, 416), (1187, 424), (1200, 442), (1222, 471), (1247, 502), (1281, 541), (1300, 541), (1300, 941)]
FIG = [(1057.5, 436), (1062, 434), (1066, 433), (1070, 440), (1070, 456), (1074, 468), (1080, 477), (1091, 479), (1097, 474), (1095, 461), (1097, 450), (1107, 446), (1117, 450), (1119, 462), (1117, 474), (1124, 482), (1134, 486), (1146, 497), (1152, 515), (1151, 560), (1152, 590), (1148, 622), (1152, 637), (1152, 652), (1069, 652), (1069, 640), (1079, 634), (1080, 614), (1074, 585), (1069, 565), (1068, 545), (1069, 520), (1066, 497), (1061, 478), (1061, 460), (1057, 446)]
PEDESTAL = [(1069, 640), (1152, 640), (1152, 652), (1163, 656), (1163, 780), (1176, 789), (1176, 813), (1130, 815), (1048, 812), (1048, 789), (1059, 780), (1059, 658), (1069, 652)]
STEPS = [(1048, 806), (1176, 806), (1318, 814), (1318, 826), (1343, 827), (1343, 842), (1370, 844), (1370, 858), (1168, 886), (709, 858), (709, 843), (738, 842), (738, 829), (767, 828), (767, 814), (890, 806)]
CHAPEL = [(688, 634), (733, 568), (760, 566), (772, 541), (838, 530), (842, 497), (847, 530), (946, 634), (936, 642), (936, 800), (690, 800)]
SLOT = [(0, 0), (1, 0), (1, 1), (0, 1)]
LAMPS = [(512, 846, 218), (1214, 801, 134), (1637, 806, 146)]                  # foot x, foot y, height


def wall(x): return VY - (VY - 650) * (VX - x) / 959                           # eaves of the chapels
def along(s): return VX - 1 / (1 / 959 + s * 1.352e-4)                         # chapel number -> x


def warp(c, src, dst):
    k = 3; M = np.diag([k, k, 1.]) @ cv2.getPerspectiveTransform(np.float32(src), np.float32(dst)); return cv2.resize(cv2.warpPerspective(c.astype(np.float32), M, (W * k, H * k), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (W, H), interpolation=cv2.INTER_AREA)


def tower(f, al):
    """Upper part of the tower pressed downwards, cross at y = 50; second clock on the south face."""
    k = (541 - 7) / (541 - 50.); sy = np.where(Y < 541, (Y + .5 - 541) * k + 541 - .5, Y); pre = np.dstack([f * al[..., None], al]); q = take(pre, X, sy); a = q[..., 3].clip(0, 1); c = q[..., :3] / np.maximum(a, 1e-3)[..., None]
    a = a * (X > 1085) * np.where(Y > 330, X < 1411, 1); a = np.where((X > 1095) & (X < 1420) & (Y > 300) & (X > 1112), a, np.where(Y > 300, 0, a))
    dk, gd = (26, 30, 32), (196, 164, 92); cx, cy, rx, ry = 1357., 311., 8.6, 14.; d = [('e', (cx - rx - 1.6, cy - ry - 1.8, cx + rx + 1.6, cy + ry + 1.8), (92, 62, 48)), ('e', (cx - rx, cy - ry, cx + rx, cy + ry), dk)]
    for i in range(12): t = i * np.pi / 6; d.append(('e', (cx + np.sin(t) * rx * .78 - .6, cy - np.cos(t) * ry * .80 - .9, cx + np.sin(t) * rx * .78 + .6, cy - np.cos(t) * ry * .80 + .9), gd))
    d += [('p', [(cx - .5, cy), (cx + .5, cy), (cx + .4, cy - 9), (cx - .4, cy - 9)], gd), ('p', [(cx, cy - .8), (cx, cy + .8), (cx - 4.6, cy - 3.2), (cx - 4.6, cy - 4.4)], gd)]
    c = mix(c, np.median(c[300:330, 1340:1348].reshape(-1, 3), 0) * (1 + .10 * noise(.8, 901))[..., None], rect(1348.5, 292, 1366.5, 333, .8)); return sticker(c, a, 1344, 290, 1370, 332, d, seed=31)


def branches(c):
    """Wall of the tower behind the bare tree: pale niches continued from their clean upper part, brick below them from the aisle, slit window kept."""
    v = take(c, X, tri(Y, 560, 27)); n = noise(3, 902)[..., None]; k = .74; t = take(c, tri(X / k, 790, 34), tri(Y / k, 640, 100)); a, b = (np.median(c[y0:y1, x0:x1].reshape(-1, 3), 0) for x0, x1, y0, y1 in ((1325, 1400, 505, 535), (790, 824, 640, 740))); t = t * (a / b) * (1 + .03 * n)
    t = take(c, 787 + np.mod(X / k * 1.0 + 7 * np.floor(Y / 23), 38), tri(Y / k, 640, 100)); b = np.median(c[640:740, 790:824].reshape(-1, 3), 0); a = np.median(c[690:760, 1376:1402].reshape(-1, 3), 0); t = t * (a / b) * (1 + .03 * n); g = lum(c)[..., 0]; bh = cv2.morphologyEx(g.clip(0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32); bh = ndi.gaussian_filter(bh, (2.2, .9))
    side = np.clip(np.minimum(X - 1320, 1408 - X) / 2.5, 0, 1); o = mix(c, v, side * np.clip((Y - 588) / 4, 0, 1) * np.clip((632.5 - Y) / 1.2, 0, 1)); tw = np.maximum(ss(11, 17, bh), np.maximum(poly([(1343, 660), (1364, 660), (1363, 765), (1346, 765)], 1.2), poly([(1318, 668), (1346, 696), (1346, 716), (1318, 694)], 1.2))); tw = np.maximum(tw, .55 * (X > 1322)); o = mix(o, t, side * tw * np.clip((Y - 632) / 1.2, 0, 1) * np.clip((763.5 - Y) / 1.5, 0, 1)); o = mix(o, a * .66, side * np.clip(1.4 - np.abs(Y - 633.4), 0, 1)); D = lambda q, d: poly([(1366 - 6.4 - d, 742 + d), (1366 - 6.4 - d, 708), (1362 - d * .6, 700 - d * .6), (1366, 695 - d), (1370 + d * .6, 700 - d * .6), (1372.4 + d, 708), (1372.4 + d, 742 + d)], .5); o = mix(o, a * .66, D(0, 1.8)); o = mix(o, np.array([52, 48, 50]) * (1 + .1 * n), D(0, 0))
    o = mix(o, take(c, X + 30, Y), side * np.clip((Y - 763) / 1.5, 0, 1) * (X < 1372)); return o


def cleared(c):
    """Copper roof continued behind the old mitre and the old cross."""
    m = np.maximum(rect(1088, 420, 1125, 480, .8), np.maximum(rect(1118, 410, 1162, 438, .8), rect(1130, 434, 1147, 484, .8))) * (Y < 498 + .34 * (X - 1150)); return mix(c, take(c, X - 100, Y - 30), m)


def slope(t, q, n):
    """Copper sheet of one steep roof: own copper colour, thin standing seams at equal steps."""
    M = cv2.getPerspectiveTransform(np.float32(q), np.float32([(0, 0), (1, 0), (1, 1), (0, 1)])); z = M[2, 0] * (X + .5) + M[2, 1] * (Y + .5) + M[2, 2]; u, v = (M[0, 0] * (X + .5) + M[0, 1] * (Y + .5) + M[0, 2]) / z, (M[1, 0] * (X + .5) + M[1, 1] * (Y + .5) + M[1, 2]) / z; lo = cv2.GaussianBlur(t, (0, 0), 6); o = lo * .7 + t * .3; w = (q[1][0] - q[0][0]) / n; d = np.abs((u * n) % 1 - .5) * w; e = ((u * n) % 1 - .5) * w; sheet = np.sin(np.floor(u * n - .5) * 7.3) * .035
    o = o * (1 + sheet + .035 * noise(1.1, 931) + .03 * noise(5, 932))[..., None]; o = mix(o, o * np.array([.52, .50, .50]), np.clip(1.15 - d, 0, 1) * .85); o = o * (1 + .12 * np.clip(1.2 - np.abs(e + 1.6), 0, 1))[..., None]; r = np.abs(((v * 3.2 + .37 * np.floor(u * n - .5)) % 1) - .5) * 50; return o * (1 - .14 * np.clip(1.2 - r, 0, 1))[..., None]


def gables(c, chapel, fig):
    """Four chapels along the south wall: steep copper roofs across the aisle, brick gables with pale lancets. Drawn on the measured vanishing points."""
    raw = c; c = vents(c); src = c.copy(); br = lambda x0, y0, w, h, x, y: take(src, tri(x, x0, w), tri(y, y0, h)); low = np.zeros((H, W), np.float32); D = VX - X; s = (1 / np.maximum(D, 60) - 1 / 959) / 1.352e-4; k = D / 959; v = (wall(X) - Y) / np.maximum(k, .1); u = s - np.floor(s); plain = br(790, 640, 34, 100, 790 + s * 150, 740 - v * .92)
    # wall behind: old window heads, buttress caps and low roofs that would look over the new roofs
    for q in ((884, 452, 926, 500), (944, 466, 988, 500), (1008, 492, 1044, 560), (1158, 540, 1172, 566), (1200, 545, 1214, 570), (1228, 550, 1259, 600)): c = mix(c, br(931, 452, 9, 40, X, Y + (X - 931) * -.29), rect(*q, 1.2))
    old = np.maximum(poly([(985, 583), (1080, 600), (1080, 662), (985, 652)], .5), poly([(1155, 614), (1180, 620), (1267, 680), (1267, 686), (1155, 676)], .5)); c = mix(c, plain * .9, old)
    n = noise(.9, 911)[..., None]; mask = np.zeros((H, W), np.float32)
    for i in (3, 2, 1, 0):
        x0, x1, xm = along(i), along(i + 1), along(i + .5); z = (VX - xm) / 959; P = (xm, wall(xm) - 190 * z); Q = lambda p, d: (p[0] - d, p[1] + (VY - p[1]) * d / (p[0] - VL)); R, E = Q(P, 130 * z), Q((x0, wall(x0)), 137 * (VX - x0) / 959)
        t = warp(raw, [(800 + 28 * i, 284 + 8 * i), (905 + 28 * i, 317 + 8 * i), (948 + 28 * i, 428 + 8 * i), (862 + 28 * i, 403 + 8 * i)], [R, P, (x0, wall(x0)), E]); t = slope(t, [R, P, (x0, wall(x0)), E], round(11 - i)); m = poly([R, P, (x0 + 1, wall(x0) + 1), E], .35) * np.clip(wall(X) - Y + 1, 0, 1); t = t * np.array([.80, .84, .86], np.float32); ed = cv2.GaussianBlur(poly([R, P, (P[0], P[1] + 5), (R[0], R[1] + 5)], 0), (0, 0), 1.2); t = t * (1 + .14 * ed)[..., None]; t = t * (1 - .26 * np.exp(-np.clip(np.hypot((X - P[0]) * .9, 0), 0, 60) / 14) * (Y > P[1] + 8))[..., None]; c = mix(c, t, m); mask = np.maximum(mask, m)
        w = (s >= i) & (s < i + 1); hgt = 190 * (1 - np.abs(2 * u - 1)); g = poly([(x0, wall(x0) + 1), P, (x1, wall(x1) + 1)], .3); b = plain * (.96 + .03 * n) * (1 - .10 * ss(0, 1, u))[..., None]
        for uc, v0, vt in ((.22, 12, 52), (.36, 12, 108), (.5, 12, 146), (.64, 12, 108), (.78, 12, 52)):
            du = (u - uc) / .042; tip = vt - 12 * np.clip(np.abs(du), 0, 1.6) ** 1.7; inn = np.clip((1 - np.abs(du)) * 6, 0, 1) * np.clip((v - v0) / 1.5, 0, 1) * np.clip((tip - v) / 1.5, 0, 1); dv = (u - uc) / .060; tp = vt + 4 - 13 * np.clip(np.abs(dv), 0, 1.6) ** 1.7; out = np.clip((1 - np.abs(dv)) * 7, 0, 1) * np.clip((v - v0 + 3) / 1.5, 0, 1) * np.clip((tp - v) / 1.5, 0, 1) * w; b = mix(b, b * .62, out); b = mix(b, np.array([206, 188, 160]) * (1 - .30 * np.clip(-du * 2 - .7, 0, 1) - .16 * np.clip((v - vt + 26) / 26, 0, 1))[..., None] * (1 + .03 * n), inn * w)
        e = hgt - v; b = mix(b, np.array([118, 74, 58]) * (1 + .08 * n), np.clip((24 - e) / 3, 0, 1) * np.clip((e - 9) / 3, 0, 1) * .8); b = mix(b, np.array([112, 128, 120]) * (1 + .05 * n), np.clip((10 - e) / 3, 0, 1)); b = mix(b, np.array([122, 76, 58]) * (1 + .1 * n), np.clip((7 - v) / 1.5, 0, 1) * np.clip((v - 2) / 1.5, 0, 1)); c = mix(c, b, g); mask = np.maximum(mask, g); low = np.maximum(low, g)
    band = np.clip((v + 3) / 1.2, 0, 1) * np.clip((1 - v) / 1.2, 0, 1) * (X > 945) * (X < along(4)); c = mix(c, np.array([104, 62, 48]) * (1 + .09 * n), band * .8); keep = np.maximum(chapel, fig); return mix(c, src, keep), mask * (1 - keep)


def person(c):
    """Bare head with a skullcap over the face of our own figure, small bent crucifix on the staff, plaque. Returns the figure and the drawn additions."""
    al = np.ones((H, W), np.float32); dk, md, lt, hi = (44, 46, 38), (70, 72, 60), (104, 106, 90), (136, 138, 118); hx, hy = 1107.2, 460.; z, za = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    c = np.where(((c[..., 0] - c[..., 2] > 56) & (Y < 640) & (X < 1200))[..., None], lum(c) * np.array([1.02, 1.0, .84]), c); c = mix(c, np.array([84, 86, 72]) * (1 + .10 * noise(.9, 941))[..., None], poly([(1099, 468.5), (1116, 468.5), (1117, 473), (1113, 476), (1101, 476), (1098, 473)], .9) * .62); c = mix(c, np.array([66, 68, 56]) * (1 + .10 * noise(.9, 943))[..., None], poly([(1098, 462), (1117, 462), (1117, 467), (1098, 467)], .6) * .55)
    it = [('e', (hx - 10.4, hy - 11.5, hx + 11, hy + 10), dk), ('e', (hx - 9.4, hy - 10.8, hx + 9, hy + 9), md), ('e', (hx - 7.6, hy - 9.4, hx + 3.6, hy + 2), lt), ('e', (hx - 8.0, hy - 12.8, hx + 8.4, hy - 3.6), dk), ('e', (hx - 7.2, hy - 12.4, hx + 6.6, hy - 4.8), md), ('e', (hx - 5.4, hy - 12., hx + 1.4, hy - 8.2), lt)]
    z, za = sticker(z, za, 1090, 444, 1124, 474, it, seed=41); za = np.maximum(za * np.clip(463 - Y, 0, 1), 0); sx = 1138.5
    it = [('p', [(sx - 1.2, 448), (sx + 1.2, 448), (1136.6 + 1.2, 498), (1136.6 - 1.2, 498)], dk), ('p', [(sx - .8, 448), (sx + .2, 448), (1136.6 + .2, 498), (1136.6 - .8, 498)], lt), ('p', [(sx - 1.1, 423), (sx + 1.1, 423), (sx + 1.1, 450), (sx - 1.1, 450)], dk), ('p', [(sx - 8, 434), (sx, 430), (sx + 8, 434), (sx + 7.7, 436.4), (sx, 432.8), (sx - 7.7, 436.4)], dk), ('p', [(sx - 6, 433.6), (sx - .4, 431.6), (sx - .4, 433.4), (sx - 5.8, 435)], lt), ('p', [(sx + .4, 431.6), (sx + 6, 433.6), (sx + 5.8, 435), (sx + .4, 433.4)], md), ('p', [(sx - 1.8, 433), (sx + 1.6, 433), (sx + 1., 445), (sx - .7, 445)], lt), ('e', (sx - 1.6, 428.8, sx + 1.4, 432.8), hi), ('e', (sx - 2.1, 446.4, sx + 2.1, 450.4), md)]
    z, za = sticker(z, za, 1128, 420, 1149, 500, it, seed=42)
    rng = np.random.default_rng(43); e = [(1078, 0)] ; L, Rr = [], []; y = 690.
    while y < 752: j = rng.uniform(-2.2, 2.2); L += [(1078.5 + j, y), (1078.5 + j, y + 5.2)]; j = rng.uniform(-2.2, 2.2); Rr += [(1108 + j, y - 1), (1108 + j, y + 4.2)]; y += 6.2
    P = L + Rr[::-1]; it = [('p', [(x + 1.4, y + 1.6) for x, y in P], (98, 90, 80)), ('p', P, (74, 66, 46)), ('p', [(x + .5, y + .5) for x, y in P], (104, 92, 62))]
    for n in range(10):
        y = 691.5 + 6.1 * n; x = 1082. + rng.uniform(-1, 1)
        while x < 1104: q = rng.uniform(1.2, 4.2); it.append(('r', (x, y, min(x + q, 1105.5), y + 2.3), (58, 50, 34))); it.append(('r', (x, y + 2.1, min(x + q, 1105.5), y + 2.7), (148, 132, 92))); x += q + 1.
    c, _ = sticker(c, al, 1070, 684, 1116, 758, it, seed=44); return c, z, za


def vents(c):
    al = np.ones((H, W), np.float32)
    for x, y, k in ((620, 330, 1.), (930, 385, .82), (1010, 409, .76)):
        w = 15 * k; sl = .29; p = lambda dx, dy: (x + dx * k, y + dx * k * sl + dy * k); it = [('p', [p(-17, 1), p(-9, -5.5), p(0, -8), p(9, -5.5), p(17, 1), p(9, 1.2), p(-9, 1.2)], (98, 128, 114)), ('p', [p(-12, .8), p(-6, -3.4), p(0, -4.8), p(6, -3.4), p(12, .8)], (40, 44, 42)), ('p', [p(-17, 1), p(17, 1), p(17, 2), p(-17, 2)], (78, 104, 94))]; c, _ = sticker(c, al, x - 20, y - 16, x + 20, y + 12, it, seed=60 + int(x))
    return c


HOUSE_L = [(1408, 1483, 3, (1.0, .80, .70)), (1483, 1579.5, 3, (1, 1, 1))]


def houses(c0):
    """Row east of the tower: walls and roofs behind the old trees repeated from their own clean bays."""
    c = c0.copy()
    for a, b, k, tint in HOUSE_L:
        n = (b - a) / k; u = ((X - a) % n) / n * n - (n - 25) / 2; sx = np.where(u < 0, 1532.5, np.where(u < 15.5, 1532.5 + u, 1548.5)); v = take(c0, sx, Y + (X - sx) * -.005); v = v * np.array(tint, np.float32); m = np.clip(X + .5 - a, 0, 1) * np.clip(b - X + .5, 0, 1) * (Y > 683) * (Y < 763.5); c = mix(c, v, m)
    r = take(c0, tri(X, 1637, 6), 652 + tri(Y, 0, 6)); top = np.interp(X, [1408, 1483, 1590, 1600], [652, 648, 639.5, 640]); m = np.clip(Y + .5 - top, 0, 1) * (Y < 683) * (X > 1404) * np.clip(1596 - X + (Y - 640) * .2, 0, 1); c = mix(c, r * np.array([.97, 1.0, 1.02]) * (.92 + .10 * ss(0, 12, Y - top))[..., None], m); c = mix(c, np.array([92, 66, 56]), m * np.clip(1.6 - np.abs(Y - 682), 0, 1)); c = mix(c, np.array([118, 74, 60]), m * np.clip(1.6 - np.abs(Y - top - .8), 0, 1)); c = mix(c, np.array([120, 104, 88]), rect(1482.4, 684, 1484, 763, .3) * .7)
    al = np.maximum(m, (Y >= 683) * 1.)
    c, al = sticker(c, al, 1400, 625, 1600, 660, [q for x, t in ((1446, 650), (1521, 645.5), (1562, 642)) for q in (('r', (x - 5, t - 11, x + 5, t + 4), (140, 84, 66)), ('r', (x + 1.6, t - 11, x + 5, t + 4), (112, 68, 54)), ('r', (x - 6, t - 12.4, x + 6, t - 10.4), (150, 132, 114)))], seed=71); return c, al


def hedge(c0, x0, x1, y0, y1, seed, e, a):
    n = noise(2.4, seed) * .8; k = 57. / (y1 - y0); v = take(c0, tri((X - x0) * k + 440, 440, 262), 760 + (Y - y0) * k * .92); t = y0 + n + 3 * np.clip(1 - (X - x0) / 9, 0, 1) ** 2 + 3 * np.clip(1 - (x1 - X) / 9, 0, 1) ** 2; m = np.clip(Y + .5 - t, 0, 1) * np.clip(y1 + .3 * n - Y, 0, 1) * np.clip((X - x0 + n) / 1.5, 0, 1) * np.clip((x1 - X + n) / 1.5, 0, 1); return mix(e, v, m), np.maximum(a, m)


def spruce(c0):
    """Right half of our own spruce, mirrored into a whole tree."""
    x0, x1, y0, y1 = 108, 192, 344, 818; p = c0[y0:y1, x0:x1]; r, g, b = (p[..., i] for i in range(3)); yy, xx = np.mgrid[y0:y1, 0:x1 - x0]; lim = np.interp(yy, [344, 420, 520, 600, 700, 745, 770, 818], [6, 26, 48, 66, 76, 82, 60, 4]); s = np.minimum(r, b) - g
    m = (s < 22) & (r - g < 16) & ((p @ np.float32([.299, .587, .114])) < 150) & (xx < lim); m |= (xx < 6) & (yy > 760) & (yy < 816); m = ndi.binary_opening(ndi.binary_closing(m, iterations=1), iterations=1) | (m & (xx < 40)); lab, _ = ndi.label(m, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; m = lab == sz.argmax(); m = ndi.binary_fill_holes(m)
    a = ndi.gaussian_filter(m * 1., .55); i = ndi.distance_transform_edt(~(m & (s < 6)), return_distances=False, return_indices=True); q = p[i[0], i[1]]; q = lum(q) * .25 + q * .75; h = np.dstack([q * a[..., None], a]); left = h[:, ::-1]; j = np.arange(h.shape[0]); left = left[np.clip(j - 9, 0, None)] * 1.0; left[..., :3] *= .92; return np.concatenate([left, h], 1)


def far(c0):
    """Left of the choir: low houses, three spruces."""
    e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); hc, _ = houses(c0); v = take(hc, tri(X * .8 + 1590, 1600, 71), 636 + (Y - 712) * 1.25); m = np.clip(Y + .5 - (706 + .012 * X), 0, 1) * (X < 214) * (Y < 830); v = v * .72 + np.array([150, 150, 148]) * .28; e = mix(e, v, m); z = np.maximum(z, m); S = spruce(c0)
    for x, f, h, fl, t in ((168, 812, 330, False, .90), (12, 818, 350, True, .92), (92, 822, 412, False, 1.)):
        k = h / 474.; q = S[:, ::-1] if fl else S; sx, sy = (X + .5 - x) / k + S.shape[1] / 2 - .5, (Y + .5 - f) / k + 474 - .5; u = np.dstack([ndi.map_coordinates(ndi.gaussian_filter(q[..., i], .35 / k), [sy, sx], order=1, cval=0) for i in range(4)]); a = u[..., 3].clip(0, 1); col = u[..., :3] / np.maximum(a, 1e-3)[..., None] * t; n = a + z * (1 - a); e = np.where((a > 0)[..., None], (col * a[..., None] + e * (z * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], e); z = n
    return e, z


def lamp(c, al, x, f, h, seed):
    """Black park lantern on a slim post."""
    k = h / 214.; t = f - h; dk, md, lt = (30, 33, 34), (52, 57, 58), (92, 98, 98); r = lambda y0, y1, q: [('r', (x - q, y0, x + q, y1), dk), ('r', (x - q * .7, y0, x, y1), md), ('r', (x - q * .5, y0, x - q * .2, y1), lt)]
    it = r(t + 44 * k, f, max(2.3 * k, .9)) + r(f - 40 * k, f - 1, max(4 * k, 1.4)) + r(f - 7 * k, f + .5, max(6.6 * k, 2)) + r(f - 42 * k, f - 39 * k, max(5.2 * k, 1.8)) + r(t + 40 * k, t + 46 * k, max(4.6 * k, 1.5)) + r(t + 58 * k, t + 60 * k, max(3.6 * k, 1.3))
    it += [('p', [(x - 12 * k, t + 14 * k), (x + 12 * k, t + 14 * k), (x + 7 * k, t + 41 * k), (x - 7 * k, t + 41 * k)], dk), ('p', [(x - 10.4 * k, t + 15.5 * k), (x - .8 * k, t + 15.5 * k), (x - .8 * k, t + 39 * k), (x - 6 * k, t + 39 * k)], (206, 208, 198)), ('p', [(x + .8 * k, t + 15.5 * k), (x + 10.4 * k, t + 15.5 * k), (x + 6 * k, t + 39 * k), (x + .8 * k, t + 39 * k)], (184, 187, 180)), ('p', [(x - 14 * k, t + 14.5 * k), (x + 14 * k, t + 14.5 * k), (x + 6 * k, t + 5 * k), (x - 6 * k, t + 5 * k)], dk), ('p', [(x - 11 * k, t + 13 * k), (x - 1 * k, t + 13 * k), (x - 1 * k, t + 6 * k), (x - 5 * k, t + 6 * k)], md), ('e', (x - 2.6 * k, t, x + 2.6 * k, t + 6 * k), dk)]
    return sticker(c, al, x - 16 * k - 2, t - 2, x + 16 * k + 2, f + 2, it, seed=seed)


def glass(i): x, f, h = LAMPS[i]; k = h / 214.; t = f - h; return [(x - 10.4 * k, t + 15.5 * k), (x + 10.4 * k, t + 15.5 * k), (x + 6 * k, t + 39 * k), (x - 6 * k, t + 39 * k)]


HEDGES = [(-12, 268, 779, 829, 951), (744, 836, 757, 805, 952), (870, 970, 756, 801, 953)]


def ground(c0):
    c = c0.copy(); v = take(c0, X + 262, Y); m = np.clip((np.interp(Y, [834, 850, 880, 886, 916], [66, 66, 83, 130, 153]) - X + 1.5 * noise(3, 921)) / 3, 0, 1) * np.clip((Y - 834) / 2, 0, 1) * np.clip((914 - Y) / 5, 0, 1); c = mix(c, v, m)
    lw = take(c0, tri(X, 110, 40), tri(Y, 822, 6)); c = mix(c, lw, np.clip((92 - X) / 6, 0, 1) * np.clip(835 - Y, 0, 1))
    for x0, x1, a, b, d in ((1336, 1372, 778, 789, 44), (1443, 1490, 776, 803, 52), (1540, 1600, 776, 816, 62)): n = np.clip(np.minimum(X - x0, x1 - X) / 5, 0, 1) * np.clip((Y - a) / 1.5, 0, 1) * np.clip((b - Y) / 3, 0, 1); c = mix(c, take(c0, X + d, Y), n)
    row = take(c0, tri(X, 1606, 62), Y); c = mix(c, row, np.clip(Y - 762.5, 0, 1) * np.clip(779 - Y, 0, 1) * (X > 1421)); r, g, b = c[..., 0], c[..., 1], c[..., 2]; grass = np.clip((g - b - 26) / 26, 0, 1) * np.clip((g - r + 14) / 14, 0, 1) * (Y > 774); c = mix(c, (lum(c) * .52 + c * .48) * np.array([1.03, .99, .98]), grass); return c


def grade(c, k=1.):
    """Brick a little darker and less orange, as on the photos."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = np.clip((r - b - 34) / 40, 0, 1) * np.clip((r - g - 14) / 22, 0, 1); return mix(c, (lum(c) * .30 + c * .70) * np.array([.96, .93, .96]), m * k)


def over(c, al, t, a): n = a + al * (1 - a); return np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c), n


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al0 = matte(c0); e, z = far(c0); own = np.where(z > 0, 1, 0); c, al = e, z
    h, ha = houses(c0); ha = ha * (X > 1400) * (Y > 620); h = np.where((ha > 0)[..., None], h, 0); sky = np.where(X > 1590, al0, 1); lab = (X > 1590) & (Y < np.interp(X, [1590, 1600, 1616, 1640, 1671], [640, 638, 650, 634, 623])); ha = np.where((X > 1590) & (Y < 683), al0 * ~lab, ha); h = np.where(((X > 1590) & (Y < 683))[..., None], f, h); c, al = over(c, al, h, ha); own = np.where(ha > .3, 1, np.where((ha > 0) & (own == 0), 1, own))
    # church
    thin = ndi.binary_dilation(ndi.binary_opening(al0 > .5, np.ones((7, 7))), iterations=1); al0 = al0 * np.where((X < 432) & (Y < 345) | (X > 1398) & (Y > 400) & (Y < 560), thin, 1)                      # loose twigs at the edge of the roof and of the tower
    t, ta = tower(f, al0); t = np.where((Y > 541)[..., None], branches(f), t); edge = X < np.interp(Y, [541, 700, 712, 777], [1406.5, 1410, 1418, 1422]); ta = np.where(Y > 541, (X > 1240) * edge * (Y < 786), ta); nm = poly(NAVE, .35) * np.where(Y < 420, al0, np.where((X < 260) & (Y < 610), al0, 1)); clear = cleared(f)
    chapel, fig = poly(CHAPEL, .4), poly(FIG, .5); bronze = np.clip((34 - (f[..., 0] - f[..., 2])) / 14, 0, 1) * np.clip((116 - lum(f)[..., 0]) / 20, 0, 1); grow = ndi.binary_dilation(fig > .5, iterations=3); core = ndi.binary_erosion(fig > .5, iterations=3); fm = np.where(core, 1, np.where(grow, cv2.GaussianBlur(bronze.astype(np.float32), (0, 0), .5), 0)); fm = np.where(Y < 484, fig * (X < 1089) * np.clip((112 - cv2.GaussianBlur(lum(f)[..., 0], (0, 0), .5)) / 14, 0, 1), fm); fm = np.maximum(fm, poly(PEDESTAL, .3))
    q, gm = gables(clear, chapel, np.maximum(fm, poly(STEPS, 0))); t, ta = over(t, ta, q, nm * (X < 1290)); x = np.array([437., 141.]); ca, cm = sticker(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), 428, 96, 446, 148, [('r', (436.2, 104, 437.8, 146), (52, 58, 54)), ('r', (431.5, 112, 442.5, 113.6), (52, 58, 54)), ('e', (434.6, 122, 439.4, 127), (84, 92, 82)), ('e', (435.4, 101.6, 438.6, 105), (84, 92, 82))], seed=81); t, ta = over(t, ta, ca, cm); ta = ta * (Y < 829); t = grade(t)
    c, al = over(c, al, t, ta); own = np.where((ta > .4) | ((ta > 0) & (own == 0)), 2, own)
    # ground, hedges, monument, lanterns
    g = ground(c0); line = np.interp(X[0], [0, 60, 186, 300, 440, 700, 940, 1060, 1280, 1420, 1672], [818, 818, 806, 812, 806, 798, 794, 783, 781, 778, 763.5])[None] * np.ones((H, 1)); gr = np.clip(Y - line + .5, 0, 1); gr = np.maximum(gr, poly(STEPS, .3)); green = np.clip((f[..., 1] - f[..., 2] - 14) / 14, 0, 1) * np.clip((f[..., 1] - f[..., 0] + 26) / 14, 0, 1); hd = ndi.binary_closing((green > .4) & ((rect(414, 750, 730, 812, 0) + rect(980, 758, 1060, 797, 0)) > 0), iterations=3); hd |= (rect(1163, 760, 1324, 783, 0) > 0) & (X < 1323.5); hd = ndi.gaussian_filter(ndi.binary_fill_holes(ndi.binary_opening(ndi.binary_closing(hd, iterations=4), iterations=2)) * 1., .5); gr = np.maximum(gr, hd)
    shade = .30 * np.exp(-np.clip(Y - line, 0, None) / 3.); g = g * (1 - shade * (Y >= line) * (hd < .3) * (1 - poly(STEPS, 0)))[..., None]; c = mix(c, g, gr); al = np.maximum(al, gr); own = np.where(gr > .5, 3, own); hb = hd
    he, hm = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    for x0, x1, y0, y1, sd in HEDGES: sh = np.clip(1.2 - np.hypot(np.clip(np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + 6, 0, None) / 8, (Y - y1) / 4.), 0, 1) * (Y > y1 - 2); c = c * (1 - .34 * sh * gr)[..., None]; he, hm = hedge(c0, x0, x1, y0, y1, sd, he, hm)
    c, al = over(c, al, he, hm); own = np.where(hm > .4, 3, own); hb = np.maximum(hb, hm); mon, add, aa = person(f); face = poly([(1096, 461), (1119, 461), (1119.4, 468), (1117, 475), (1122, 484), (1088, 484), (1097, 475), (1095, 468)], .5); rim = np.clip((108 - cv2.GaussianBlur(lum(f)[..., 0], (0, 0), .5)) / 12, 0, 1); face = np.where((np.abs(X - 1107.5) > 8) & (Y < 480), face * rim, face); mm = np.maximum(fm * (1 - (Y < 484) * (X > 1088)), face); mm = mm * (1 - (Y < 497) * (X > 1130) * (Y < 484 + (X - 1130) * .9)); mon, mm = over(mon, mm, add, aa); mm = np.maximum(mm, poly(STEPS, .3) * 1.); c, al = over(c, al, mon, mm); own = np.where(mm > .4, 3, own)
    iron = np.zeros((H, W), np.float32)
    for i, (x, y, hh) in enumerate(LAMPS): sh = np.clip(1.2 - np.hypot((X - x - 3) / (5 + .05 * hh), (Y - y) / (1 + .012 * hh)), 0, 1); c = c * (1 - .35 * sh)[..., None]; e0, z0 = lamp(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), x, y, hh, 90 + i); iron = np.maximum(iron, z0); c, al = over(c, al, e0, z0); own = np.where(z0 > .3, 3, np.where((z0 > 0) & (own == 0), 3, own))
    ex = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 9, 0, None) * (Y < 830); c = c.copy(); c[..., 0] -= ex; c[..., 2] -= ex; al = np.where(al < .06, 0, np.where(al > .96, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([np.clip(c, 3, 240), al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    return m, own.astype(np.uint8), dict(hedge=hb * (own == 3), monument=mm * (own == 3), gable=gm * (own == 2), lamp=iron, figure=np.maximum(mm * (Y < 652), 0) * (own == 3), steps=poly(STEPS, .3))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

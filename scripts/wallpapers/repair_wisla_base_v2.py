#!/usr/bin/env python3
"""Vistula valley, arms and sandbars of the middle Vistula BASE V2: the project's own master of 10 December 2026 taken apart. No generation, no outside pixels.

1. Painted sky -> true alpha along the flat horizon.
2. Trees of the island and of both banks are lifted off as one matte; they belong to the seasons.
3. Under the trees lies continuous ground: floodplain meadow, fields behind it, and the water or sand that the crowns hid.
4. The river loses the green mirror of the summer trees and most of the blue of the painted sky.
Planes: back = far plain, main = river, island, both banks, front = nearest sandbar and the grass beyond the ditch, cut along water. Main fades in over back, so distant fog has no edge.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_mazury_base_v2 import H, L, REPO, W, X, Y, g, line, noise, over, ss

SRC = REPO / 'assets/wallpapers/candidates/region-dolina-wisly-local-intake-982f33ff629477ab/master.png'; HOR = 177.; x_ = X[0]
q1 = lambda p: [(400 + x / 1.778, 220 + y / 1.778) for x, y in p]                     # points read from an enlarged crop of the island
ISLAND = [q1([(455, 232), (520, 200), (600, 185), (700, 175), (800, 140), (850, 120), (910, 90), (960, 50), (1040, 56), (1120, 60), (1190, 46), (1260, 66), (1325, 84), (1345, 111), (1400, 111), (1430, 146), (1474, 180), (1472, 232), (1450, 234), (1430, 235), (1400, 262), (1340, 285), (1270, 290), (1150, 287), (1020, 297), (1010, 320), (965, 332), (915, 330), (935, 370), (958, 405), (912, 442), (840, 458), (750, 458), (745, 478), (690, 482), (615, 503), (570, 502), (560, 530), (572, 562), (545, 592), (430, 612), (330, 602), (250, 588), (185, 580), (176, 560), (208, 515), (218, 500), (218, 455), (262, 412), (330, 402), (375, 420), (412, 425), (420, 385), (466, 342), (526, 312), (556, 297), (540, 262), (455, 252)]),
          q1([(985, 410), (1010, 365), (1040, 345), (1075, 350), (1110, 330), (1140, 350), (1175, 345), (1190, 385), (1182, 402), (1230, 390), (1270, 420), (1295, 455), (1290, 487), (1240, 488), (1180, 502), (1130, 507), (1060, 472), (1050, 440)]),
          q1([(870, 480), (890, 440), (930, 415), (980, 405), (1030, 425), (1055, 470), (1100, 505), (1090, 520), (1040, 540), (1020, 560), (970, 582), (900, 582), (850, 577), (845, 550), (865, 525), (885, 500)]),
          q1([(1250, 355), (1290, 318), (1350, 330), (1390, 345), (1420, 335), (1400, 300), (1425, 265), (1480, 240), (1500, 222), (1515, 242), (1548, 238), (1564, 290), (1549, 320), (1510, 345), (1440, 360), (1400, 382), (1330, 387), (1265, 380)]),
          q1([(787, 502), (797, 455), (815, 438), (838, 470), (834, 498)]), q1([(645, 503), (660, 476), (697, 486), (703, 517), (670, 532)])]
LEFT = [[(-9, 460), (31, 464), (45, 471), (49, 450), (70, 440), (94, 440), (115, 422), (130, 411), (154, 422), (168, 411), (189, 401), (206, 389), (231, 390), (241, 380), (266, 370), (290, 375), (315, 366), (336, 355), (353, 345), (371, 338), (402, 331), (420, 313), (451, 313), (479, 306), (518, 298), (556, 294), (585, 288), (612, 283), (618, 270), (610, 250), (598, 236), (580, 243), (560, 240), (532, 240), (510, 233), (492, 236), (470, 246), (444, 252), (426, 258), (422, 296), (416, 300), (405, 289), (400, 277), (386, 270), (368, 269), (352, 273), (349, 283), (338, 279), (322, 280), (313, 291), (311, 301), (300, 298), (280, 299), (267, 304), (262, 296), (240, 296), (200, 312), (150, 318), (138, 303), (95, 294), (60, 296), (-9, 294)]]
RIGHT = [[(1238, 268), (1256, 254), (1282, 252), (1330, 250), (1382, 254), (1387, 246), (1392, 240), (1400, 236), (1409, 241), (1413, 250), (1420, 254), (1440, 246), (1480, 254), (1494, 285), (1530, 282), (1548, 292), (1570, 298), (1586, 316), (1584, 345), (1566, 362), (1580, 354), (1606, 352), (1640, 362), (1644, 340), (1662, 334), (1681, 338), (1681, 770), (1640, 750), (1605, 735), (1600, 707), (1570, 713), (1530, 712), (1500, 700), (1480, 690), (1478, 662), (1440, 650), (1415, 645), (1395, 650), (1360, 640), (1348, 626), (1290, 619), (1275, 628), (1249, 622), (1247, 600), (1262, 586), (1286, 600), (1316, 580), (1336, 572), (1350, 546), (1364, 520), (1400, 522), (1440, 519), (1430, 510), (1464, 493), (1500, 492), (1545, 500), (1565, 495), (1585, 480), (1560, 470), (1503, 466), (1487, 438), (1466, 426), (1450, 417), (1426, 405), (1395, 383), (1377, 370), (1376, 356), (1390, 340), (1380, 326), (1352, 312), (1324, 300), (1303, 294), (1272, 285), (1244, 272)],
         [(1246, 658), (1258, 639), (1287, 622), (1309, 633), (1330, 654), (1330, 687), (1302, 689), (1272, 685), (1246, 670)], [(1331, 665), (1346, 643), (1376, 637), (1400, 659), (1402, 691), (1376, 711), (1350, 704), (1331, 689)]]
FIELD = [[(-9, 270), (640, 200), (640, 262), (424, 280), (424, 240), (262, 262), (262, 334), (200, 322), (170, 348), (-9, 336)], [(1236, 200), (1681, 200), (1681, 352), (1590, 362), (1560, 362), (1586, 350), (1588, 320), (1500, 288), (1482, 262), (1240, 256)]]      # open fields right behind the crowns
GROUND = [[(716, 378), (720, 360), (780, 335), (850, 312), (880, 304), (920, 294), (960, 285), (1000, 279), (1060, 274), (1110, 276), (1150, 284), (1180, 301), (1210, 324), (1228, 348), (1290, 340), (1320, 440), (1000, 640), (430, 640), (440, 575), (500, 552), (530, 530), (560, 495), (600, 478), (650, 462), (672, 440), (690, 418), (712, 400)],
          [(-9, 331), (60, 330), (130, 332), (190, 330), (240, 322), (300, 306), (340, 294), (400, 283), (430, 272), (520, 260), (640, 252), (640, 300), (560, 300), (400, 340), (-9, 510)],
          [(1236, 254), (1300, 251), (1370, 256), (1440, 277), (1500, 300), (1560, 330), (1600, 347), (1681, 353), (1681, 950), (1100, 950), (1240, 600), (1340, 590), (1340, 545), (1400, 520), (1466, 500), (1464, 445), (1406, 402), (1388, 372), (1402, 342), (1340, 312), (1236, 276)]]      # ground really standing under the crowns; outside it they hide water, sand or fields
BANK_L = [(-9, 499), (25, 487), (45, 476), (85, 461), (130, 441), (150, 432), (200, 411), (230, 401), (270, 385), (285, 378), (330, 363), (350, 349), (370, 342), (400, 328), (430, 318), (455, 313), (475, 308), (500, 304), (520, 300), (560, 297), (620, 287), (700, 276), (760, 269)]
BANK_I = [(444, 586), (470, 597), (500, 605), (545, 609), (575, 613), (610, 618), (640, 617), (680, 611), (720, 608), (760, 603), (800, 594), (845, 581), (880, 571), (920, 561), (960, 550), (1000, 536), (1046, 527), (1085, 513), (1140, 501), (1186, 480), (1204, 474)]
BANK_R = [(1236, 280), (1266, 292), (1303, 303), (1334, 313), (1364, 326), (1389, 340), (1377, 358), (1369, 384), (1395, 406), (1426, 419), (1451, 436), (1460, 446), (1469, 471), (1463, 492), (1436, 508)]
INLET = [(1112, 452), (1150, 449), (1200, 445), (1262, 437), (1300, 446), (1290, 470), (1200, 480), (1184, 473), (1160, 462)]
VALLEY = [(790, 219), (1000, 224), (1236, 256), (1244, 286), (1390, 330), (1380, 392), (1475, 446), (1475, 500), (1440, 520), (1350, 560), (1350, 602), (1230, 602), (1240, 720), (1610, 815), (1610, 830), (1180, 780), (1180, 950), (-9, 950), (-9, 490), (330, 352), (560, 290), (815, 258)]
CREEK = [(1257, 725), (1287, 736), (1317, 740), (1339, 749), (1372, 764), (1402, 779), (1435, 790), (1472, 796), (1517, 805), (1557, 816), (1598, 821), (1550, 825), (1487, 811), (1450, 802), (1406, 795), (1369, 774), (1339, 761), (1302, 753), (1265, 752), (1230, 760), (1190, 770), (1190, 745)]
ISLAND_ALL = [(640, 380), (860, 296), (1150, 270), (1300, 360), (1262, 436), (1190, 490), (1000, 534), (640, 612), (480, 590), (500, 560), (660, 450)]
BANKS = [[(-9, 440), (130, 410), (330, 350), (500, 290), (640, 280), (640, 284), (330, 360), (130, 436), (-9, 492)], [(1240, 280), (1392, 390), (1480, 480), (1440, 530), (1190, 600), (1130, 710), (1681, 830), (1681, 340), (1600, 370)]]
FRONT = [(-9, 950), (740, 850), (860, 813), (930, 790), (1050, 774), (1180, 762), (1257, 740), (1310, 747), (1345, 757), (1402, 787), (1480, 802), (1556, 820), (1610, 826), (1681, 846), (1681, 950)]      # along the ditch and the channel between the bars


def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255


def union(ps): return np.maximum.reduce([poly(p) for p in ps])


def big(m, n): lab, _ = ndi.label(m, np.ones((3, 3))); k = np.bincount(lab.ravel()); k[0] = 0; return k[lab] > n


def fill(c, ok): j = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); return c[j[0], j[1]]


def rowfill(c, ok):
    """Hidden pixels from the same row: mirrored about the nearest open pixel, so level bands of fields and water run on."""
    out = c.copy()
    for y in range(H):
        o = ok[y]
        if o.all() or not o.any(): continue
        i = np.nonzero(o)[0]; k = np.searchsorted(i, np.arange(W)); lo, hi = i[np.clip(k - 1, 0, len(i) - 1)], i[np.clip(k, 0, len(i) - 1)]; x = np.arange(W); e = np.where(np.abs(x - lo) <= np.abs(hi - x), lo, hi); e = np.where((x > 1300) & (y < 362), hi, np.where((x < 420) & (y < 345), lo, e)) if y > 240 else e; m = np.clip(2 * e - x, 0, W - 1); m = np.where(o[m], m, e); out[y] = np.where(o[:, None], c[y], c[y, m])
    return out


def split(c):
    lu = c @ L; sky = np.array([184, 201, 222], np.float32); solid = fill(c, (lu < 135) & (Y > 180) | (Y > 190)); land = np.clip((c @ L - 192) / np.minimum(solid @ L - 192, -20), 0, 1); land = np.where(Y > 187, 1, np.where(Y < 175, 0, land)); land = np.maximum.accumulate(np.where(land < .12, 0, land), 0)
    s = g(c, (.7, .7, 0)); ex = s[..., 1] - (s[..., 0] + s[..., 2]) / 2; rb = s[..., 0] - s[..., 2]; ls = s @ L
    P = union(ISLAND + LEFT + RIGHT); jag = (g(lu, 4) - lu) / 70; P = np.clip((g(P, 1.6) - .5) * 2.6 + .5 + np.clip(jag, -.35, .35) * (P < .999), 0, 1); k = np.maximum(np.clip((ex - 3) / 6, 0, 1), np.clip((70 - ls) / 12, 0, 1)); F = union(FIELD)
    kf = np.clip((104 - ls) / 16, 0, 1) * np.clip((62 - rb) / 14, 0, 1); k = k * (1 - F) + np.minimum(k, kf) * F; t = P * k; core = ndi.binary_fill_holes(big(t > .5, 60)); t = np.where(core | ndi.binary_dilation(core, iterations=2), t, 0); inner = ndi.binary_erosion(ndi.binary_closing(core, iterations=2), iterations=3); t = np.maximum(t, inner * (1 - F)); t[t < .05] = 0
    rim = ndi.binary_dilation(t < .5, iterations=3); f = (t > .92) * 1.; pale = rim & (lu > g(lu * f, 5) / np.maximum(g(f, 5), .05) + 12); ok = (t > .92) & (ex > 5) & ~pale; leaf = fill(c, ok); leaf = np.where(((t > .92) & ~pale)[..., None], c, leaf); return land, t, leaf, ex, rb, lu, solid


def meadow(c, seen):
    """Floodplain grass under the trees: grass of the master, smaller with distance; colour runs in from the open grass around, with dry and sandy spots."""
    fold = lambda v, n: np.abs((v % (2 * n - 2)) - (n - 1)); z = np.maximum((Y - HOR) / 560, .10); out = np.zeros_like(c); wt = 0; zs = np.geomspace(.10, 1.1, 9); pat = [(714, 768, 1400, 1560), (718, 748, 1360, 1440), (722, 776, 1470, 1610), (690, 730, 1420, 1500)]; ps = []
    for y0, y1, x0, x1 in pat: p = c[y0:y1, x0:x1]; p = p - g(p, (9, 12, 0)); ps.append(p)
    pick = np.stack([noise((9, 24), 60 + i) for i in range(4)]); pick = np.exp(3 * pick); pick /= pick.sum(0)
    for n, zi in enumerate(zs):
        near = np.clip(1 - np.abs(np.log(z / zi)) / np.log(zs[1] / zs[0]), 0, 1)
        if n == 0: near = np.where(z < zi, 1, near)
        if near.max() <= 0: continue
        for i, p in enumerate(ps): q = cv2.remap(cv2.GaussianBlur(p, (0, 0), max(.35 / zi - .35, .01)), fold(X / zi + 57 * i + 91 * n, p.shape[1]).astype(np.float32), fold(Y / zi * 1.15 + 23 * i, p.shape[0]).astype(np.float32), cv2.INTER_CUBIC); out += (near * pick[i])[..., None] * q
    m = seen * 1.; lo = 0; w = 0
    for s in (10, 30, 80): k = g(m, (s * .6, s)); a = np.clip(k * 6, 0, 1)[..., None] / s ** 1.5; lo = lo + a * g(c * m[..., None], (s * .6, s, 0)) / np.maximum(k, 1e-3)[..., None]; w = w + a
    lo = lo / np.maximum(w, 1e-6); shade = np.clip(ndi.distance_transform_edt(~seen) / (60 * z + 6), 0, 1)[..., None]; col = lo * (1 - .16 * shade); dry = ss(.3, 1.5, noise((5, 22), 64) * .7 + noise((2, 8), 65) * .7)[..., None] * .55; dark = ss(.2, 1.5, noise((3, 11), 66) * .8 + noise((8, 26), 67) * .6)[..., None] * .34
    col = col * (1 - dry) + np.array([134, 122, 74]) * dry; col = col * (1 - dark) + np.array([62, 72, 38]) * dark; return col * (1 + .05 * noise((.7, 1.4), 68))[..., None] + out * 1.05


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); land, tree, leaf, ex, rb, lu, solid = split(c); hid = tree > .02; open_ = ~ndi.binary_dilation(hid, iterations=2)
    # river: colour separates it from land; along the banks, where it mirrors trees, the traced waterline does
    below = np.zeros((H, W), bool); yl = np.interp(x_, *zip(*BANK_L)); below |= (Y > yl[None]) & (Y < yl[None] + np.interp(x_, [0, 440, 560], [95, 60, 14])[None]) & (x_ < 760); yi = np.interp(x_, *zip(*BANK_I)); below |= (Y > yi[None]) & (Y < yi[None] + np.interp(x_, [444, 760, 1000, 1060, 1186], [80, 60, 24, 15, 13])[None]) & (x_ > 444) & (x_ < 1204)
    xr = np.interp(Y[:, 0], *zip(*sorted((y, x) for x, y in BANK_R))); below |= (X < xr[:, None]) & (X > xr[:, None] - 60) & (Y > 278) & (Y < 506); below |= poly(INLET) > .5; below |= poly(CREEK) > .5
    solid_land = np.maximum(ss(17, 30, rb), ss(6, 11, ex)); bright = ss(24, 34, rb) * ss(118, 134, lu); lnd = np.where(below, bright, solid_land); valley = poly(VALLEY) > .5; lnd = np.where(valley & ((Y > 262) | (lu > 122)), lnd, 1); river = big(ndi.binary_opening(lnd < .5, iterations=1), 160); lnd = np.where(river | ndi.binary_dilation(river, iterations=2), lnd, 1); lnd = np.where(ndi.binary_dilation(below, iterations=3), g(lnd, 1.0), lnd); gr = union(GROUND); wob = (Y - 150) / 70; gr = cv2.remap(gr, X + (noise((5, 7), 71) * 1.1 + noise((14, 22), 72) * 1.6) * wob, Y + (noise((5, 9), 73) * .6 + noise((9, 26), 74) * .8) * wob, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # crowns outside the ground hide water, sand or fields of the same row
    U = ndi.binary_dilation(hid, iterations=3); un = rowfill(np.dstack([c, lnd * 255]), ~U); un[..., 3] = np.where(poly(VALLEY) > .5, un[..., 3], 255); un[..., :3] = np.where(U[..., None], g(un[..., :3], (.8, .5, 0)), un[..., :3]); ul = np.clip((ndi.median_filter(un[..., 3], (7, 3)) / 255 - .5) * 1.5 + .5, 0, 1); md = meadow(c, open_ & (ex > 9) & (Y > 262) & (lnd > .9) & (union([ISLAND_ALL, BANKS[0], BANKS[1]]) > .5)); jag = np.clip((g(gr, 2.2) - .5) * 3 + .5 + .18 * noise((1.2, 3), 64), 0, 1); h = np.clip(g(U * 1., 1.0) * 1.0, 0, 1); h = np.where(hid, 1, h)[..., None]
    under = un[..., :3] * (1 - jag[..., None]) + md * jag[..., None]; full = c * (1 - h) + under * h; L2 = lnd * (1 - h[..., 0]) + np.maximum(ul, jag) * h[..., 0]; hw = h[..., 0]
    # water: neutral colour, no green mirror of the trees
    w = L2 < .5; m = ndi.binary_erosion(w, iterations=2) * 1.; low = lambda s: g(full * m[..., None], (*s, 0)) / np.maximum(g(m, s), 1e-3)[..., None]; near, wide = low((3, 6)), low((26, 110)); has = np.clip(g(m, (26, 110)) * 8, 0, 1)[..., None]; far = ss(330, 235, Y)[..., None]; d = np.clip(near - wide, -70, 40) * np.clip(g(m, (3, 6)) * 12 - .6, 0, 1)[..., None]; v = full - d * (.88 - .5 * far) * has; t = (v @ L)[..., None]; k = .45 - .37 * np.clip(g(below * 1., 4) * 1.4, 0, 1)[..., None]; v = (v * k + t * (1 - k) * np.array([.96, 1.0, 1.05])) * .96
    a = 1 - np.clip(L2, 0, 1)[..., None]; v = np.where(np.isfinite(v), v, full); full = full * (1 - a) + v * a
    base = np.where((land < 1)[..., None], solid, full); al = land; F = np.clip(base, 4, 246); mk = ss(204, 236, Y); fp = poly(FRONT); fr = (fp > .5) * ndi.grey_erosion(np.clip(L2, 0, 1), (3, 3)); fr = np.where(fr < .03, 0, fr) * (Y > 580); lone = big(fr > .5, 900); fr = np.where(ndi.binary_dilation(lone, iterations=2), fr, 0)
    rgba = lambda q: (lambda z: np.where(z[..., 3:] == 0, 0, z))(np.dstack([F, np.clip(q, 0, 1) * 255]).round().clip(0, 255).astype(np.uint8)); FA, N, A = rgba(al * (Y < 240)), rgba(mk * al), rgba(fr); im = Image.fromarray(FA); im.alpha_composite(Image.fromarray(N)); im.alpha_composite(Image.fromarray(A)); B = np.array(im); B[B[..., 3] == 0] = 0; im = Image.fromarray(N); im.alpha_composite(Image.fromarray(A)); NA = np.array(im); NA[NA[..., 3] == 0] = 0
    return dict(base=B, far=FA, near=NA, main=N, occ=dict(back=FA[..., 3] / 255., main=N[..., 3] / 255., front=A[..., 3] / 255.), water=(L2 < .5) & (B[..., 3] > 250), land=np.clip(L2, 0, 1), tree=tree, leaf=leaf, ground=gr, under=hw * jag, raw=c)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum()), 'tree_px': int((r['tree'] > .5).sum())}))

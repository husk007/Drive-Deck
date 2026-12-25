#!/usr/bin/env python3
"""Gdynia Dar Pomorza BASE V2: bounded repair of the field-batch-v1 master. No generation, no photo pixels.

1. Skyline, masts, tops and furled yards: chroma-key residue removed, smooth sub-pixel outlines.
2. Rigging against the sky, broken by the key, redrawn as continuous stays, shrouds, ratlines, backstays, lifts
   and footropes that run into the surviving lines in front of the buildings; mizzen gaff added.
3. Planters emptied (plants belong to the season layers), illegible stern lettering removed.
4. Whole frame mirrored: seen from the water north of the pier the bow points seaward, i.e. left.
All coordinates below are in the unmirrored master.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import savgol_filter

H, W = 941, 1672
LUM = np.array([.299, .587, .114])
YY, XX = np.mgrid[0:H, 0:W].astype(float)
Q = 6
# building skyline, left to right (pixel edges), closed along the bottom of the frame
SKYLINE = [(0, 566.5), (40, 563.5), (72, 561.5), (74, 558), (178, 558), (185, 560), (192, 563), (193, 572), (212, 575), (232, 580.5), (252, 586.5), (268, 592), (276, 597), (275, 600.5), (273, 603), (273, 641),
           (537, 641), (537, 636.5), (658, 636.5), (658, 644), (890.5, 644), (890.5, 633.5), (899, 633.5), (899, 640.5), (990, 640.5), (1019, 635.5), (1194, 635.5), (1194, 623), (1287, 623), (1296, 612), (1325, 611),
           (1331, 605.5), (1344, 604), (1344.5, 586.5), (1362, 586.5), (1362, 602.5), (1365.5, 602.5), (1365.5, 502), (1364, 500), (1368, 496), (1383.5, 495.5), (1383.5, 460.5), (1381, 458.5), (1381, 456.5), (1389, 454), (1407, 452.7),
           (1425, 453.7), (1436, 456), (1437, 458.5), (1435, 460.5), (1435, 496), (1443, 497.5), (1443, 621.5), (1461, 621.5), (1461, 625), (1459.5, 626), (1459.5, 635.5), (1477, 635.5), (1479, 631.5), (1521, 631.5), (1527, 640),
           (1512, 680), (1530, 671), (1560, 667), (1600, 661.5), (1640, 658.5), (1672, 657.5), (1672, 941), (0, 941)]
VENTS = [[(613.5, 646), (613.5, 631), (616, 627), (620, 624.6), (629, 624.6), (633, 627), (635.5, 631), (635.5, 646)], [(992, 646), (992, 635), (996, 630.5), (1002, 628), (1011, 628), (1017, 630.5), (1021, 635), (1021, 646)]]
MASTS = [  # polygons, top to foot
 [(401.8, 127), (404.6, 127), (405.6, 165), (407, 167), (408, 220), (409.8, 240), (411, 300), (412.3, 305), (412.3, 342), (409.8, 344), (409.5, 364), (409.5, 440), (412, 450), (414.3, 455), (414.3, 512), (412.3, 514), (412.8, 545), (416.8, 653), (405.6, 653), (401, 545), (400.8, 514), (398.4, 512), (398.4, 452), (402, 440), (401.3, 364), (400.4, 362), (400.4, 344), (399.4, 342), (399.4, 305), (404.6, 296), (403.8, 240), (402.6, 220), (402, 167), (402, 165)],
 [(732.5, 28), (735.8, 28), (737.2, 71), (738.2, 73), (743, 140), (745.8, 200), (746.5, 230), (749, 236), (749, 280), (746.5, 282), (746.3, 303), (747.5, 385), (748.6, 408), (750, 413), (749, 489), (749, 518), (749.6, 535), (754.8, 653), (741.5, 653), (736.3, 535), (735.6, 518), (734.4, 489), (734.6, 413), (740, 408), (739, 385), (737, 303), (735.8, 282), (736.3, 236), (739.5, 230), (738.8, 200), (736.6, 140), (733.6, 73), (733, 71)],
 [(1110.5, 82), (1113.6, 82), (1114.8, 122), (1116.3, 124), (1118.3, 188), (1119.8, 206), (1121.8, 270), (1125, 280), (1125, 320), (1121.7, 322), (1121.7, 344), (1122.4, 346), (1124.4, 415), (1125.3, 440), (1128.3, 447), (1128.3, 516), (1126.6, 518), (1127.3, 545), (1131.8, 653), (1119.1, 653), (1114, 545), (1114.4, 518), (1112.6, 516), (1112.6, 447), (1115.3, 440), (1115, 415), (1112.9, 346), (1111.8, 344), (1111.8, 322), (1110.4, 320), (1110.6, 280), (1116, 270), (1114.4, 206), (1113.3, 188), (1110.8, 124), (1110.6, 122)]]
TRUCKS = [[(398, 139), (410.5, 139), (410.5, 142), (406, 143.5), (402, 143.5), (398, 142)], [(727.8, 40), (740.2, 40), (740.2, 42.6), (736, 44.5), (732, 44.5), (727.8, 42.6)], [(1107, 93.4), (1117.3, 93.4), (1117.3, 96.4), (1114.5, 97.6), (1110, 97.6), (1107, 96.4)]]
TOPS = [[(376.6, 339.2), (400, 337.8), (419, 338.6), (421.4, 341), (420.5, 343.4), (414, 343.2), (400, 341.2), (376.6, 341.2)], [(365, 508.6), (390, 507.6), (424, 509), (428.6, 511.4), (427, 513.8), (412, 512.8), (365, 511.4)],
        [(710.4, 276.4), (735, 275), (757, 276.2), (760.4, 279), (758.5, 281.8), (748, 280.8), (735, 278.8), (710.4, 278.8)], [(698, 487.4), (735, 486.6), (763, 487.8), (767, 490), (765.4, 493), (750, 491.8), (698, 490.8)],
        [(1087.4, 317.4), (1112, 316), (1131, 317.2), (1134.4, 320.2), (1132, 323.4), (1122, 322), (1110, 320), (1087.4, 320)], [(1077, 514.6), (1112, 514), (1140, 514.8), (1144.6, 516.6), (1143, 519.4), (1125, 518.6), (1077, 517.6)]]
YARDS = [((326, 232), (482, 218)), ((303, 305.5), (509, 290)), ((288, 431.5), (529, 418)), ((281, 453.5), (538, 440.5)), ((273, 549.5), (559, 540)),
         ((643, 155), (850, 134.5)), ((613, 235), (880, 215.5)), ((576, 396), (925, 376)), ((571, 420.5), (935, 397)), ((557, 531), (961, 516.5)),
         ((1012, 199.5), (1215, 183)), ((983, 283), (1250, 267)), ((957, 432.5), (1282, 416)), ((952, 454.5), (1293, 436)), ((942, 556), (1312, 545.5))]
AXIS = [405.5, 742.5, 1118.5]
PAINTED = [((304, 363), (451, 538)), ((235, 303), (412, 518.5)), ((279, 345), (446, 541))]      # white doublings of each mast
SPRIT = [(1452, 660), (1480, 650.8), (1520, 638.4), (1555, 626.4), (1600, 609.6), (1613, 605.8), (1626, 604), (1636, 602.6), (1636.6, 605.6), (1628, 608), (1622, 610.6), (1600, 618.4), (1560, 635), (1520, 651.6), (1488, 665.5), (1452, 680)]
NET = [(1489, 665), (1520, 651), (1560, 634.5), (1600, 618), (1616, 614), (1603, 623), (1566, 647), (1534, 668.5), (1489, 700)]
# lines: (x, y) points, width, opacity
S, M, F = (1.7, .92), (1.1, .82), (.9, .55)      # standing stay, shroud/backstay, running rigging


def rig():
    L = []; add = lambda p, k: L.append((p, *k))
    def shrouds(top, foot, k, rungs=None, step=7.):
        """top/foot: point lists; ratlines between the outermost shrouds."""
        for a, b in zip(top, foot): add([a, b], k)
        if rungs:
            f = lambda a, b, y: a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
            for y in np.arange(rungs[0], rungs[1], step):
                x0, x1 = f(top[0], foot[0], y), f(top[-1], foot[-1], y); add([(x0, y), ((x0 + x1) / 2, y + .5), (x1, y)], (.85, .62))
    yb = 649.; at = lambda xs: [(x, yb) for x in xs]
    fan = lambda x0, x1, y, n: [(x, y) for x in np.linspace(x0, x1, n)]
    # lower shrouds down to the surviving ones in front of the buildings
    shrouds(fan(390, 398, 513, 6), at([340, 354.7, 364.5, 372.5, 384.2, 396.2]), M, (531, 644)); shrouds(fan(411, 413.5, 513, 3), at([419, 425, 432.6]), M, (531, 644))
    shrouds(fan(724.5, 734, 491, 6), at([680.6, 695.6, 707.3, 715.2, 728.2, 737.6]), M, (508, 645)); shrouds(fan(749.5, 753, 491, 3), at([759, 765.7, 775.7]), M, (508, 645))
    shrouds(fan(1101, 1112, 518, 6), at([1064.4, 1078.3, 1088.2, 1094, 1106, 1115]), M, (535, 638)); shrouds(fan(1126, 1129, 518, 3), at([1133, 1140, 1149.6]), M, (535, 638))
    # topmast and topgallant shrouds
    shrouds(fan(398.5, 401, 345, 4), fan(369, 392, 508.5, 4), (1.1, .8), (364, 505), 7.5); shrouds(fan(409, 410, 345, 2), fan(416.5, 422, 509, 2), (1.1, .8), (380, 505), 7.5)
    shrouds(fan(733.5, 736, 282, 4), fan(702, 729, 487, 4), (1.1, .8), (303, 484), 7.5); shrouds(fan(746.5, 747.5, 282, 2), fan(754.5, 761, 487, 2), (1.1, .8), (330, 484), 7.5)
    shrouds(fan(1109.5, 1112, 323, 4), fan(1081, 1107, 514.5, 4), (1.1, .8), (343, 512), 7.5); shrouds(fan(1121.5, 1122.5, 323, 2), fan(1131, 1138, 515, 2), (1.1, .8), (365, 512), 7.5)
    shrouds(fan(402.5, 404, 236, 3), fan(379, 396, 339, 3), (1., .75), (262, 336), 8.); add([(409.4, 236), (416.5, 339)], (1., .75))
    shrouds(fan(738, 739.5, 157, 3), fan(712.5, 733, 276, 3), (1., .75), (182, 273), 8.); add([(745.4, 157), (755, 276)], (1., .75))
    shrouds(fan(1112.5, 1114, 205, 3), fan(1089.5, 1108, 317, 3), (1., .75), (230, 314), 8.); add([(1119.6, 205), (1129.5, 317)], (1., .75))
    # futtock shrouds
    for a, b in (((368, 511), (391, 535)), ((381, 511), (394, 532)), ((424, 512.5), (412.5, 533)), ((702, 490), (727, 513)), ((714, 490), (729, 510)), ((762, 492), (751, 511)), ((1081, 517), (1103, 540)), ((1092, 517), (1105, 537)), ((1139, 519), (1128, 538))): add([a, b], (1.1, .8))
    # backstays, aft and down from each mast head
    for p in ([(403, 168), (287, 648)], [(403.6, 171), (290, 638)], [(404, 240), (316, 649)], [(401.5, 345), (321, 649)], [(734.5, 77), (595, 649)], [(735.5, 81), (598.4, 644)], [(739.5, 160), (638.6, 648)], [(740, 164), (643, 646)], [(735.5, 284), (658, 649)], [(736, 287), (662, 647)],
              [(1112, 127), (1010, 631)], [(1112.6, 131), (1014, 629)], [(1115, 208), (1035, 648)], [(1115.6, 212), (1038.4, 642)], [(1112, 325), (1047, 649)], [(1112.6, 329), (1052, 642)]): add(p, M)
    # stays, forward and down
    sag = lambda a, b, d: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4 * d * t * (1 - t)) for t in np.linspace(0, 1, 15)]
    add([(424, 513), (560, 620.5), (590, 643)], S); add(sag((411.5, 346), (737, 563), 3), S); add(sag((409, 238), (735, 322), 4), M); add(sag((406.4, 168), (738, 219), 4), M)
    add([(762, 493), (960, 639.5), (964, 642.5)], S); add([(749, 282), (992, 636)], S); add(sag((745.5, 158), (1111, 343), 4), M); add(sag((738, 76), (1113, 200), 5), M)
    add([(1139, 518.5), (1264, 626), (1280, 642)], S); add([(1124, 323), (1290, 494.5), (1372, 573.2)], S); add([(1121, 322), (1232, 407), (1372, 505.2)], M); add([(1436, 549.2), (1500, 592), (1553, 628)], M)
    add([(1119.4, 206), (1245, 331), (1323, 405), (1389, 462.3)], M); add([(1428, 490.7), (1444, 501), (1520, 547.5), (1611, 605)], M); add([(1115.6, 128), (1240, 277), (1338, 376.5), (1404, 440), (1408, 444)], M); add([(1427, 461.7), (1500, 520), (1614, 604)], M)
    # lifts, footropes, spanker gaff tackle
    head = [168, 238, 300, None, 437, 76, 159, 236, None, 411, 127, 206, 272, None, 443]
    for i, ((x0, y0), (x1, y1)) in enumerate(YARDS):
        ax = AXIS[i // 5]; n = (x1 - x0); inn = .045
        for s in (0, 1):
            tip = np.array([x0 + n * inn, y0 + (y1 - y0) * inn]) if s == 0 else np.array([x1 - n * inn, y1 - (y1 - y0) * inn])
            if head[i]: add([(ax, head[i]), tuple(tip)], F)
            mid = np.array([ax, y0 + (y1 - y0) * (ax - x0) / n + 5]); p = sag(tuple(tip + [0, 1.5]), tuple(mid), 8.5); add(p, F)
    for p in ([(319, 390), (212, 573), (208, 580)], [(319, 390), (229, 566), (224, 580)], [(319, 390), (402, 354)], [(350, 445), (402, 372)]): add(p, F)
    # braces of the lower and topgallant yards, led aft
    for a, b in (((574, 531), (408, 640)), ((593, 395), (409, 512)), ((625, 235), (410, 345)), ((957, 556), (752, 640)), ((972, 431.5), (752, 492)), ((996, 283), (750, 283)), ((1027, 199), (746, 162))): add(sag(a, b, 5), F)
    return L


def cover(draw, box=None):
    im = Image.new('L', (W * Q, H * Q)); draw(ImageDraw.Draw(im)); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def polys(ps): return cover(lambda g: [g.polygon([(x * Q, y * Q) for x, y in p], fill=255) for p in ps])


def lines(L):
    al = np.zeros((H, W))
    for w, o in sorted({l[1:] for l in L}):
        def d(g):
            for p, ww, oo in L:
                if (ww, oo) == (w, o): g.line([((x) * Q, (y) * Q) for x, y in p], fill=255, width=max(2, round(w * Q)), joint='curve')
        al = np.maximum(al, cover(d) * o)
    return al


def nearest(c, keep, where):
    i = ndi.distance_transform_edt(~keep, return_distances=False, return_indices=True); c[where] = c[i[0], i[1]][where]


def yard(a, p, q):
    """Smooth envelope of one furled yard measured on the master, returned as a polygon."""
    L = a[..., :3] @ LUM; al = a[..., 3]; xs = np.arange(int(p[0]), int(q[0]) + 1); n = q[0] - p[0]; up, lo = [], []
    ax = min(AXIS, key=lambda v: abs(v - (p[0] + q[0]) / 2))
    for x in xs:
        t = (x - p[0]) / n; yc = p[1] + (q[1] - p[1]) * t; r = 13 if min(t, 1 - t) > .12 else 6; ys = np.arange(int(yc) - r, int(yc) + r + 1)
        solid = (al[ys, x] > 150) & (L[ys, x] > 88); lab, k = ndi.label(ndi.binary_closing(np.pad(solid, 3), iterations=2)[3:-3])
        if not k or abs(x - ax) < 11: up.append(np.nan); lo.append(np.nan); continue
        s = ndi.sum(np.ones(len(ys)), lab, range(1, k + 1)); j = int(np.argmax(s)) + 1; w = np.where(lab == j)[0]
        up.append(ys[w[0]]); lo.append(ys[w[-1]] + 1.6)
    out = []
    for v, sg in ((up, -1), (lo, 1)):
        v = np.array(v, float); ok = np.isfinite(v); v = np.interp(xs, xs[ok], v[ok]); v = ndi.median_filter(v, 13); v = savgol_filter(v, 25, 2); out.append(v)
    up, lo = out; mid = (up + lo) / 2; hw = (lo - up) / 2; t = (xs - p[0]) / n; e = np.minimum(t, 1 - t) * n
    hw = np.minimum(np.maximum(hw, 1.1), 1.25 + np.clip(e - 12, 0, None) * .22)
    return [(x + .5, y) for x, y in zip(xs, mid - hw)] + [(x + .5, y) for x, y in zip(xs[::-1], (mid + hw)[::-1])]


def neutral(c, w):
    """Remove green/magenta key spill, luminance preserved."""
    L = c @ LUM; r, g, b = (c[..., i] for i in range(3)); t = np.where(b > g, (r + b) / 2, np.where(g > r, np.maximum(r, b), g)); n = np.stack([r, t, b], -1)
    strong = np.clip((np.abs(g - (r + b) / 2) - 26) / 20, 0, 1) * ((b > g) | (g > r)); beige = L[..., None] * np.array([1.05, .995, .90]); n *= (L / np.maximum(n @ LUM, 1))[..., None]
    n = n * (1 - strong[..., None]) + beige * strong[..., None]; return c * (1 - w[..., None]) + n * w[..., None]


def clean_static(c):
    """Empty planters and an unlettered stern."""
    for x0, x1, y0, y1, dx in ((46, 79, 739.5, 773.3, -33), (79, 99, 739.5, 773.3, -66), (56, 92, 732, 739.5, -33)):
        m = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1); src = c.copy(); yy, xx = np.where(m); c[yy, xx] = src[yy, xx + dx]
    # glazed bays of the hall behind the right planter: the clean bay 1545-1584 repeated after its pier
    src = c.copy(); m = (XX >= 1584) & (XX < 1628) & (YY >= 729) & (YY < 773.3); yy, xx = np.where(m); c[yy, xx] = src[yy, xx - 44]
    t = polys([[(152.5, 742.2), (160, 743), (170, 746), (178, 750.5), (184, 756), (186, 759), (176, 758.8), (165.5, 757)]]); t = ndi.gaussian_filter(t, .5)
    tone = np.median(c[749:757, 178:184].reshape(-1, 3), 0); lit = 1.05 - .010 * (YY - 742) + .0016 * (XX - 168)
    fill = tone * lit[..., None]; c[:] = c * (1 - t[..., None]) + fill * t[..., None]


SLATE, STONE, SHADE = (97, 104, 111), (206, 190, 169), (139, 131, 121)
STRIPS = [  # skyline segments repainted as clean roof edges: points, colour, thickness
 ([(-3, 566.7), (40, 563.5), (73, 561.4)], SLATE, 6), ([(191, 571.8), (212, 575), (234, 581)], SLATE, 5), ([(230, 580), (252, 586.5), (268, 592), (276.5, 597)], (168, 163, 152), 2.6),
 ([(273, 641), (537, 641)], SLATE, 4), ([(537, 636.5), (658, 636.5)], SLATE, 5), ([(657, 644), (891, 644)], SLATE, 4.6), ([(899, 640.5), (990, 640.5)], SLATE, 4), ([(1019, 635.5), (1194, 635.5)], SLATE, 4), ([(1194, 623), (1287, 623)], SLATE, 3),
 ([(1287, 623), (1296, 612), (1325, 611), (1331, 605.5), (1344, 604)], (120, 119, 115), 4), ([(1368, 602), (1368, 501)], STONE, 2.6), ([(1364, 498), (1368, 496), (1384, 495.5)], (120, 122, 122), 3), ([(1386, 495), (1386, 460)], STONE, 2.6),
 ([(1432.4, 460), (1432.4, 495)], STONE, 2.6), ([(1440.4, 499), (1440.4, 621)], SHADE, 2.6), ([(1434, 497), (1443.5, 497.5)], (120, 122, 122), 3), ([(1380, 458), (1389, 454), (1407, 452.7), (1425, 453.7), (1438, 458)], (112, 116, 119), 4),
 ([(1443, 621.5), (1462, 621.5)], (120, 122, 122), 3), ([(1457, 626), (1457, 652)], STONE, 2.6), ([(1461, 635.5), (1477, 635.5), (1479, 631.5), (1521, 631.5), (1527, 640)], SLATE, 4),
 ([(1530, 671), (1560, 667), (1600, 661.5), (1640, 658.5), (1675, 657.5)], (116, 123, 130), 6.5)]


def roofs(c, town):
    g = c @ LUM; grain = g - ndi.gaussian_filter(g, 2.); grain = np.roll(grain, 60, 0)
    for p, col, w in STRIPS:
        m = cover(lambda d: d.line([(x * Q, y * Q) for x, y in p], fill=255, width=round(2 * w * Q), joint='curve')); m = ndi.gaussian_filter(m, .6) * (YY < 670)
        e = ndi.distance_transform_edt(np.pad(town > .5, 1, mode='edge'))[1:-1, 1:-1]; t = np.array(col, float) * (1 + .10 * np.exp(-((e - 1.) / 1.2) ** 2) - .14 * np.exp(-((e - w * .85) / 1.) ** 2) * (w < 7))[..., None] + np.clip(grain, -5, 5)[..., None] * .5
        c[:] = c * (1 - m[..., None]) + t * m[..., None]
    box = (XX > 1343) & (XX < 1362.5) & (YY > 586) & (YY < 600); c[box] = (np.array(SLATE) * 1.12 * (1 - .10 * (XX > 1356)[..., None]) + grain[..., None] * .4)[box]
    # cowl vents: rounded grey-white head over a dark collar
    for x0, x1, y0, y1 in ((613.5, 635.5, 624, 640.5), (992, 1021, 627, 645)):
        m = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1); u = (XX - x0) / (x1 - x0); v = (YY - y0) / (y1 - y0)
        t = (178 - 62 * np.abs(u - .38) ** 1.3 * 1.5) * (1 - .55 * np.exp(-((v - .93) / .10) ** 2) - .35 * np.exp(-((v - .42) / .07) ** 2)); c[m] = (t[..., None] * [.985, 1., 1.01] + grain[..., None] * .2)[m]


def antenna(g):
    k = lambda p, w: g.line([(x * Q, y * Q) for x, y in p], fill=255, width=round(w * Q))
    k([(1407.6, 328), (1407.6, 400)], 1.7); k([(1407.8, 400), (1407.8, 454)], 2.6); k([(1394.5, 368.3), (1420.5, 368.3)], 1.2); k([(1383.5, 414.6), (1431.5, 414.6)], 1.4)
    k([(1387, 444.5), (1431, 444.5)], 1.); k([(1387, 449), (1431, 449)], .8)
    for x in (1387.5, 1396, 1405, 1414, 1422.5, 1430.5): k([(x, 444.5), (x, 455)], 1.1)
    k([(1445, 611.5), (1457, 611.5)], .9); k([(1445, 616), (1457, 616)], .7)
    for x in (1445.5, 1451, 1456.5): k([(x, 611.5), (x, 622)], 1.)
    k([(1366.5, 487), (1382, 487)], .9)
    for x in (1367, 1374.5): k([(x, 487), (x, 497)], 1.)


def build(m):
    a = m.astype(float); c = a[..., :3].copy(); al = a[..., 3]
    spill = (np.minimum(c[..., 0], c[..., 2]) - c[..., 1] > 22) | (c[..., 1] - np.maximum(c[..., 0], c[..., 2]) > 7); spill &= YY < 705
    town = np.maximum(polys([SKYLINE]), polys(VENTS))
    # building colours: nothing within 2 px of the old key edge survives
    bc = c.copy(); core = ndi.distance_transform_edt(np.pad(al >= 250, 1, mode='edge'))[1:-1, 1:-1] >= 2.6; low = YY > 700
    ok = (core & ~ndi.binary_dilation(spill) & (town > .99)) | low; nearest(bc, ok, ~ok); clean_static(bc)
    slate = (town > .5) & (ndi.distance_transform_edt(np.pad(town > .5, 1, mode='edge'))[1:-1, 1:-1] < 9) & (YY < 700); bc = neutral(bc, slate.astype(float)); roofs(bc, town)
    nz = ndi.gaussian_filter((polys([NET]) > .5).astype(float), .8) * (YY < 700); bc = bc * (1 - nz[..., None]) + np.where((al > 200)[..., None], c, bc) @ LUM[:, None] * [.97, 1., 1.03] * nz[..., None]
    # spars
    ys = [yard(a, p, q) for p, q in YARDS]; sp = polys(MASTS + TRUCKS + TOPS + ys + [SPRIT]); sc = c.copy()
    light = al >= 235; ok = light & ~spill; nearest(sc, ok, ~ok); sc = neutral(sc, np.ones((H, W)))
    pole = polys([[(400, 125), (412, 125), (412, 164.5), (398, 164.5)], [(727, 26), (742, 26), (742, 70.5), (727, 70.5)], [(1106, 80), (1119, 80), (1119, 121.5), (1106, 121.5)]]) > 0
    g = sc @ LUM; sc = np.where(pole[..., None], np.clip(g, 95, 205)[..., None] * np.array([1.0, .99, .955]), sc)
    # furled canvas and doublings: one linen tone; timber keeps its own chroma, evened along each mast
    rel = (sc[..., 0] - sc[..., 2]) / np.maximum(g, 30); yd = polys(ys) > .3; td = polys(TOPS) > .3; w = (np.clip((.62 - rel) / .15, 0, 1) * (yd | td))[..., None]; sc = sc * (1 - .8 * w) + g[..., None] * np.array([1.055, 1., .905]) * .8 * w
    for p, x0, pt in zip(MASTS, AXIS, PAINTED):
        mk = (polys([p]) > 0) & ~yd & ~td & ~pole & (YY < 653); rows = np.where(mk.any(1))[0]; ctr = np.array([XX[y][mk[y]].mean() for y in rows]).round().astype(int)
        ref = np.stack([sc[rows, ctr + k] for k in (-1, 0, 1)], 1).mean(1); ref = ndi.median_filter(ref, (21, 1)); rt = ref / np.maximum(ref @ LUM, 1)[:, None]
        for a0, a1 in pt: rt[(rows >= a0) & (rows < a1)] = [1.03, 1., .93]
        hw = np.array([mk[y].sum() / 2 for y in rows]); full = np.zeros((H, 3)); full[rows] = rt; lv = np.zeros(H); lv[rows] = ndi.gaussian_filter1d(ndi.median_filter(np.array([np.percentile(g[y][mk[y]], 66) for y in rows]), 25), 2); cx = np.zeros(H); cx[rows] = ctr; hh = np.ones(H); hh[rows] = hw
        u = np.clip((XX - cx[:, None]) / hh[:, None], -1.2, 1.2); body = lv[:, None] * (1.04 - .30 * np.clip(u, 0, None) ** 2 - .20 * np.clip(-u, 0, None) ** 2)
        lum = np.clip(g, body * .55, body * 1.18) * .55 + body * .45; sc[mk] = (lum[..., None] * full[:, None])[mk]
    shade = ndi.gaussian_filter(sc, (.5, .5, 0)); edge = ndi.distance_transform_edt(sp > .5) < 1.8; sc[edge] = shade[edge]
    # gaff: tapered spar in the tone of the boom
    gx = lambda t, w: (400 - 82 * t, 531 - 142 * t); d = np.array([-82, -142.]) / np.hypot(82, 142); nrm = np.array([-d[1], d[0]]); A, B = np.array([400, 531.]), np.array([318, 389.])
    gaff = polys([[tuple(A + nrm * 2.6), tuple(B + nrm * 1.5), tuple(B - nrm * 1.5), tuple(A - nrm * 2.6)]]); u = ((XX + .5 - A[0]) * nrm[0] + (YY + .5 - A[1]) * nrm[1]) / 2.6
    gc = np.array([196, 150, 88.]) * (1 - .38 * np.clip(u * np.sign(nrm[1]), -1, 1) ** 1 - .12)[..., None]
    # netting under the bowsprit
    net = polys([NET]) * (YY < 700); inner = net * (1 - town); na = np.clip(al / 255, 0, 1) * inner; nc = np.repeat((c @ LUM)[..., None], 3, 2) * [.98, .99, 1.02]; nc = np.minimum(nc, 120); na = np.minimum(np.maximum(na, .16 * inner), .85)
    # composite back to front
    out = np.zeros((H, W, 3)); oa = np.zeros((H, W))
    def over(col, cov):
        nonlocal out, oa
        n = cov + oa * (1 - cov); out = (col * cov[..., None] + out * (oa * (1 - cov))[..., None]) / np.maximum(n, 1e-6)[..., None]; oa = n
    mast = cover(antenna); over(np.array([112, 116, 120.]) * np.ones((H, W, 3)), mast * (1 - town)); over(bc, town)
    rope = lines(rig()); tone = np.array([47, 46, 48.]) * np.ones((H, W, 3))
    fade = np.where(YY < 700, 1 - ndi.uniform_filter1d(((YY > 648)).astype(float), 3, axis=0), 0)
    rim = (ndi.distance_transform_edt(np.pad(town > .5, 1, mode='edge'))[1:-1, 1:-1] < 8) & ((XX > 1360) & (YY < 600) | (XX < 280)); on = np.where(town > .98, np.where(((YY > 634) | (XX > 1194) & (YY > 621)) & (XX < 1290), fade, np.where(rim, 1., 0)), 1.); rope *= on
    over(gc, gaff); over(nc, na); over(tone, rope); over(sc, sp * np.where(town > .5, np.where(YY < 651, 1, 0), 1) * np.where((XX > 1440) & (town > .5), 0, 1))
    oa = np.where(YY > 700, al / 255, oa); out = np.where((YY > 700)[..., None], bc, out)
    r = np.dstack([out, oa * 255]); r[oa < .02] = 0; r[..., 3][oa > .98] = 255
    # bowsprit in front of buildings keeps master pixels; bright key specks inside the net go neutral
    s = (np.minimum(r[..., 0], r[..., 2]) - r[..., 1] > 18) & (YY < 705); r[s, :3] = (r[s, :3] @ LUM)[:, None] * [1.0, .99, .97]
    return r.round().clip(0, 255).astype(np.uint8)[:, ::-1]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    o = build(np.array(im)); Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))

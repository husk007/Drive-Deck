#!/usr/bin/env python3
"""Poznan Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front. Loggias and the arcades of the merchants' houses are sheltered: no snow and no wetness inside. There are no plants and no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_poznan_light import FOOTX, LAMPS, WIN, arch, openings
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(800., 5.2, 1100.)                             # hall 61 m high over 846 px stands about 79 m away
at = lambda ox, oy, pts, k=4: [(ox + x / k, oy + y / k) for x, y in pts]
# tiled slopes: outline, cover, shade
ROOFS = [([(0, 474), (64, 484), (148, 496), (187, 602), (184, 596), (0, 579)], .94, 0), ([(142, 491), (170, 494), (262, 512), (283, 540), (330, 612), (300, 609), (187, 602)], .94, 0), ([(255, 505), (350, 518), (383, 540), (447, 627), (442, 626), (331, 616)], .94, 0), ([(375, 518), (473, 531), (561, 634), (447, 624), (380, 545)], .94, 0), ([(526, 594), (560, 614), (603, 645), (603, 674), (556, 643)], .90, -.04),
         (at(1060, 520, [(20, 585), (290, 430), (410, 360), (560, 272), (655, 215), (660, 240), (640, 290), (540, 350), (540, 410), (490, 432), (20, 668)]), .92, -.03), (at(1060, 520, [(945, 288), (1000, 270), (1125, 215), (1125, 330), (1060, 352), (1000, 335)]), .92, 0), (at(1320, 440, [(0, 560), (100, 525), (105, 560), (85, 610), (20, 650), (0, 665)]), .92, 0),
         (at(1320, 440, [(345, 518), (628, 398), (640, 425), (605, 480), (588, 535), (560, 575), (512, 608), (478, 640), (450, 685), (440, 665), (395, 636), (358, 595), (345, 545)]), .92, 0), (at(1320, 440, [(925, 345), (1030, 312), (1085, 345), (1085, 625), (1035, 612), (985, 575), (968, 530), (985, 480), (945, 460), (915, 420), (908, 385)]), .92, -.03), (at(1320, 440, [(1200, 188), (1408, 58), (1408, 156), (1120, 268), (1090, 262)]), .92, 0)]
CHIM = [(250, 332, 20, 152), (585, 675, 48, 184), (1025, 1148, 85, 252)]; CHIMNEYS = [(a / 4, b / 4, 460 + c / 4, 460 + d / 4) for a, b, c, d in CHIM] + [(350, 380, 492, 532), (526, 551, 582, 612), (570, 590, 619, 646), (1161, 1190, 579, 614), (1296, 1310, 572, 592)]
# copper: domes of the turrets, caps of the tower, cap of the goat turret
DOMES = [([(616, 325), (616, 312), (628, 296), (646, 293), (666, 298), (675, 312), (675, 325), (662, 320), (628, 320)], .93), ([(990, 325), (990, 312), (1000, 298), (1020, 293), (1038, 297), (1051, 312), (1051, 325), (1036, 320), (1004, 320)], .93),
         (at(770, 20, [(300, 830), (320, 785), (355, 753), (500, 753), (535, 785), (556, 832), (505, 806), (350, 806)], 6), .93), (at(770, 20, [(182, 1255), (195, 1215), (230, 1183), (330, 1128), (530, 1128), (640, 1183), (672, 1215), (682, 1250), (575, 1198), (298, 1198)], 6), .93), (at(770, 20, [(325, 1530), (335, 1490), (375, 1464), (425, 1464), (462, 1495), (466, 1530), (430, 1520), (360, 1520)], 6), .93)]
C = lambda *p: at(590, 480, p); T = lambda *p: at(600, 250, p); R = lambda *p: at(1060, 520, p); Q = lambda *p: at(1320, 440, p); N = lambda *p: at(770, 20, p, 6)
LEDGES = [(C((20, 31), (1932, 31)), 3.0, .8), (C((22, 474), (1932, 474)), 2.8, .8), (C((14, 891), (1932, 891)), 2.8, .8), (C((318, 385), (1650, 385)), 1.7, .5), (C((330, 829), (1650, 829)), 1.7, .5), (C((28, 1309), (790, 1309)), 2.6, .7), (C((1178, 1309), (1928, 1309)), 2.6, .7),
          (T((300, 637), (800, 637)), 1.6, .5), (T((1092, 637), (1565, 637)), 1.6, .5), (T((300, 731), (812, 731)), 2.4, .7), (T((1085, 731), (1575, 731)), 2.4, .7), (T((795, 505), (1092, 505)), 3.0, .8), (T((852, 160), (1028, 160)), 2.6, .7), (T((872, 324), (1018, 324)), 1.4, .5),
          (T((40, 325), (105, 284), (250, 284), (292, 303), (325, 345)), 2.0, .6), (T((1542, 350), (1576, 304), (1622, 284), (1752, 284), (1828, 325)), 2.0, .6), (T((34, 664), (106, 621), (240, 621), (326, 676)), 2.4, .7), (T((1550, 676), (1642, 621), (1770, 621), (1836, 664)), 2.4, .7),
          (N((328, 678), (392, 627), (470, 627), (523, 672)), 1.8, .6), (N((238, 880), (350, 812), (505, 812), (617, 880)), 2.2, .7), (N((108, 1300), (298, 1202), (575, 1202), (752, 1300)), 2.4, .7), (N((28, 1850), (170, 1772), (288, 1738)), 2.2, .7), (N((505, 1732), (625, 1732), (838, 1835)), 2.2, .7), (N((148, 1560), (330, 1472), (345, 1472)), 1.2, .5), (N((500, 1472), (555, 1472), (722, 1560)), 1.2, .5),
          (R((525, 424), (1062, 424)), 2.6, .7), (R((638, 199), (936, 199)), 2.2, .6), (R((618, 741), (779, 741)), 2.2, .6), (R((833, 741), (993, 741)), 2.2, .6), (R((515, 1029), (1062, 1029)), 1.7, .5), (R((25, 1100), (510, 1030)), 1.3, .4), (R((490, 1318), (584, 1318)), 3.0, .8),
          (Q((18, 728), (472, 728)), 2.4, .7), (Q((98, 520), (354, 520)), 2.0, .6), (Q((62, 1061), (221, 1061)), 2.0, .6), (Q((262, 1061), (418, 1061)), 2.0, .6), (Q((478, 705), (1086, 705)), 2.6, .7), (Q((560, 489), (984, 489)), 2.2, .6), (Q((612, 367), (932, 367)), 2.0, .6), (Q((510, 1044), (671, 1044)), 2.0, .6), (Q((698, 1044), (860, 1044)), 2.0, .6), (Q((886, 1044), (1048, 1044)), 2.0, .6),
          (Q((1156, 720), (1333, 686)), 2.2, .6), (Q((1175, 390), (1326, 338)), 2.0, .6), (Q((1382, 672), (1408, 668)), 2.0, .6), (Q((28, 1350), (1085, 1350)), 1.6, .5), (Q((1090, 1326), (1408, 1306)), 1.8, .5), (Q((92, 1701), (232, 1701)), 1.6, .4), (Q((704, 1704), (862, 1704)), 1.6, .4)]
DORMERS = [[(3, 533), (30, 514), (54, 534)], [(95, 543), (122.5, 523.5), (144.5, 545)], [(221.5, 563.5), (248.5, 551), (266.5, 568.5)], [(329, 576), (352, 562), (369, 577.5)], [(441, 582), (462.5, 567.5), (476.5, 584)], [(488, 590), (506, 575), (520, 590.5)]]
TREADS = [C((790, 1485), (1178, 1485)), C((748, 1498), (1222, 1498)), C((722, 1521), (1248, 1521)), C((690, 1541), (1278, 1541)), C((660, 1560), (1316, 1560))]
# arcades of the merchants' houses: x0, x1, apex row, spring row, foot row
ARCADE = [(10, 79, 802, 829, 884), (102, 167, 803, 829, 881), (190, 243, 805, 829, 878), (265, 313, 805, 830, 877), (334, 376, 805, 829, 876), (395, 430, 806, 829, 875), (450, 485, 807, 830, 873), (504, 534, 807, 831, 871)]
PATHS = [([(836, 941), (836, 905), (835, 874)], 1.3), ([(0, 926), (420, 903), (836, 893), (1260, 899), (1672, 925)], 1.2), ([(380, 941), (640, 900), (800, 878)], .7)]


def shelter(): return np.maximum.reduce([arch(((x0 + x1) / 2, (x1 - x0) / 2, y0, ys, (x1 - x0) / 2, y1)) for x0, x1, y0, ys, y1 in ARCADE])


def slopes(c, plane):
    """Tiles inside every outline. Chimneys, dormers and flashings that cut into an outline stay bare."""
    warm = ndi.gaussian_filter(c[..., 0] - c[..., 2], .8); tile = ndi.binary_closing(np.pad(warm > 38, 6, mode='edge'), np.ones((5, 5)))[6:-6, 6:-6] * 1.
    red = ndi.gaussian_filter(c[..., 0] - c[..., 1], .8) > 24
    for i, (x0, x1, y0, y1) in enumerate(CHIMNEYS): tile *= ~((X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)) | (red if i < 7 else False)
    return [(np.clip(poly(p) * tile * plane, 0, 1), cov, sh) for p, cov, sh in ROOFS]


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om)
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (13, 24), 2301) + .5 * noise((H, W), (4, 7), 2302)
    for m, cov, sh in slopes(c, ob):
        m = ndi.gaussian_filter(m, .5); joint = ss(-9, -26, hp); bare = ss(1.0, 2.4, wind) * .5; A = merge(A, m * np.clip(cov - .11 * joint - bare * (.3 + .6 * joint), 0, 1), .93 + sh + .0028 * np.clip(hp, -18, 8) + .018 * wind)
    # silhouettes: ridges, gables, chimneys, crest of the attic, balls
    A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(solid, of), 3, 1) * ob, .4), 0, 1) * (Y < 700) * .95, .96 * one); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(solid, of), 2, 1) * om, .4), 0, 1) * (Y < 480) * (Y > 27) * .90, .96 * one)
    n = 0
    k = noise((H, W), (5, 3), 2303); green = ss(12, 2, c[..., 0] - c[..., 1])
    for p, cov in DOMES: x = [q[0] for q in p]; mid = (min(x) + max(x)) / 2; half = (max(x) - min(x)) / 2; A = merge(A, ndi.gaussian_filter(poly(p) * om * np.maximum(green, .4), .5) * np.clip(cov + .05 * k - .05 * ss(-4, -14, hp), 0, .97), .95 + .02 * k - .09 * ss(-.2, 1, (X - mid) / half) + .002 * np.clip(hp, -14, 6))
    for group, t, u in ((DORMERS, 2.2, .7), (TREADS, 1.8, 1.0)):
        for p in group: n += 1; a, s = ledge(p, t, u, 2310 + n); A = merge(A, a * .95 * np.maximum(ndi.grey_dilation(solid, (3, 1)), 0), s)
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2310 + n); A = merge(A, a * np.maximum(ndi.grey_dilation(solid, (3, 1)), 0) * .96, s)
    for name, x0, y0, x1, y1, _ in WIN:
        if name.startswith('hall') or 'low' in name and name[0] == 'h': continue
        n += 1; wide = 5 if name[0] in 'gijk' and 'attic' not in name else 3 if 'dormer' not in name else 1; drop = {'a': 5.6, 'b': 4.2, 'c': 3.6, 'd': 2.8, 'e': 1.4, 'g': 2.2, 'i': 1.6, 'j': 1.4, 'k': 3.6}.get(name[0], 1) if 'dormer' not in name else 1.2
        if name[0] in 'fh': continue
        a, s = ledge([(x0 - wide, y1 + drop), (x1 + wide, y1 + drop)], 1.8, .5, 2310 + n); A = merge(A, a * .94, s)
    inside, portal = openings(c); keep = 1 - np.maximum.reduce([inside, portal * (Y < 850), shelter() * ob]); return A[0] * (1 - glass) * (1 - of) * keep, A[1]


def front(rd):
    near = rd('terrain_near'); base = rd('base_reference'); lu = base[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOTX); depth = ss(872, 905, Y); rel = G.relief(2400, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (1., .85, .8))]); prints = ss(-.2, 1., G.field(.7, 2403) + .5 * G.field(1.4, 2404)); thin = ss(.7, 2.1, G.field(5., 2405) + .7 * G.field(1.7, 2406)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 4, Y - foot + 1.2 * noise((H, W), (1, 9), 2407)); cover = cover * np.where(X < 560, .45 + .55 * edge, .70 + .30 * edge)
    A = merge(A, tn * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    for i, (_, x, y0, _, a, _) in enumerate(LAMPS[:-1]):      # hoods of the lanterns
        b, s = ledge([(x - a - 2.2, y0 - 1.4), (x - 1.4, y0 - 6.2), (x + 1.4, y0 - 6.2), (x + a + 2.2, y0 - 1.4)], 1.7, .6, 2420 + i); A = merge(A, b * .95 * ndi.grey_dilation((rd('occlusion_front')[..., 3] / 255.) * (1 - tn), (5, 3)), s)
    for i, (x, y, h) in enumerate(((216, 885.5, 7), (555, 880.6, 7), (1260, 875, 7), (1577.5, 883, 9))): b, s = ledge([(x - h, y), (x + h, y)], 1.8, .7, 2430 + i); A = merge(A, b * .95, s)
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'gilding': ((230, 180, 40), .35), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tn = rd('terrain_near')[..., 3] / 255.; inside, portal = openings(c); dry = np.maximum.reduce([rd('windows_mask')[..., 3] / 255., rd('lamps_mask')[..., 3] / 255., inside * om, portal * om, shelter() * ob])
    soft = lambda m: ndi.gaussian_filter(m * 1., .6); d = ndi.gaussian_filter(c[..., 0] - c[..., 1], 1.); copper = om * (d < 6) * (Y > 58) * ((Y < 322) & (abs(X - 842) < 62) | (Y < 327) & (Y > 288) & ((abs(X - 646) < 33) | (abs(X - 1020) < 33))); copper = ndi.binary_closing(copper > .5, np.ones((5, 5))) & ~((X > 815) & (X < 857) & (Y > 289))
    gold = om * ((np.hypot(X - 646, Y - 283) < 7) | (np.hypot(X - 1020, Y - 283) < 7) | (np.hypot(X - 840, Y - 57) < 6))
    M = dict(plaster=ob, stone=om, roof_tile=np.maximum.reduce([v[0] for v in slopes(c, ob)]), roof_sheet=soft(copper) * om, gilding=gold, metal=of * (1 - tn), paving=tn); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; ins = openings(rd('base_reference')[..., :3])[0] > .9
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_inside_loggias_px': int(((sb[..., 3] > 25) & ins).sum()), 'wetness_inside_loggias_px': int(((w[..., 3] > 25) & ins).sum())}}))

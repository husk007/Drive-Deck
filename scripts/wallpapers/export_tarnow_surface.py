#!/usr/bin/env python3
"""Tarnow Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
Snow lies on roofs, attic scrolls and finials, cornices, sills, benches, planters, boughs and paving; trodden paths show the stone. Panes and walls stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tarnow_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_tarnow_light import ML, MR, T
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(792., 1.65, 1130.); g = ndi.gaussian_filter; one = np.ones((H, W)); D = lambda *p: [(x / 2, y / 2) for x, y in p]
CONE = D((1556, 206), (1600, 300), (1618, 338), (1552, 326), (1494, 336), (1520, 280))
EAVES = D((1430, 348), (1494, 334), (1552, 324), (1614, 338), (1672, 362), (1650, 366), (1552, 336), (1440, 356))
CHIMNEYS = [(1229, 588, 1253, 621), (1320, 570, 1338, 598), (1404, 557, 1420, 581), (327, 599, 340, 616), (364, 603, 382, 620), (475, 590, 492, 607), (1486, 583, 1512, 612), (1587, 573, 1612, 603), (0, 518, 7, 546), (14, 530, 44, 556), (66, 544, 94, 574), (95, 551, 124, 574), (171, 572, 199, 596)]
ROOFS = [D((2366, 1196), (2440, 1174), (2380, 1296), (2366, 1270)), D((583, 1212), (850, 1238), (906, 1276), (888, 1284), (720, 1268), (583, 1252)), D((845, 1172), (1060, 1206), (1060, 1300), (912, 1288)), D((2378, 1322), (2458, 1190), (3000, 1096), (2902, 1282), (2700, 1300)), [(-3, 500), (293, 615), (293, 634), (-3, 584)], MR((1366, 600, 1531, 687))]
# top edges of cornices, sills and copings, twice the frame size, with the depth of the snow in frame pixels
LEDGES = [(((1040, 1256), (1240, 1228), (1394, 1200)), 1.8), (((1622, 1152), (1800, 1122), (1949, 1094)), 1.9), (((1949, 1094), (2120, 1144), (2316, 1206)), 1.9), (((1040, 1079), (1240, 1036), (1396, 990)), 1.5), (((1390, 942), (1470, 918), (1552, 894)), 1.8), (((1552, 894), (1630, 916)), 1.6), (((1640, 902), (1800, 862), (1949, 812)), 1.5), (((1949, 812), (2120, 890), (2318, 984)), 1.6),
          (((1092, 1320), (1152, 1315)), 1.6), (((1214, 1307), (1278, 1302)), 1.6), (((1356, 1288), (1394, 1284)), 1.6), (((1098, 1431), (1146, 1428)), 1.4), (((1216, 1429), (1272, 1426)), 1.4), (((1358, 1423), (1394, 1420)), 1.4), (((1098, 1626), (1140, 1624)), 1.2), (((1218, 1628), (1266, 1626)), 1.2), (((1366, 1632), (1394, 1630)), 1.2),
          (((2038, 1240), (2120, 1254)), 1.7), (((2048, 1418), (2110, 1424)), 1.5), (((2198, 1278), (2264, 1290)), 1.6), (((2208, 1434), (2258, 1440)), 1.4), (((2054, 1657), (2106, 1656)), 1.3), (((2214, 1649), (2254, 1648)), 1.3), (((1426, 1076), (1518, 1060)), 1.3), (((1436, 388), (1552, 382), (1686, 440)), 1.2),
          (((583, 1256), (740, 1268), (902, 1286)), 1.6), (((583, 1517), (893, 1519)), 1.4), (((618, 1303), (708, 1308)), 1.2), (((730, 1312), (786, 1318)), 1.2), (((804, 1318), (884, 1326)), 1.2), (((616, 1405), (708, 1408)), 1.2), (((726, 1412), (786, 1414)), 1.2), (((800, 1414), (884, 1420)), 1.2), (((915, 1382), (964, 1384)), 1.2), (((980, 1385), (1028, 1387)), 1.2), (((915, 1476), (962, 1476)), 1.2), (((978, 1476), (1026, 1478)), 1.2),
          (((2374, 1332), (2620, 1312), (2898, 1284)), 1.5), (((2374, 1504), (2900, 1498)), 1.4), (((2376, 1429), (2432, 1428)), 1.4), (((2462, 1426), (2520, 1424)), 1.4), (((2532, 1422), (2592, 1421)), 1.4), (((2622, 1424), (2656, 1403), (2690, 1422)), 1.4), (((2708, 1416), (2776, 1414)), 1.4), (((2800, 1412), (2868, 1410)), 1.4)]
for _x0, _x1, _y in ((2384, 2424, 1406), (2472, 2512, 1402), (2544, 2586, 1398), (2632, 2678, 1395), (2720, 2766, 1389), (2810, 2860, 1385)): LEDGES.append((((_x0, _y), (_x1, _y - 1)), 1.2))
OWN = [(ML(q)[:2], t) for q, t in (((0, 588, 118, 588), 0), ((8, 716, 30, 716), 1.3), ((44, 719, 64, 719), 1.3), ((75, 722.5, 95, 722.5), 1.3), ((128, 726, 147, 726), 1.3), ((172, 729.5, 190, 729.5), 1.3), ((217, 734, 235, 734), 1.3), ((257, 737.5, 274, 737.5), 1.3), ((0, 744, 292, 744), 1.4))] + [(MR(q)[:2], t) for q, t in (((1386, 753, 1411, 753), 1.4), ((1439, 752, 1465, 752), 1.4), ((1491, 751.5, 1517, 751.5), 1.4), ((1384, 713, 1413, 713), 1.4), ((1437, 712, 1467, 712), 1.4), ((1489, 711, 1519, 711), 1.4), ((1366, 765, 1531, 764), 1.4), ((1366, 687, 1531, 685), 1.6))]


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9811) + .5 * noise((H, W), (2, 5), 9812); val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind; q = np.clip(.95 - .20 * ss(1.0, 2.2, wind) - .16 * ss(-6, -24, hp), 0, 1); sky = ndi.distance_transform_edt(ob + om > .5)
    chim = np.maximum.reduce([poly([(a, b), (c1, b), (c1, d), (a, d)]) for a, b, c1, d in CHIMNEYS]) > .5      # light chimneys stand out of the snow
    left = (X < 293) * ss(1, -1, Y - np.interp(X, [0, 113, 114, 293], [589, 606, 608, 638])); A = merge(A, left * ob * (1 - .92 * g(chim * 1., .5)) * q, val)
    for i, p in enumerate(ROOFS):
        if i == 4: continue
        A = merge(A, poly(p) * ob * (1 - .92 * g(chim * 1., .5)) * q, val)
    streak = noise((H, W), (7, 1.6), 9813); A = merge(A, poly(CONE) * om * np.clip(.62 - .34 * ss(.2, 1.5, streak), 0, 1), val); A = merge(A, poly(EAVES) * om * .9, val); r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 520) * (Y > 92); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(g(rim(ob, 2), .5), 0, 1) * ob * (Y < 660) * .75, .95 * one); lip = ndi.grey_dilation(om + ob, (5, 1)).clip(0, 1); n = 0
    for p, t in [(D(*p), t) for p, t in LEDGES] + OWN:
        n += 1
        if t: a, s = ledge([(float(x), float(y)) for x, y in p], t, .6, 9900 + n); A = merge(A, a * lip * .95, s)
    lan = ndi.grey_opening(rim((ex['lamp'] > .4) * 1., 2, 1), (1, 2)); A = merge(A, g(lan, .4) * .9, .97 * one); foot = np.clip(om + ob, 0, 1) * ss(3., .6, R.foot - Y + 1.2 * noise((H, W), (1, 5), 9814)); A = merge(A, foot * .8, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; st = np.maximum(ex['street'] * 1., 0) * of; hp = lu - g(lu, (1.6, 5)); depth = ss(832, 880, Y); rel = G.relief(9850, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(0, 846), (260, 842), (420, 872), (640, 896), (960, 890), (1180, 872), (1400, 860), (1672, 858)], .55, .85), ([(400, 866), (330, 890), (180, 941)], .5, .9), ([(1240, 850), (1210, 880), (1080, 941)], .5, .8), ([(420, 941), (760, 912), (1100, 906), (1400, 900), (1672, 916)], .5, .7))])
    prints = ss(-.2, 1., G.field(.55, 9853) + .5 * G.field(1.2, 9854)); thin = ss(.7, 2.0, G.field(4., 9855) + .7 * G.field(1.4, 9856)); joint = ss(-3, -13, hp) * depth; cover = .97 - walk * (.18 + .42 * prints) - thin * (.18 + .28 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    tops = poly(D((1249, 1696), (1290, 1693), (1463, 1713), (1463, 1719), (1340, 1707), (1252, 1702))) + poly(D((1528, 1726), (1560, 1722), (1614, 1727), (1610, 1735), (1540, 1732))) + poly(D((1352, 1668), (1393, 1664), (1550, 1675), (1622, 1666), (1656, 1675), (1550, 1688), (1350, 1679))) + poly(D((1232, 1672), (1300, 1665), (1392, 1667), (1348, 1677), (1240, 1678))); A = merge(A, np.clip(tops, 0, 1) * of * (1 - ex['pot']) * .95, .97 * one); n = 0
    A = merge(A, ex['soil'] * .97, .96 * one); tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255. * ss(.5, 3., (Y - 0) * 0 + 2.)), A[1]); A = merge(A, boughs(tw, 9851)[0] * .85, .95 * one)
    for k in R.POTS: x, y, s = R.POTS[k]; n += 1; a, v = ledge([(x - 32.5 * s, y - 30.6 * s), (x - 16 * s, y - 28.4 * s), (x, y - 27.6 * s), (x + 16 * s, y - 28.4 * s), (x + 32.5 * s, y - 30.6 * s)], 2.0 * s, .5, 9860 + n); A = merge(A, a * of * .95, v); lean = ex['pot'] * ss(y - 13 * s, y - 2 * s, Y) * (np.abs(X - x) < 56 * s) * (.55 + .2 * noise((H, W), (1.5, 5), 9870)); A = merge(A, np.clip(lean, 0, .8), .92 * one)
    a, v = ledge(D((2502, 1666), (2516, 1660), (2528, 1666)), 1.4, .5, 9880); A = merge(A, a * of * .95, v); return A[0], A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'stone': ((160, 160, 160), .70), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; tile = np.maximum.reduce([poly(p) for p in ROOFS]) * ob; tile = np.where(X < 293, ob * (Y < np.interp(X, [0, 113, 114, 293], [589, 606, 608, 638])), tile); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', ob), ('plaster', om), ('roof_tile', tile), ('metal', om * np.maximum(poly(CONE), ex['lamp'])), ('paving', (of > 0) * of), ('stone', np.maximum(ex['pot'], (ex['bench'] | ex['step']) * 1.) * of), ('grass', ex['soil'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['plaster'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/tarnow-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

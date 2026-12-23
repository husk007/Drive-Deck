#!/usr/bin/env python3
"""SURFACE of the Zyrardow church: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, BASE main, snow_cover_back, BASE front, ground_winter, snow_cover_front.
The rear yard belongs to both snow layers, because ground_winter repaints it. The fountain is dry in BASE, so there is no water.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_kosciol_base_depth import OBJECTS
from export_kosciol_seasons import HEDGES
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, raise_up, rim

G = Ground(819.2, 1.35, 1000., 836.)                     # the model of lighting.json
EAVE = [(0, 704), (170, 704), (198, 705), (215, 708), (262, 718), (325, 732.5), (343, 737)], [(1328, 737), (1350, 732), (1410, 718), (1455, 707), (1500, 704), (1672, 704)]
HIP = [(124, 669), (182, 698), (200, 706)], [(1470, 706), (1492, 698), (1548, 669)]                    # where the front slope of each roof meets the side slope
# raised beds: outline, brick faces seen by the viewer, top edge of the front rim
BEDS = [[(96.5, 920), (96.5, 889), (100, 884), (118, 880), (150, 876), (180, 871.5), (205, 867.5), (235, 864.5), (262, 862), (300, 858), (380, 857), (390, 852.5), (418, 847.5), (592, 847.5), (595.5, 850), (595.5, 861), (575, 868.5), (468.5, 868.5), (468.5, 893), (440, 906), (414, 920)],
        [(1575, 920), (1575, 889), (1568, 883.5), (1550, 880), (1520, 877), (1495, 872), (1478, 868), (1462, 865.5), (1440, 863), (1400, 859), (1380, 857.5), (1292, 857), (1280, 852), (1255, 847.5), (1083, 847.5), (1080.5, 850), (1080.5, 861), (1107, 868.5), (1205.5, 868.5), (1205.5, 893), (1235, 906), (1262, 920)]]
FACES = [[(96, 890), (392, 890), (427, 882), (469, 869), (469, 893), (440, 906), (414, 921), (96, 921)], [(468, 857.5), (568, 857), (594, 851.5), (596, 861), (575, 869), (468, 869)], [(1205, 869), (1250, 882), (1282, 890), (1576, 890), (1576, 921), (1262, 921), (1235, 906), (1205, 893)], [(1080, 851.5), (1107, 857.5), (1206, 857.5), (1206, 869), (1107, 869), (1080, 861)]]
RIMS = [([(97, 889.6), (392, 889.6), (427, 881.4), (468, 868)], 3.4, 1.4), ([(1206, 868), (1250, 881.4), (1282, 889.6), (1574, 889.6)], 3.4, 1.4), ([(384, 856.6), (568, 856.6), (594, 851)], 1.9, .9), ([(1082, 851), (1107, 856.6), (1290, 856.6)], 1.9, .9)]
STAIR = [(686, 801), (1006, 801), (1046, 817), (1075, 829), (1078, 836), (597, 836), (600, 829), (632, 817), (668, 802)]
# ledges of the church: top edge, depth of snow in px, px painted below the edge
LEDGES = [([(x0, y), (x1, y)], 1.8, u) for x0, x1, y, u in [(692, 707, 631, 7), (763, 778, 631, 7), (900.5, 914.5, 631, 7), (971, 985, 631, 7), (690, 705, 712, 7), (763, 778, 712, 7), (901, 915.5, 712, 7), (972.5, 987.5, 712, 7), (687, 705, 780, 4), (761.5, 778.5, 780, 4), (900, 917, 780, 4), (974, 990, 780, 4), (621.5, 633, 652, 5), (621, 632.5, 699, 5), (1043, 1054.5, 652, 5), (1043.5, 1056, 699, 5)]] + \
         [([(x0, y), (x1, y)], 1.6, u) for x0, x1, y, u in [(707, 763, 644, .8), (778, 785, 644, .8), (870, 881, 641.5, .8), (894, 901, 641.5, .8), (915, 970, 644, .8), (718, 754.5, 638, 3), (924, 959, 638, 3), (642, 671.5, 738.5, 3), (1004, 1034, 738.5, 3), (780, 901, 461.4, 1), (727, 751, 462, 1.4), (927, 951.5, 462, 1.4), (712, 763, 481.5, 2.2), (914, 967.5, 481.5, 2.2), (782.5, 794.5, 672.5, 1), (883, 897, 672.5, 1), (782, 796, 714, 1), (881, 897, 714, 1), (603, 632, 784, 1), (632, 688, 784, 1), (989, 1044, 784, 1), (1044, 1074, 784, 1), (264, 278, 819.5, 1), (293, 305, 819.8, 1), (1367, 1379, 819.8, 1), (1393, 1407, 819.5, 1)]] + \
         [(p, 1.5, .8) for p in ([(703, 375), (720, 367.6), (758, 367.6), (781, 376)], [(895, 376), (918, 367.6), (957, 367.6), (975, 375)], [(708, 354), (717, 349.5)], [(762, 349.5), (774, 354)], [(904, 354), (914, 351)], [(960, 349.5), (969, 354)])] + \
         [(p, 2., 1.2) for p in ([(4, 814.5), (15, 811), (28, 814.5)], [(58, 815), (63, 812), (68, 812), (74, 815)], [(92, 813), (102, 810.6), (110, 813)], [(133, 814.4), (138, 812.4), (143, 814.4)], [(156, 811.6), (166, 808.8), (177, 811.6)], [(1494, 811.6), (1505, 808.8), (1515, 811.6)], [(1529, 814), (1535, 812), (1541, 814)], [(1560, 814), (1570, 809.8), (1582, 814)], [(1600, 815), (1610, 812.4), (1621, 815)], [(1644, 815), (1657, 811), (1669, 815)])]
FRONT = [([(760, 804), (772, 803), (902, 803), (913, 804)], 3.2, 1.6), ([(800, 754), (806, 752.6), (868, 752.6), (873.5, 754)], 2.4, 1.2), ([(200.5, 892.5), (209, 892.2)], 2.6, .8), ([(252.5, 891.6), (261.5, 890.6)], 2.6, .8), ([(1412, 891), (1420.5, 891.6)], 2.6, .8), ([(1463.5, 892.2), (1473, 892.6)], 2.6, .8),
         ([(482.5, 858), (485.5, 858)], 1.4, .5), ([(505, 858), (507.6, 858)], 1.4, .5), ([(1165.4, 858), (1168, 858)], 1.4, .5), ([(1187, 858), (1190, 858)], 1.4, .5),
         ([(65.5, 873), (78, 868.6), (84, 866.4), (91, 868.6), (102, 872.6)], 3.4, 3.4), ([(1571.5, 872.6), (1582, 868.6), (1588.5, 866.4), (1596, 868.6), (1606, 873)], 3.4, 3.4), ([(592.4, 840.4), (596.5, 837), (603, 837), (605.6, 840.4)], 1.8, 1.6), ([(1067.4, 840), (1070.5, 836.4), (1077.5, 836.4), (1081.6, 840)], 1.8, 1.6)]
COLLARS = (np.minimum(np.abs(X - 234), np.abs(X - 1441)) < 17) * (Y > 640) * (Y < 672)       # collars of the front lamps, partly in BASE main; not ledges
PATHS = [[(330, 941), (500, 905), (596, 868), (700, 846), (790, 838)], [(1350, 941), (1180, 905), (1082, 868), (975, 846), (885, 838)], [(0, 884), (150, 862), (340, 849), (600, 842.5), (1075, 842.5), (1340, 849.5), (1530, 864), (1672, 886)]]


def roofs(om, of, base):
    """Sheet roofs of both side houses: everything of BASE main above the eaves that is not a brick chimney."""
    brick = ndi.binary_opening((base[..., 0] - base[..., 2]) > 30, np.ones((3, 3))); o = np.zeros((H, W)); side = np.zeros((H, W))
    for e, h, z in zip(EAVE, HIP, (X < 345, X > 1327)):
        o = np.maximum(o, om * z * (Y > 667) * np.clip(np.interp(X, *zip(*e)) - Y + .5, 0, 1)); hx = np.interp(Y, [p[1] for p in sorted(h, key=lambda q: q[1])], [p[0] for p in sorted(h, key=lambda q: q[1])]); side = np.maximum(side, z * (ss(-2, 2, X - hx) if e is EAVE[0] else ss(2, -2, X - hx)))
    chim = ndi.binary_dilation(brick, np.ones((7, 5)), 1) * (o > 0) * (Y < 716); return o * (1 - chim), side, chim


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tb = rd('trunks_back')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(tb, 2, 3), .4), 0, 1) * .85 * (1 - om), np.full((H, W), .93)); A = merge(A, np.clip(1.2 * ndi.gaussian_filter(rim(tb, 1, 1), .4), 0, 1) * .34 * (1 - om), np.full((H, W), .93)); A = merge(A, *yard(ob, lu)); A = A[0] * (1 - om), A[1]
    # silhouettes: stepped gables, pinnacles, chimneys, fence posts; spires are too steep to hold more than a trace
    r = np.clip(1.25 * ndi.gaussian_filter(rim(np.maximum(om, of), 3, 3) * (om > .02) * (1 - of) * (1 - COLLARS), .4), 0, 1) * np.where(Y < 228, .30, .96); A = merge(A, r, np.full((H, W), .94))
    rf, side, chim = roofs(om, of, base); hp = lu - ndi.gaussian_filter(lu, (3, 5)); up = raise_up(rf, np.where(Y < 740, 2., 0.) * 1.) * (Y < 740); A = merge(A, np.maximum(rf, up) * .96, .96 - .13 * side + .004 * np.clip(hp, -14, 8) + .02 * noise((H, W), (4, 14), 1301))
    # steps: treads keep the cover, risers only a dusting; trodden towards the three doors
    st = poly(STAIR) * om * (1 - ss(26, 40, ndi.gaussian_filter(base[..., 0] - base[..., 2], .8))); v = ndi.gaussian_filter(lu, (.4, 3)); tread = ss(-5, 5, v - ndi.gaussian_filter1d(v, 2.2, axis=0)); lane = np.maximum.reduce([np.exp(-(((X - np.interp(Y, [801, 836], [a, b])) / np.interp(Y, [801, 836], [14, 26])) ** 2)) for a, b in ((735, 700), (838, 838), (943, 975))]); pr = ss(-.4, 1., noise((H, W), (1.2, 3), 1302))
    A = merge(A, st * (.42 + .54 * tread) * (1 - lane * (.22 + .34 * pr)), .84 + .12 * tread - .06 * lane)
    for i, (p, t, u) in enumerate(LEDGES): q, s = ledge(p, t, u, 1310 + i); A = merge(A, q * np.maximum(ndi.grey_dilation(om, (5, 3)), 0), s)
    return A[0] * (1 - of), A[1]


def yard(m, lu):
    """Rear lawn under snow and a loose cap on the clipped hedge."""
    lawn = m * ss(820.5, 823, Y); n = noise((H, W), 1.1, 1390); top = ss(812, 803, Y); return np.maximum(lawn * .95, m * (1 - lawn) * ss(.9 - 1.5 * top, 1.7 - 1.5 * top, n) * .9), .90 + .04 * n


def beds(tn): return np.maximum(*(poly(p) for p in BEDS)) * tn, np.maximum.reduce([poly(p) for p in FACES]) * tn


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; tn = rd('terrain_near')[..., 3] / 255.; ob = rd('occlusion_back')[..., 3] / 255.; gr = rd('ground_winter'); gw = gr[..., 3] / 255.; bed, face = beds(tn); obj = of * (1 - tn); plant = gw * (Y > 768) * (1 - ob)
    A = np.zeros((H, W)), np.ones((H, W)); A = merge(A, *yard(np.minimum(ob, gw), lu))
    rel = G.relief(1340, ((3.2, .055), (1.1, .035), (.42, .020))); prints = ss(-.2, 1.0, G.field(.5, 1343) + .5 * G.field(1.1, 1344)); walk = np.maximum.reduce([G.track(p, .9) for p in PATHS]); hp = lu - ndi.gaussian_filter(lu, (2.5, 6)); pave = tn * (1 - bed); shadow = np.clip(ndi.shift(obj, (2, 5), order=1) - obj, 0, 1)
    a = pave * (1 - walk * (.20 + .38 * prints)) * .985; s = .915 + .12 * rel - walk * (.05 + .10 * prints) + .0035 * np.clip(hp, -16, 8) - .14 * ndi.gaussian_filter(shadow, 1.6); A = merge(A, a, s)
    lump = noise((H, W), (1.6, 6), 1345); A = merge(A, bed * (1 - face) * .985, .93 + .035 * lump - .10 * ss(.2, .9, ndi.gaussian_filter(ndi.shift(plant, (0, 7), order=1), 3)))
    for i, (p, t, u) in enumerate(RIMS): q, sh = ledge(p, t, u, 1350 + i); A = merge(A, q * np.maximum(ndi.grey_dilation(tn, (7, 1)), 0) * (1 - obj), sh)
    A = A[0] * (1 - plant), A[1]
    # winter plants: snow on what faces up, thickest on top of the hedge
    c, sh = clumps(np.dstack([gr[..., :3], plant * 255]), .55, 1.25, 3.2); A = merge(A, np.clip(1.25 * ndi.gaussian_filter(c, .7), 0, 1) * .82, sh); A = merge(A, np.clip(1.25 * ndi.gaussian_filter(rim(plant, 2, 3), .45), 0, 1) * .85, .95 + .03 * lump)
    for i, (p, h0, h1) in enumerate(HEDGES): x0, x1 = p[0][0], p[-1][0]; A = merge(A, *[v * q for v, q in zip(ledge([(x, y - .80 * (h0 + (h1 - h0) * (x - x0) / (x1 - x0))) for x, y in p], .085 * h0, .11 * h0, 1380 + i), (.95 * plant ** .5 * (1 - obj), 1))])
    F = np.zeros((H, W)), np.ones((H, W)); lamp = np.maximum.reduce([poly(OBJECTS[k], 2) for k in OBJECTS if k.startswith('lamp')]); F = merge(F, np.clip(1.25 * ndi.gaussian_filter(ndi.grey_opening(rim(obj, 2, 3), (1, 3)), .4), 0, 1) * np.where(lamp > .5, .80, .95) * (1 - (poly(OBJECTS['fountain'], 2) > .5) * (Y > 855)), np.full((H, W), .95))
    # fountain: flat stone rings seen from slightly above, kept behind the central column
    def disc(cx, cy, a_, b): return np.clip((1 - np.hypot((X + .5 - cx) / a_, (Y + .5 - cy) / b)) * b + .5, 0, 1)
    col = poly([(797, 836), (872, 836), (872, 850), (870, 858), (877.5, 866), (878.5, 880), (793.5, 880), (794, 868), (801, 858), (799, 850)]); w = noise((1, W), 10, 1360)
    ring = disc(837.5, 871.4 + .3 * w, 222.6, 12.6) * (1 - disc(838, 872.2, 188, 6.9)) * (1 - col); front_lip = disc(837.5, 871.4, 222.6, 12.6) * ss(878, 884, Y); F = merge(F, ring * .97, .96 - .20 * front_lip + .015 * lump)
    step = disc(838, 896.6, 242, 18.4) * (1 - disc(837.5, 896.4, 222.5, 15.4)) * (Y > 893) * (1 - (Y < 897) * (np.abs(X - 838) < 221)); F = merge(F, step * .96, .93 + .02 * lump)
    for i, (p, t, u) in enumerate(FRONT): F = merge(F, *ledge(p, t, u, 1370 + i))
    return merge(A, *F)


TYPES = {'paving': ((0, 120, 255), 1.0), 'brick': ((200, 90, 60), .42), 'stone': ((90, 160, 220), .60), 'soil': ((120, 70, 40), .90), 'turf': ((60, 170, 60), .55), 'copper': ((70, 190, 160), .75), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55), 'wood': ((160, 110, 60), .25)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.6); ch = c.max(2) - c.min(2); ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tn = rd('terrain_near')[..., 3] / 255.; bed, face = beds(tn); glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.
    red = ndi.gaussian_filter(((ndi.median_filter(rb, 5) > 18) & (ndi.median_filter(c[..., 0] / np.maximum(c[..., 2], 1), 5) > 1.5)).astype(float), .7); lamp = np.maximum.reduce([poly(OBJECTS[k], 2) for k in OBJECTS if k.startswith('lamp')]) * of * (1 - tn)
    tympana = np.maximum.reduce([poly(p) for p in ([(708, 741), (712, 722), (735, 700), (758, 722), (762, 741)], [(796, 720), (800, 690), (838, 656), (878, 690), (882, 720)], [(916, 741), (920, 722), (943, 700), (966, 722), (970, 741)])]); rims = np.maximum(face, (ndi.median_filter(rb, 3) > 40) * bed)      # shaded stone of the portals is as warm as brick; soil is not
    M = {'stone': al.copy(), 'brick': np.maximum(red * om * (1 - tympana), bed * rims), 'metal': np.maximum(ndi.gaussian_filter(((lu < 74) & (ch < 26)).astype(float), .5) * om * ((Y > 700) | (Y < 235)) * ((X < 604) | (X > 1074) | (Y < 235)), lamp * (1 - ss(88, 104, ndi.gaussian_filter(lu, 1.5)) * (Y > 855)))}
    M['roof_sheet'] = roofs(om, of, base)[0]; M['copper'] = om * (Y < 232) * ss(-2, 6, ndi.gaussian_filter(c[..., 1] - c[..., 0], 1.2)); M['soil'] = bed * (1 - rims); M['paving'] = tn * (1 - bed); M['turf'] = ob
    M['wood'] = om * np.maximum.reduce([poly(p) for p in ([(719, 741), (751, 741), (751, 800), (719, 800)], [(926.5, 741), (959, 741), (959, 800), (926.5, 800)], [(810, 720), (868, 720), (868, 800), (810, 800)])]); o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('stone', 'brick', 'metal', 'roof_sheet', 'copper', 'wood', 'soil', 'paving', 'turf'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)

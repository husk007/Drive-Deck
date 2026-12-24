#!/usr/bin/env python3
"""Lublin Krakowska Gate SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front (planters), crowns_<season>_front, ground_<season>, snow_cover_front. Panes, the door, the passage and the lantern openings stay dry and free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_lublin_light import ARCH, ARCHED, FOOTX, LANTERN, TOWER, UPPER, area
from export_lublin_plants import PLANTERS, planter, shape
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, rim

G = Ground(825., 2.0, 1400.)
EAVE_R = ([746, 940, 1080, 1220, 1330, 1470, 1500, 1540, 1590], [661, 643.5, 633, 618.5, 610, 599.5, 606.5, 616, 628])      # lower edge of the tiles, above the gutter
EAVE_L = ([0, 100, 200, 300, 400], [507.5, 512.5, 518.5, 525.5, 531.5])
TOWER_ROOFS = [[(424, 307), (457, 294.5), (504, 315), (499, 317.5), (424, 308.5)], [(559, 322), (587, 315), (638, 337), (560, 325.5)], [(372, 428), (429, 366.5), (497, 374.5), (497, 385.5), (422, 377), (374, 430)], [(561, 384.5), (632, 393), (643, 408), (561, 396.5)], [(376, 357), (424, 307), (424, 309.5), (378, 359)]]
DOME = [(427, 220), (430, 214), (443, 202), (446, 196), (458, 190), (471, 184), (500, 182), (533, 185), (545, 190), (556, 198), (568, 207), (575, 216), (577, 223), (560, 214.5), (496, 204), (432, 215)]
CUPOLA = [(476, 124), (478, 116), (484, 108), (493, 104), (504, 101), (514, 104), (523, 110), (529, 119), (529, 127), (520, 121), (500, 119), (484, 121)]
DORMERS = [[(1326, 565), (1349, 541), (1396, 564), (1391, 569), (1349, 544.5), (1327, 569)], [(1446, 550), (1492, 535.5), (1510, 554), (1506, 556), (1489, 541), (1479, 553), (1449, 559)], [(1500, 560), (1538, 550), (1550, 569), (1546, 571), (1534, 556), (1525, 567), (1503, 572)], [(1546, 568), (1566, 566), (1570, 574), (1550, 575)]]
CHEEKS = [[(1328, 568), (1349, 545), (1392, 569), (1375, 598), (1330, 602)], [(1452, 560), (1489, 541), (1507, 556), (1500, 600), (1484, 588)], [(1503, 572), (1534, 556), (1548, 571), (1546, 612), (1529, 602)], [(1546, 575), (1566, 575), (1566, 612), (1548, 600)]]
FAR = [[(1604, 652), (1626, 660), (1626, 663), (1606, 656)], [(1631, 704), (1650, 720), (1646, 724), (1631, 716)], [(1648, 727), (1670, 736), (1669, 742), (1652, 738)]]
W1 = [(41, 552.5, 98, 555.5), (129, 557, 187, 560.5), (217, 561.5, 275, 565), (304, 567, 363, 570.5)]; W2 = [(36, 649, 102, 651.5), (124, 651, 190, 653.5), (212, 653.5, 278, 656), (300, 656.5, 367, 659.5)]; S1 = [(43, 624, 96, 626), (131, 627, 184, 629), (219, 629.5, 272, 632), (306, 634, 360, 636)]; S0 = [(47, 860.5, 86, 860.5), (134.5, 857.5, 174, 857.5), (222.5, 854.5, 262, 855), (313, 853, 351, 853.5)]
HOODS = [(1291, 645.5, 1346, 641.5), (1361, 640.5, 1418, 636.5), (1496, 639.5, 1528, 645.5), (1536, 648, 1565, 653.5)]; SILLS = [(1291, 729.5, 1344, 727), (1362, 727, 1417, 725), (1497, 726, 1528, 729.5), (1537, 731, 1564, 734.5), (1293, 848.5, 1341, 848.5), (1363, 849, 1416, 849), (1501, 848, 1527, 848.5), (1538, 848, 1562, 848)]
LOW = [(880, 845.5, 915, 845.5), (971, 846.5, 1009, 846.5), (1050, 846.5, 1092, 846.5), (1136, 847.5, 1181, 847.5), (969, 676.5, 1010, 674), (1048, 671, 1093, 668), (1134, 665, 1182, 661.5), (878, 683, 915, 681), (816, 688, 850, 685.5), (762, 691.5, 791, 690)]
SEG = lambda v, t, u: [([(a, b), (c, d)], t, u) for a, b, c, d in v]
LEDGES = SEG(W1, 2.2, .5) + SEG(W2, 2.4, .5) + SEG(S1, 2., .5) + SEG(S0, 2., .5) + SEG(HOODS, 2.4, .5) + SEG(SILLS, 2.1, .5) + SEG(LOW, 1.7, .4) + [
    ([(0, 760), (24, 760.5), (25, 759.5), (200, 759), (391, 760.5)], 2.2, .5), ([(0, 737.5), (40, 737), (240, 737.5), (391, 740)], 1.5, .4), ([(774, 767), (940, 762), (1220, 756)], 2.2, .5), ([(764, 751), (940, 745), (1220, 734)], 1.5, .4), ([(1226, 755.5), (1470, 749.5), (1575, 759)], 2.4, .5), ([(1581, 764), (1628, 789)], 1.6, .4), ([(1632, 794), (1671, 809)], 1.4, .4),
    ([(409, 238.5), (432, 215.5), (496, 206.5), (562, 215.5), (594, 235.5)], 1.6, .4), ([(471, 133.5), (478, 125.5), (500, 122), (526, 126), (535, 134.5)], 1.6, .4), ([(469, 180), (480, 171), (500, 169), (524, 172), (535, 181)], 1.8, .4), ([(496, 387.5), (562, 396)], 1.8, .4), ([(497, 363.5), (561, 371.5)], 1.2, .3), ([(518, 350), (541, 352)], 1.4, .4), ([(560, 325), (637, 337.5)], 1.2, .3),
    # caps of the battlements that stand before the shaft, sills of the gaps, ring courses, icon niche, buttresses
    ([(415, 551), (423, 545.5), (443, 540)], 2.8, .6), ([(449, 542), (473, 541.5)], 2.8, .6), ([(476, 540.5), (490, 541), (503, 552)], 2.8, .6), ([(441, 563.5), (450, 563)], 2, .5), ([(470, 565), (480, 565)], 2, .5), ([(514, 567.5), (534, 570.5)], 2.6, .6), ([(543, 570), (564, 572)], 2.6, .6), ([(505, 587), (517, 589)], 2.2, .5), ([(535, 591), (546, 592)], 2.2, .5), ([(565, 593), (577, 594)], 2.2, .5), ([(567, 556), (586, 547), (600, 545.5), (614, 549), (624, 558)], 2.8, .6), ([(625, 595.5), (640, 597)], 2.2, .5), ([(636, 576), (656, 578.5)], 2.4, .5), ([(656, 598), (666, 599)], 2.2, .5), ([(665, 577.5), (685, 580.5)], 2.4, .5), ([(686, 599), (699, 601)], 2.2, .5), ([(686, 562), (698, 554), (712, 551), (719, 551.5)], 2.4, .5), ([(725, 552.5), (737, 554), (748, 561)], 2.4, .5),
    ([(414, 599), (430, 595), (460, 593.5), (485, 596), (503, 603)], 1.6, .4), ([(503, 603), (580, 608.5)], 1.4, .4), ([(580, 608), (600, 606), (622, 611)], 1.6, .4), ([(622, 611), (700, 615.5)], 1.4, .4), ([(700, 615), (722, 613), (748, 618)], 1.6, .4), ([(585, 632), (592, 627), (600, 624), (608, 627), (616, 633)], 1.6, .4), ([(583, 686), (618, 686)], 1.6, .4), ([(462, 692), (499, 693)], 1.8, .4), ([(706, 699), (743, 700)], 1.8, .4), ([(431, 651.5), (438, 651.5)], 1.2, .3), ([(488, 652.5), (495, 652.5)], 1.2, .3), ([(530, 673), (537, 673)], 1.2, .3), ([(663, 676), (669, 676)], 1.2, .3), ([(715, 660), (723, 660)], 1.2, .3)]
CHIMNEYS = [(80, 477, 111, 470.5), (256, 489, 287, 484), (761, 602, 787, 603), (872, 590, 900, 590.5), (958, 577, 987, 578), (1029, 562.5, 1060, 563), (1138, 543, 1177, 543), (1342, 503, 1381, 501)]
DOOR = [(823, 797), (845, 796), (846, 866), (824, 867)]
BOLLARDS = [(858.8, 847.5, 6.5), (933.3, 847.5, 6.8), (1032, 847.8, 7.2), (1134, 847.5, 7.6), (1246.8, 848, 8.2), (1358.8, 848.6, 8.6), (1500, 849.2, 9.2)]
CHAINS = [((865, 856), (897, 870.5), (927, 857)), ((941, 858), (982, 875.5), (1024, 857)), ((1041, 857.5), (1085, 876), (1126, 857)), ((1142, 858), (1187, 877), (1238, 858)), ((1257, 858.5), (1303, 875.5), (1349, 859.5)), ((1369, 860), (1430, 883), (1489, 860))]
PATHS = [([(607, 868), (612, 892), (640, 941)], 1.0), ([(0, 912), (500, 893), (900, 896), (1672, 884)], .9), ([(834, 868), (800, 890), (700, 941)], .7)]


def slopes(c, main, back):
    """Tiles and sheet metal inside measured outlines; chimneys and dormer walls are left out by their colour or outline."""
    f = lambda v: ndi.gaussian_filter(v, .9); red = f(c[..., 0] - c[..., 1]); clean = lambda m: ndi.binary_opening(ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((5, 7))), np.ones((3, 3)))[9:-9, 9:-9]
    ch = np.maximum.reduce([area(p) for p in CHEEKS]); right = main * ss(.7, -.7, Y - np.interp(X, *EAVE_R)) * (X > 748) * (X < 1592) * clean(red > 34) * (1 - ch); left = main * ss(.7, -.7, Y - np.interp(X, *EAVE_L)) * (X < 401) * clean(red > 26)
    out = [(right, .95, 0), (left, .96, .01)] + [(area(p) * main, .95, 0) for p in TOWER_ROOFS] + [(area(p) * np.maximum(main, back), .95, .01) for p in DORMERS + FAR]
    return out


def metal(c, main):
    """Helmet and cupola: snow holds on the flatter crown and slides off the steep sides."""
    dome = area(DOME) * main * ss(222, 190, Y + .10 * abs(X - 502) + 3.5 * noise((H, W), (4, 7), 2791)); cup = area(CUPOLA) * main * ss(127, 110, Y + .10 * abs(X - 503) + 2 * noise((H, W), (2, 4), 2792)); return [(dome, .88), (cup, .88)]


def dry_area(): return np.maximum.reduce([area(p) for p in [ARCH, DOOR] + LANTERN])


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); lip = ndi.grey_dilation(solid, (3, 1))
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (13, 24), 2701) + .5 * noise((H, W), (4, 7), 2702)
    for i, (m, cov, sh) in enumerate(slopes(c, om, ob)):
        k = .55 if i == 0 else .8; m = ndi.gaussian_filter(m, .5) * (solid > 0); joint = ss(-9, -26, hp) * k; bare = ss(1.0, 2.4, wind) * .5; A = merge(A, m * np.clip(cov - .11 * joint - bare * (.3 + .6 * joint), 0, 1), .94 + sh - .05 * ((X > np.interp(Y, [500, 600], [1398, 1470])) & (i == 0)) + .0026 * k * np.clip(hp, -18, 8) + .018 * wind)
    for m, cov in metal(c, om): A = merge(A, ndi.gaussian_filter(m, .5) * cov, .95 - .10 * ss(500, 575, X) + .003 * np.clip(hp, -16, 8))
    sky = np.maximum(solid, of); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(sky, 2, 2), .4), 0, 1) * om * (Y > 470) * (Y < 640) * .93, .97 * one); A = merge(A, np.clip(1.2 * ndi.gaussian_filter(rim(sky, 1, 1), .4), 0, 1) * ob * (Y > 545) * (Y < 760) * .85, .95 * one)
    A = merge(A, area([(970.5, 470), (985, 543), (1000, 551), (941, 551), (957, 543)]) * ob * ss(-.2, .9, noise((H, W), (6, 1.6), 2793)) * .55, .93 * one)      # steep copper spire holds only streaks
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2710 + n); A = merge(A, a * lip * .96, s)
    for x0, y0, x1, y1 in CHIMNEYS: n += 1; a, s = ledge([(x0, y0), ((x0 + x1) / 2, min(y0, y1) - 2.2), (x1, y1)], 2.8, 1.2, 2710 + n); A = merge(A, a * .96 * ndi.grey_dilation(solid, (5, 1)), s)
    for name, _, p in UPPER:                               # narrow sills of the plain openings
        if name[:5] in ('r_top', 'dorme'): n += 1; (x0, _), (x1, _), (_, y1), (_, y0) = p; a, s = ledge([(x0 - 3, y0 + 1.6), (x1 + 3, y1 + 1.6)], 1.6, .4, 2710 + n); A = merge(A, a * .94, s)
    for _, _, (x0, _, x1, y1), _ in TOWER: n += 1; a, s = ledge([(x0 - 2, y1 + .8), (x1 + 2, y1 + .6)], 1.5, .4, 2710 + n); A = merge(A, a * .94, s)
    return A[0] * (1 - glass) * (1 - of) * (1 - dry_area()), A[1]


def front(rd):
    near = rd('terrain_near'); lu = rd('base_reference')[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOTX); depth = ss(872, 905, Y); rel = G.relief(2800, ((3.6, .055), (1.4, .035), (.6, .020)))
    posts = np.maximum.reduce([area([(x - 1.02 * r, 848), (x + 1.02 * r, 848), (x + 1.42 * r, y + 26 + 2.4 * r), (x - 1.42 * r, y + 26 + 2.4 * r)]) for x, y, r in BOLLARDS]); links = tn * ss(100, 70, lu) * (Y < foot + 8) * (X > 850) * (X < 1510) * (Y > 850); ground = tn * (Y > foot - 3) * (1 - posts) * (1 - np.clip(1.4 * ndi.gaussian_filter(links, .6), 0, 1))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.75, .65, .5))]); walk = ndi.gaussian_filter(walk, (1.5, 7)); prints = ss(-.2, 1., G.field(.7, 2803) + .5 * G.field(1.4, 2804)); thin = ss(.7, 2.1, G.field(5., 2805) + .7 * G.field(1.7, 2806)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + 1.0 * noise((H, W), (1, 9), 2807)); cover = cover * (.66 + .34 * edge) * (1 - ss(1, .5, abs(X - 607) / 56) * ss(886, 872, Y))      # the passage keeps its threshold clear
    A = merge(A, ground * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin); one = np.ones((H, W))
    for x, y, r in BOLLARDS: u = np.clip(abs(X + .5 - x) / (r * .95), 0, 1); top = y + 5.4 - 5.2 * np.sqrt(1 - u ** 2) - 2.2 * np.sqrt(np.clip(1 - u ** 2, 0, 1)); m = np.clip(Y + 1 - top, 0, 1) * np.clip(y + 4.2 - 1.4 * u ** 2 + .5 * noise((H, W), (1, 2), 2811) - Y, 0, 1) * (u < 1); A = merge(A, m * .97, .99 - .16 * ss(0, 1, (X - x) / r) - .30 * np.clip((Y - top) / 8, 0, 1) ** 2)
    for i, (p, q, r) in enumerate(CHAINS): xs = np.linspace(p[0] + 2, r[0] - 2, 40); k = np.polyfit([p[0], q[0], r[0]], [p[1], q[1], r[1]], 2); a, s = ledge(list(zip(xs, np.polyval(k, xs) - .9)), .9, .3, 2830 + i); A = merge(A, a * .8 * ss(-1.2, .4, noise((H, W), (3, 5), 2840 + i)) * (1 - posts), s)
    tr = rd('trunks_front'); gr = rd('ground_winter')[..., 3] / 255.; t = tr[..., 3] / 255.; tl = tr[..., :3] @ L; drums = np.zeros((H, W)); rims = np.zeros((H, W)); mound = np.zeros((H, W))
    for _, x, ft, r, *_ in PLANTERS:
        h, er, ef = shape(x, ft, r); soil = ft - h; u = np.clip(abs(X + .5 - x) / r, 0, 1); drums = np.maximum(drums, (abs(X + .5 - x) < r + 1) * (Y > soil - 4) * (Y < ft + 1.5)); rims = np.maximum(rims, np.clip(Y + 1 - (soil - 2.2 * np.sqrt(1 - u ** 4)), 0, 1) * np.clip(soil + 1.7 + er * np.sqrt(1 - u ** 2) + .5 * noise((H, W), (1, 3), 2851) - Y, 0, 1) * (u < 1)); mound = np.maximum(mound, (abs(X + .5 - x) < r + 3) * (Y > soil - 26) * (Y < soil + 3))
    # snow covers the contact shadow but not the drum itself
    base = rd('base_reference'); drum = np.maximum.reduce([planter(base, x, ft, r, 8100 + n)[..., 3] / 255. for n, (_, x, ft, r, *_q) in enumerate(PLANTERS)]); A = A[0] * (1 - np.clip(drum + (t > .8) * (drums == 0) * (Y < 885), 0, 1)), A[1]
    A = merge(A, rims * .95, .97 - .10 * ss(0, 1, noise((H, W), (1, 5), 2852) * .5))
    gl = rd('ground_winter')[..., :3] @ L; dev = (gl - ndi.gaussian_filter(gl * gr, 3) / np.maximum(ndi.gaussian_filter(gr, 3), .05)) / 12; A = merge(A, mound * gr * np.clip(.62 + .30 * dev + .22 * noise((H, W), (1.5, 3), 2853), 0, .95), .95 + .03 * np.clip(dev, -2, 1))
    st = t * (Y < 868) * (tl < 120); hold = np.clip(1.5 * np.clip(st - .75 * np.roll(st, 1, 0), 0, 1), 0, 1) * (1 - ndi.gaussian_filter(ndi.grey_opening(st, (4, 4)), .5)) * ss(-.9, .5, noise((H, W), (2.2, 3), 2809)) * (Y < 845); return merge(A, .66 * hold, .97 * one)


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55)}
STONES = [[(462, 690), (500, 690), (530, 878), (432, 880)], [(706, 697), (744, 698), (796, 875), (732, 878), (693, 874)]]


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); tn = rd('terrain_near')[..., 3] / 255.; dry = np.maximum(rd('windows_mask')[..., 3] / 255., dry_area()); foot = np.interp(X, *FOOTX)
    sl = [v[0] for v in slopes(c, om, ob)]; tiles = np.maximum.reduce([sl[0]] + sl[2:]); sheet = np.maximum(sl[1], np.maximum(area(DOME), area(CUPOLA)) * om); spire = area([(970.5, 458), (999, 551), (942, 551)]) * ob; lu = c @ L
    bricks = om * np.maximum(area([(404, 545), (424, 540), (503, 541), (512, 566), (566, 566), (585, 545), (625, 556), (636, 575), (686, 572), (700, 549), (748, 556), (748, 700), (796, 882), (404, 882)]), area([(378, 432), (424, 392), (638, 418), (638, 590), (378, 590)]) * ~((X < 405) & (Y > np.interp(X, [378, 405], [521, 530]))))
    iron = om * ndi.binary_opening(lu < 62, np.ones((3, 2))) * ((X < 401) | (X > 750)) * (rd('windows_mask')[..., 3] < 20) * (ndi.gaussian_filter(c[..., 0] - c[..., 2], .8) < 24)
    M = dict(stone=np.maximum(ob * (X < 1100), om * 0), plaster=np.maximum(om, ob * (X >= 1100)), brick=bricks, roof_tile=tiles, roof_sheet=np.maximum(sheet, spire), metal=iron, paving=tn * (Y > foot - 2)); posts = tn * np.maximum.reduce([area([(x - 1.1 * r, y - 2), (x + 1.1 * r, y - 2), (x + 1.45 * r, y + 26 + 2.4 * r), (x - 1.45 * r, y + 26 + 2.4 * r)]) for x, y, r in BOLLARDS])
    o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in list(M.items()) + [('stone', np.maximum(np.maximum.reduce([area(p) for p in STONES]) * om, posts)), ('metal', tn * (lu < 70) * (X > 850) * (X < 1510) * (Y < 884) * (Y > 852) * (1 - posts))]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/lublin-brama-krakowska')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; plants = np.maximum(rd('trunks_front')[..., 3], rd('ground_winter')[..., 3]); up = ndi.grey_dilation(np.maximum(al, plants), footprint=np.r_[np.zeros((5, 1)), np.ones((6, 1))][::-1] > 0); S = np.maximum(sb[..., 3], sf[..., 3] * (plants == 0))      # snow on twigs and planters in front of a window is not snow on the pane
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_in_openings_px': int(((sb[..., 3] > 25) & (dry_area() > .9)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}))

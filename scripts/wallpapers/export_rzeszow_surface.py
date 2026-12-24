#!/usr/bin/env python3
"""Rzeszow town hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front (square, lamp, tree guard), trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front. Panes, doors, the arcade and the glass of the lamp stay dry and free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_rzeszow_light import ARCHES, FOOTX, LAMPS, ROOFS, area
from export_rzeszow_plants import FACE, SOIL, guard
from export_town_surface import Ground, X, Y, merge, noise, paint, rim

G = Ground(815., 1.7, 1400.)
EAVE = ([0, 100, 200, 300, 455, 455.5, 540, 673, 673.5, 811, 811.5, 862, 895, 921], [505.5, 521.5, 538.5, 554.5, 578.5, 583, 601.5, 624.5, 629, 657.5, 699, 709, 719, 724])      # lower edge of the roofs of the frontage, above the gutter
CHIM = [[(36, 401), (102, 405), (96, 460), (75, 460), (43, 436)], [(143, 425), (214, 430), (210, 484), (186, 479), (148, 458)], [(211, 447), (288, 452), (283, 498), (263, 495), (244, 480), (216, 474)], [(494, 534), (534, 538), (530, 565), (508, 560), (496, 553)], [(582, 556), (614, 558), (613, 592), (586, 580)], [(646, 574), (678, 577), (676, 602), (650, 592)], [(698, 587), (729, 590), (727, 618), (702, 610)], [(828, 660), (858, 668), (858, 686), (830, 676)], [(868, 672), (886, 682), (886, 700), (870, 692)], [(888, 682), (912, 690), (912, 704), (890, 700)]]
TILES = [[(915, 473), (922, 470), (1080, 458), (1080, 463.5), (956, 473.5)], [(1191, 452), (1300, 438.5), (1340, 435), (1352, 441), (1304, 447), (1191, 457)]]      # strip of tiles under the gable
CORNER = [[(1552, 546), (1597, 543), (1600, 547), (1588, 557), (1585, 582), (1575, 574), (1553, 552)], [(1600, 557), (1606, 550), (1624, 541), (1628, 541), (1628, 556.5)], [(1647, 541), (1672, 540.5), (1672, 555.5), (1647, 556)]]
STACK = [(1378, 316), (1413, 316), (1412, 395), (1379, 397)]
LEDGES = [([(q[i], q[i + 1]) for i in range(0, len(q), 2)], t, u) for t, u, q in [
    # gable: stage of the bell-cote, coping of the peak, steps, balcony rail
    (2., .5, (1074, 222, 1101, 218.5)), (2., .5, (1152, 214, 1182, 210, 1192, 219)), (1.3, .3, (1104, 219, 1128, 194.5, 1154, 216.5)), (2.2, .5, (1020, 293, 1082, 286)), (2.2, .5, (965, 363.5, 1027, 357)), (2.2, .5, (919, 432.5, 972, 429.5)), (2.2, .5, (1176, 277, 1239, 268.5, 1248, 276)), (2.2, .5, (1234, 339, 1301, 330.5, 1310, 338)), (2.2, .5, (1294, 400, 1346, 396.5, 1353, 404)), (2.4, .6, (1077.5, 438.5, 1189, 430.5)), (1.5, .4, (1079, 465.5, 1187, 458)),
    (1.2, .3, (1031, 262.5, 1042, 262.5)), (1.2, .3, (977, 332.5, 987, 332.5)), (1.2, .3, (1225, 240.5, 1237, 240.5)), (1.2, .3, (1288, 301, 1299, 301)), (1.2, .3, (929, 413, 948, 413)), (1.4, .4, (1323, 378.5, 1348, 378.5)),
    # front: hoods, balustrade, slab (the imposts are sheltered by the balcony)
    (2.6, .6, (973, 574, 1055, 569, 1058, 570.5)), (2.6, .6, (1074, 568, 1175, 561.5, 1179, 564)), (2.6, .6, (1197, 563, 1288, 557.5)), (2.8, .7, (916, 676, 1062, 672, 1178, 668.5, 1316, 665, 1332, 671)), (1.9, .5, (913, 711, 1320, 705, 1336, 710.5)),
    # side gable
    (1.8, .4, (1491, 351, 1507, 351.5)), (1.8, .4, (1491, 371, 1507, 373)), (1.8, .4, (1482, 389, 1505, 392.5)), (1.8, .4, (1479, 415, 1497, 413, 1507, 425)), (1.8, .4, (1468, 445, 1485, 442, 1495, 455)), (1.8, .4, (1462, 488.5, 1479, 487, 1485, 495)),
    # side wall: hoods, sills, string course
    (2., .4, (1350, 571, 1381, 583)), (1.9, .4, (1387.5, 594.5, 1415, 603.5)), (1.9, .4, (1419.5, 608, 1441.5, 616)), (1.9, .4, (1441.5, 617, 1461, 625)), (1.9, .4, (1461, 626, 1480, 634)), (1.8, .4, (1483, 637, 1502, 642)), (1.8, .4, (1501, 644, 1518, 650)), (1.8, .4, (1518, 651, 1551, 664)), (1.7, .4, (1552, 667, 1589, 683)),
    (1.6, .3, (1350, 674, 1371, 680)), (1.5, .3, (1388, 686, 1406, 690)), (1.5, .3, (1407, 690.5, 1417, 693)), (1.5, .3, (1420, 694.5, 1439, 699)), (1.5, .3, (1440, 700.5, 1457, 704)), (1.5, .3, (1460, 706.5, 1476, 710)), (1.4, .3, (1484, 712, 1499, 716)), (1.4, .3, (1500, 716, 1515, 720.5)), (1.4, .3, (1516, 721, 1530, 724.5)), (1.4, .3, (1530, 726, 1547, 730)), (1.4, .3, (1551.5, 731, 1562.5, 734.5)), (1.4, .3, (1563, 734.5, 1574.5, 738)), (1.4, .3, (1575, 738, 1585.5, 741)),
    (1.4, .3, (1355, 544, 1363, 547.5)), (1.4, .3, (1392, 565, 1406, 571.5)), (1.4, .3, (1422.5, 580.5, 1434.5, 586)), (1.4, .3, (1442.5, 590.5, 1454, 596)), (1.4, .3, (1461, 600.5, 1472, 605.5)), (1.3, .3, (1485, 610.5, 1496, 615.5)), (1.3, .3, (1501, 619, 1512, 624)), (1.3, .3, (1517, 627, 1528, 632)), (1.3, .3, (1534.5, 635, 1544.5, 640)), (1.2, .3, (1552.5, 645, 1560, 649)), (1.2, .3, (1564, 651.5, 1572, 655.5)), (1.2, .3, (1576, 657.5, 1582.5, 660.5)),
    (1.5, .3, (1353, 822, 1366, 822)), (1.5, .3, (1389.5, 822, 1404.5, 822)), (1.4, .3, (1407.5, 821.5, 1418, 821.5)), (1.4, .3, (1425, 822, 1442, 822)), (1.4, .3, (1461, 821.5, 1473, 821.5)), (1.4, .3, (1486, 822, 1497, 822)), (1.4, .3, (1501, 822, 1513, 822)), (1.4, .3, (1517, 822, 1528, 822)), (1.3, .3, (1535, 822, 1545, 822)), (1.3, .3, (1553.5, 822, 1562, 822)), (1.3, .3, (1565.5, 822, 1573, 822)), (1.3, .3, (1576.5, 822, 1582.5, 822)),
    (1.8, .4, (1377, 717, 1482, 739)), (1.7, .4, (1484, 740, 1551, 752)), (1.6, .4, (1554, 754, 1592, 761)),
    # corner house
    (1.6, .4, (1584, 558, 1595, 557.5)), (2., .5, (1597, 560.5, 1672, 557)), (1.6, .4, (1588, 583.5, 1672, 580)), (1.8, .4, (1617, 666.5, 1656, 666)), (1.8, .4, (1614, 692, 1637, 685.5, 1659, 692)), (1.8, .4, (1616, 749, 1658, 748.5)), (1.8, .4, (1593, 767.5, 1672, 767)),
    # pink house: pediments, string and belt course, sills
    (2.2, .5, (25, 571, 61, 566, 96, 579.5)), (2.2, .5, (145, 586, 176, 580, 207, 594)), (2.1, .5, (250, 600.5, 277, 595.5, 305, 608)), (2., .5, (326, 612, 352, 606.5, 376, 618)), (2., .5, (391, 620.5, 414, 615.5, 436, 627)), (2., .5, (0, 668, 100, 674, 200, 682, 300, 690.5, 455, 704.5)), (2.4, .6, (0, 699, 120, 706, 230, 713, 455, 727.5)), (2.2, .5, (26, 812, 91, 812)), (2.1, .5, (253, 811, 303, 811)), (2., .5, (327, 811, 373, 811)), (2., .5, (392, 811, 434, 811)), (1.6, .4, (121, 767, 146, 767)), (1.6, .4, (197, 770, 228, 770.5)),
    # white house
    (1.9, .4, (468, 632, 501, 637)), (1.9, .4, (512, 638.5, 546, 644)), (1.8, .4, (555.5, 645.5, 587, 651)), (1.8, .4, (597, 652.5, 625, 657.5)), (1.7, .4, (633, 659, 660, 664)), (1.7, .4, (469, 706, 501, 708)), (1.7, .4, (512, 709, 545, 712.5)), (1.6, .4, (556, 713.5, 586, 716)), (1.6, .4, (597, 717.5, 624, 720.5)), (1.6, .4, (634, 721.5, 659, 724)), (2., .5, (469, 729, 672, 744)), (1.6, .4, (557, 811, 584, 811)), (1.6, .4, (598, 811, 623.5, 811)), (1.6, .4, (634, 811, 657.5, 811)),
    # yellow house and the far street
    (1.7, .4, (683, 672.5, 696, 666.5, 707, 674)), (1.6, .4, (711.5, 676, 724, 671, 733, 679)), (1.6, .4, (738, 681, 749, 676, 758, 684)), (1.5, .4, (762.5, 685, 772.5, 680.5, 780.5, 688)), (1.5, .4, (784.5, 690, 794.5, 685, 802, 693)), (1.5, .4, (675, 728, 808, 742.5)), (1.8, .4, (675, 747.5, 809, 759)), (1.5, .4, (684, 812, 702, 812)), (1.5, .4, (763.5, 812, 778.5, 812)), (1.5, .4, (785, 812, 800, 812)), (1.3, .3, (811, 769, 858, 773.5)), (1.3, .3, (860, 774.5, 920, 781))]]
DOORS = [[(145, 766), (196, 766), (196, 846), (145, 846)], [(517, 762), (535, 763), (535, 838), (518, 838)], [(1620, 787), (1655, 787), (1655, 847), (1620, 847)], [(1117, 401), (1144, 400), (1144, 435), (1117, 435)]]
FLANGES = [([(447, 763.5), (475, 763.5)], 1.6, .4), ([(442, 817.5), (483, 817.5)], 2.2, .6), ([(438, 905), (488, 905)], 2.4, .8), ([(699, 809.8), (751, 809.8)], 1.2, .3), ([(698, 872.8), (752, 872.8)], 1.2, .3), ([(449, 531), (471, 531)], 1.8, .5)]
HOODS = [[(376, 389), (386, 374), (395, 369.5), (409, 369.5), (419, 374), (430, 389)], [(492.5, 408), (502.5, 392.5), (511, 388.5), (524, 388.5), (532, 392.5), (542, 408)]]
POST = [(455, 500), (469, 500), (469, 760), (473, 772), (475.5, 790), (474, 800), (473, 812), (482.5, 820), (481, 826), (477.5, 836), (479.5, 858), (481.5, 880), (486, 893), (483, 898), (488.5, 905), (488.5, 923), (436.5, 923), (436.5, 905), (443, 898), (439, 893), (444.5, 880), (447, 858), (447.5, 836), (443, 826), (442, 820), (450, 812), (450, 790), (452, 772), (455, 760)]
TIPS = [697.6, 704.8, 713.2, 735.2, 743, 751]                              # bars of the tree guard, all end at row 794
PATHS = [([(1120, 866), (1040, 890), (860, 941)], 1.1), ([(0, 900), (300, 884), (560, 872), (920, 862)], .9), ([(1672, 880), (1300, 892), (900, 925), (780, 941)], .8)]


def slopes(c, main, back):
    """Sheet metal and tiles inside measured outlines; chimneys are left out."""
    lu = c @ L; f = lambda v: ndi.gaussian_filter(v, .9); chim = np.maximum.reduce([area(p) for p in CHIM]); clean = lambda m: ndi.binary_opening(ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((5, 7))), np.ones((3, 3)))[9:-9, 9:-9]
    up = ss(.7, -.7, Y - np.interp(X, *EAVE)) * (X < 921) * (1 - chim); front = up * main * (X < 811.5) * clean((f(lu) < 170)); far = up * back * (X > 806) * clean(f(lu) < 150)
    hall = np.maximum.reduce([area(p) for p in ROOFS]) * (1 - area(STACK)) * clean((f(c[..., 0] - c[..., 2]) > 16) & (f(lu) < 120)) * main * (Y > 352); corner = np.maximum.reduce([area(p) for p in CORNER]) * np.maximum(back, main)
    return dict(sheet=front * (X < 673), tile=np.maximum(front * (X >= 673), np.maximum.reduce([area(p) for p in TILES]) * main), hall=hall, far=far, corner=corner)


def dry_area(): return np.maximum.reduce([area(p) for p in ARCHES + DOORS])


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); lip = ndi.grey_dilation(solid, (3, 1))
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (13, 24), 9701) + .5 * noise((H, W), (4, 7), 9702)
    for k0, (n, m) in enumerate(slopes(c, om, ob).items()):
        k = dict(sheet=.45, tile=.75, hall=.8, far=.6, corner=.6)[n]; cov = .93 if n == 'hall' else .96; m = ndi.gaussian_filter(m, .5) * (solid > 0); joint = ss(-7, -24, hp) * k; bare = ss(1.0, 2.4, wind) * .5; A = merge(A, m * np.clip(cov - .13 * joint - bare * (.3 + .6 * joint), 0, 1), .95 - .05 * (n == 'hall') + .0026 * k * np.clip(hp, -18, 8) + .018 * wind)
    gold = (X > 1105) & (X < 1156) & (Y < 98); r = rim(np.maximum(solid, of * (X < 340)), 3, 2); A = merge(A, np.clip(1.25 * ndi.gaussian_filter(r, .4), 0, 1) * solid * (Y > 98) * (Y < 740) * (.94 - .40 * (X > 1500) * (X < 1560)) * ~gold, .97 * one)
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 9710 + n); A = merge(A, a * lip * .96, s)
    return A[0] * (1 - glass) * (1 - of) * (1 - dry_area()), A[1]


def front(rd):
    near = rd('terrain_near'); lu = rd('base_reference')[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOTX); depth = ss(850, 900, Y); rel = G.relief(9800, ((3.6, .055), (1.4, .035), (.6, .020)))
    lamp = tn * area(POST); bars = guard(rd); face = area(FACE); tr = rd('trunks_front'); t = tr[..., 3] / 255.; tl = tr[..., :3] @ L; soil = area(SOIL)
    ground = tn * (Y > foot - 2.5) * (1 - np.clip(1.3 * ndi.gaussian_filter(lamp, .5), 0, 1)) * (1 - np.clip(1.2 * bars, 0, 1)) * (1 - np.clip(1.3 * t * (tl > 30) * (Y < 900), 0, 1))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.75, .65, .5))]); walk = ndi.gaussian_filter(walk, (1.5, 7)) * (1 - ndi.gaussian_filter(np.maximum(soil, face), 3)); prints = ss(-.2, 1., G.field(.7, 9803) + .5 * G.field(1.4, 9804)); thin = ss(.7, 2.1, G.field(5., 9805) + .7 * G.field(1.7, 9806)) * (1 - soil); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + 1.0 * noise((H, W), (1, 9), 9807)); cover = cover * (.66 + .34 * edge)
    lip = np.interp(X, [573, 757, 859], [898, 909, 897]); cover = cover * (1 - face * ss(-.5, 1.4, Y - lip - 1.2 - .7 * noise((H, W), (1, 7), 9808)) * .93); foottree = np.exp(-((X - 725) / 15) ** 2 - ((Y - 899) / 3.2) ** 2); cover = cover * (1 - .55 * foottree)
    A = merge(A, ground * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin - .10 * soil * ss(.2, 1.5, noise((H, W), (1.4, 4), 9809))); one = np.ones((H, W))
    head = tn * (X > 360) * (X < 560) * (Y < 535); r = rim(ndi.grey_closing(head, (2, 2)), 2, 1); glass = rd('lamps_mask')[..., 3] / 255.; A = merge(A, np.clip(1.2 * ndi.gaussian_filter(r, .4), 0, 1) * head * .92, .97 * one)
    for i, p in enumerate(HOODS): xm = (p[0][0] + p[-1][0]) / 2; m = area(p) * head * ss(p[0][1] + 1, p[0][1] - 9, Y + 2.2 * noise((H, W), (2, 4), 9820 + i)); A = merge(A, m * .93, .98 - .10 * ss(-4, 22, X - xm) + .002 * np.clip(hp, -14, 6))
    for i, (p, d, u) in enumerate(FLANGES): a, s = ledge(p, d, u, 9830 + i); A = merge(A, a * .95, s)
    for x in TIPS: A = merge(A, np.clip((1 - np.hypot((X + .5 - x) / 2.3, (Y + .5 - 794) / 1.9)) * 2.2, 0, 1) * .95, .99 - .12 * ss(-1, 2, X + .5 - x))
    st = t * (Y < 790) * (tl < 130); hold = np.clip(1.5 * np.clip(st - .75 * np.roll(st, 1, 0), 0, 1), 0, 1) * (1 - ndi.gaussian_filter(ndi.grey_opening(st, (4, 4)), .5)) * ss(-.9, .5, noise((H, W), (2.6, 3.4), 9809)) * (Y < 700); A = merge(A, .66 * hold, .97 * one); return A[0] * (1 - glass), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55), 'soil': ((120, 80, 40), .75)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; lu = c @ L; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); tn = rd('terrain_near')[..., 3] / 255.; glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; dry = np.maximum(glass, dry_area()); foot = np.interp(X, *FOOTX); g = lambda v: ndi.gaussian_filter(v, .8)
    sl = slopes(c, om, ob); brick = om * ndi.binary_opening((g(c[..., 0] - c[..., 1]) > 52) & (g(lu) < 118), np.ones((3, 3))) * (X > 912) * (Y < 500) * (1 - sl['hall']); stack = np.maximum(area(STACK), area([(1303, 310), (1329, 310), (1326, 350), (1303, 346)])) * om
    iron = om * ndi.binary_opening(lu < 62, np.ones((3, 2))) * (g(c[..., 0] - c[..., 2]) < 20) * (1 - glass > .9); socle = om * (Y > foot - np.interp(X, [0, 455, 672, 811, 911, 912, 1351, 1352, 1592], [28, 20, 19, 14, 12, 78, 88, 27, 14])); pave = tn * (Y > foot - 2)
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); lampost = tn * (Y <= foot - 2); lampost = np.maximum(lampost, tn * area(POST)); lampost = np.maximum(lampost, guard(rd))
    for k, m in [('plaster', np.maximum(om, ob)), ('stone', socle), ('brick', np.maximum(brick, stack)), ('roof_sheet', np.maximum(sl['sheet'], sl['corner'] * (X > 1598))), ('roof_tile', np.maximum.reduce([sl['tile'], sl['hall'], sl['far'], sl['corner'] * (X <= 1598)])), ('metal', iron), ('paving', pave), ('stone', area(FACE) * tn), ('soil', area(SOIL) * tn), ('metal', lampost)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/rzeszow-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; plants = np.maximum(rd('trunks_front')[..., 3], rd('ground_winter')[..., 3]); up = ndi.grey_dilation(np.maximum(al, plants), footprint=np.r_[np.zeros((5, 1)), np.ones((6, 1))][::-1] > 0); S = np.maximum(sb[..., 3], sf[..., 3] * (plants == 0))      # snow on twigs in front of a window is not snow on the pane
    gl = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) > 250
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & g).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (rd('lamps_mask')[..., 3] > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & gl).sum()), 'snow_in_openings_px': int(((sb[..., 3] > 25) & (dry_area() > .9)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}))

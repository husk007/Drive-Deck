#!/usr/bin/env python3
"""Torun Old Town Hall LIGHT: panes without bars and frames, five street lamps, amber floodlight on the tower, both gables and walls, the lit lantern of the corner turret, pools on the square, soft glow; registered to BASE V2.

The order of brightness follows a night photo used for looking only (see lighting.json): tower brightest, turret lit from inside, walls weaker, roofs dark.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss

# panes of the hall, measured on 5x crops: id, evening level, x0, x1, top at x0 and x1, bottom at x0 and x1 (frames are inside the outline, they are too bright to count as glass)
Q = lambda n, v, x0, x1, a, b, c, d: (n, v, [(x0, a), (x1, b), (x1, d), (x0, c)])
HALL = [Q('l_mid1', 0, 406, 415, 690, 688.5, 745, 744), Q('l_mid2', .84, 433, 445, 685, 683, 743, 741), Q('l_mid3', .84, 461.5, 475, 680, 678, 740, 738), Q('l_mid4', 0, 492.5, 506, 675, 673, 737, 735), Q('l_mid5', 0, 525, 540, 669, 667, 735, 732), Q('l_mid6', .92, 559.5, 574.5, 663, 661, 731, 728), Q('l_mid7', .92, 598, 617, 657, 654, 727, 724), Q('l_mid8', 0, 639.5, 659.5, 650, 647, 723, 720), Q('l_mid9', .95, 683, 705.5, 642, 639, 719, 716),
        Q('l_low1', 0, 406, 415, 780, 779, 834, 833), Q('l_low2', .92, 560.5, 575, 769, 768, 836, 835), Q('l_low3', 0, 598.5, 617.5, 767, 766, 836, 836), Q('l_small1', 0, 338, 344, 783, 782, 801, 800), Q('l_small2', 0, 360, 367, 782, 781, 812, 812), Q('l_small3', 0, 436, 445, 778, 777, 797, 796), Q('l_small4', 0, 465, 471, 776, 775, 796, 795), Q('l_small5', 0, 528.5, 540, 772, 771, 794, 793), Q('l_small6', 0, 687.5, 704.5, 760, 759.5, 787, 786.5),
        Q('l_attic1', 0, 338, 343, 639, 638, 660, 659), Q('l_attic2', 0, 360.5, 366, 633, 632, 655, 654), Q('l_attic3', 0, 734.5, 751, 538, 534.5, 570, 566), Q('l_up1', 0, 406, 414, 623, 621, 657, 657), Q('l_up2', 0, 434, 443, 618, 616, 652, 650), Q('l_up3', 0, 463.5, 473, 610, 607, 645, 644), Q('l_up4', 0, 494.5, 505, 603, 600, 639, 637), Q('l_up5', 0, 527, 538, 596, 593, 633, 631), Q('l_up6', 0, 563, 574, 586, 582, 625, 623), Q('l_up7', 0, 601, 616, 577, 574, 618, 616), Q('l_up8', 0, 643.5, 659, 566, 563, 610, 606), Q('l_up9', 0, 687, 705, 555, 551, 599, 597),
        Q('r_mid1', .95, 966.5, 991, 640, 643.5, 716, 720), Q('r_mid2', .92, 1016, 1037.5, 648, 652, 720, 725), Q('r_mid3', 0, 1061.5, 1081, 656, 660, 725, 730), Q('r_mid4', .88, 1104, 1121, 664, 667, 731, 734), Q('r_mid5', .88, 1142, 1157, 671, 674, 734, 738), Q('r_mid6', 0, 1177, 1190, 677, 680, 738, 741), Q('r_mid7', 0, 1209.5, 1221.5, 683, 686, 742, 745), Q('r_mid8', .82, 1239.5, 1251, 689, 691, 744, 747), Q('r_mid9', 0, 1270.5, 1278.5, 694, 695, 748, 750),
        Q('r_low1', 0, 1061, 1080, 767, 768, 836, 837), Q('r_low2', .92, 1104, 1119.5, 770, 771, 836, 836), Q('r_low3', 0, 1270, 1277.5, 782, 783, 834, 836), Q('r_small1', 0, 967.5, 986.5, 760, 761.5, 787, 788), Q('r_small2', 0, 1238.5, 1248, 779, 780, 799, 799.5), Q('r_small3', 0, 1318.5, 1324.5, 784, 785, 814, 814), Q('r_small4', 0, 1340.5, 1346, 785, 786, 802, 803),
        Q('r_attic1', 0, 917, 935.5, 533, 537, 566, 570), Q('r_attic2', 0, 1319.5, 1325.5, 640, 641, 661, 662), Q('r_attic3', 0, 1341.5, 1347.5, 646, 647, 667, 668), Q('r_up1', 0, 967, 988, 552, 556, 598, 600), Q('r_up2', 0, 1016, 1034, 565, 568, 607, 611), Q('r_up3', 0, 1062, 1077, 578, 580, 616, 620), Q('r_up4', 0, 1105.5, 1117, 587, 590, 627, 629), Q('r_up5', 0, 1144, 1155, 599, 600, 635, 637), Q('r_up6', 0, 1178, 1189, 607, 609, 642, 644), Q('r_up7', 0, 1210, 1220, 615, 617, 650, 652), Q('r_up8', 0, 1242, 1250, 624, 625, 656, 658), Q('r_up9', 0, 1271, 1279, 630, 632, 663, 664),
        Q('l_gable1', 0, 461, 471.5, 519, 516, 556, 553), Q('l_gable2', 0, 487.5, 499.5, 510, 506, 546, 543), Q('l_gable3', 0, 518, 531, 499, 495, 538, 534), ('l_gable4', 0, [(488, 477), (488, 455), (491, 444), (495, 441), (499, 446), (499.5, 472)]), Q('r_gable1', 0, 1137, 1151.5, 498, 503, 540, 543), Q('r_gable2', 0, 1167.5, 1181, 509, 513, 549, 552), Q('r_gable3', 0, 1196, 1209, 521, 524, 558, 561), ('r_gable4', 0, [(1168, 481), (1168, 452), (1171, 447), (1175, 449), (1179, 458), (1180, 484)])]
# tenements: x0, y0, x1, y1, evening level
HOUSES = {'a': [(19, 612, 25, 621, 0), (4, 637, 12.5, 652, .6), (32, 641, 42.5, 656, 0), (11, 678, 23.5, 697, 0), (38, 681, 50, 700, .7), (68, 685, 80, 704, 0), (10, 718, 21, 740, .74), (37, 720, 49, 742, 0), (67, 723, 78, 745, .7), (8, 763, 20.5, 787, 0), (35, 765, 47.5, 789, .74), (65, 767, 77.5, 791, 0)],
          'b': [(144, 632, 151, 647, .55), (129, 661, 138.5, 674, 0), (152, 666, 161, 677, 0), (107, 689, 118, 707, .7), (128, 692, 139, 709, 0), (149, 694, 160, 712, .68), (168, 697, 177, 714, 0), (107, 726, 117.5, 748, 0), (127, 729, 137.5, 751, .74), (148, 731, 158, 752, 0), (167, 733, 177, 753, .7), (105, 769, 115.5, 791, .72), (126, 771, 137, 793, 0), (147, 772, 157, 793, 0), (166, 773, 176, 794, .66)],
          'c': [(205.5, 677, 213, 688, 0), (199, 702, 204.5, 716, .6), (214, 704, 223.5, 718, 0), (202, 735, 213, 754, 0), (223, 737, 233.5, 755, .72), (202, 772, 212.5, 793, .7), (223, 773, 233.5, 795, 0)],
          'd': [(276, 686, 281, 693, 0), (274, 704, 281.5, 715, .6), (253.5, 735, 263, 753, .7), (273, 737, 282.5, 755, 0), (292, 739, 300, 755, 0), (253, 773, 262.5, 794, 0), (272.5, 774, 281.5, 796, .72), (291, 775, 300, 796, .66)],
          'e': [(1413.5, 687, 1422, 699, .55), (1396, 724, 1409.5, 743, 0), (1429, 724, 1442.5, 743, .72), (1396, 767, 1410, 790, .74), (1429, 767, 1442.5, 790, 0), (1396.5, 819, 1410.5, 843, 0), (1430, 819, 1444, 843, .9)],
          'f': [(1487, 686, 1496.5, 699, 0), (1471, 723, 1484.5, 742, .7), (1501, 723, 1514.5, 742, 0), (1471, 767, 1484.5, 790, 0), (1501, 767, 1515, 790, .72), (1503, 818, 1516.5, 842, .6)],
          'g': [(1559, 681, 1568.5, 694, .6), (1583.5, 681, 1592.5, 694, 0), (1540, 719, 1553.5, 740, .7), (1569, 719, 1582, 740, 0), (1598, 719, 1611, 740, .72), (1540, 765, 1553.5, 790, 0), (1569, 765, 1581.5, 790, .74), (1598, 765, 1611, 790, 0), (1541, 818, 1554, 843, 0), (1600, 818, 1612, 843, .9)],
          'h': [(1646, 658, 1658, 682, 0), (1645.5, 712, 1658, 738, .72), (1646, 760, 1658.5, 786, 0)]}
arch = lambda x0, y0, x1, y1: [(x0, y1)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + (x1 - x0) / 2 * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x1, y1)]
# shop doors of the left row: outline, centre of the double door, transom row, half width of the wood
SHOPS = [('a_shop1', .5, (9, 809, 34, 838), 21.8, 824, 1.8), ('a_shop2', 0, (60, 812, 80, 838), 70, 824, 1.6), ('b_shop1', .55, (108.5, 814, 127.5, 847), 117.5, 826.5, 1.6), ('b_shop2', .5, (150, 815, 168, 847), 159, 826.5, 1.6), ('c_shop', 0, (214, 815, 231, 843), 222.6, 826, 1.5), ('d_shop1', .5, (255, 815, 273, 843), 264, 826.5, 1.6), ('d_shop2', 0, (283, 816, 299.5, 843), 291, 826.5, 1.6)]
WIN = [(n, v, p) for n, v, p in HALL] + [(f'{k}_{i + 1}', r[4], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]) for k, v in HOUSES.items() for i, r in enumerate(v)] + [(n, v, arch(*r)) for n, v, r, *_ in SHOPS]
# lantern glass: id, centre x, top, bottom, half width at the top and bottom, reach of its light, foot row
LAMPS = [('hall_left', 313.3, 774.5, 784.5, 3.5, 2.6, .55, 853), ('hall_portal', 515.2, 765.5, 777.5, 5.2, 3.6, .85, 863), ('hall_right', 1371.2, 781, 788.5, 3.4, 2.4, .5, 851), ('east_1a', 1413.6, 812, 817.5, 2.7, 2.2, .5, 851), ('east_1b', 1424.6, 811.5, 816.5, 2.9, 2.2, .5, 851), ('east_2a', 1608.6, 800, 806.5, 3.6, 2.8, .62, 851), ('east_2b', 1623, 800, 806.5, 3.6, 2.8, .62, 851)]
FOOTX = ([0, 299, 300, 420, 560, 700, 830, 960, 1100, 1250, 1384, 1385, 1671], [851, 851, 852, 857, 861, 865.5, 869, 864, 859.5, 856, 852, 851, 851])
EAVES = ([296, 415, 550, 700, 800, 830, 862, 930, 1000, 1100, 1200, 1388], [628, 594, 555, 512, 484, 497, 490, 513, 530, 556, 581, 640])      # top of the walls, under the gutter
TURRET = [(828, 253), (833, 253), (836, 290), (838, 300), (836, 305), (848, 308), (853, 322), (850, 330), (850, 364), (873, 388), (871, 401), (865, 404), (863, 474), (859, 498), (804, 498), (801, 474), (801, 402), (795, 396), (795, 384), (811, 365), (811, 330), (808, 322), (812, 310), (825, 305), (822, 298), (826, 288)]
GABLE_L = [(447, 574), (447, 497), (479, 480), (478, 430), (470, 422), (492, 395), (525, 407), (521, 421), (535, 449), (541, 446), (542, 429), (545, 429), (546, 446), (551, 449), (557, 462), (553, 482), (583, 500), (541, 545), (500, 558)]
GABLE_R = [(1125, 554), (1122, 463), (1146, 452), (1155, 436), (1156, 418), (1143, 413), (1158, 407), (1168, 388), (1177, 388), (1179, 400), (1200, 429), (1192, 440), (1200, 470), (1211, 486), (1211, 471), (1218, 471), (1218, 494), (1229, 505), (1221, 512), (1221, 584), (1160, 564)]
TURRET_ARCHES = [[(805, 436), (805, 404), (809, 400), (814, 402), (814.5, 434)], [(824, 431.5), (824, 403), (827, 398), (831, 396.5), (835, 398), (838.5, 403), (838.5, 431.5)], [(847.5, 434), (847.5, 403), (851, 399.5), (854.5, 402), (856.5, 408), (856.5, 436)], [(828, 356), (828, 335), (831.5, 331), (835.5, 335), (835.5, 356)]]


def panes(lu, p, hi, lo, n=48):
    """Straight panes: the outline is unrolled to a square, bars are its bright rows and columns; reflections on the glass and ragged threshold edges do not matter."""
    (x0, a), (x1, b), (_, d), (_, e) = p; u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(2 * n) + .5) / (2 * n)); xs, t, bo = x0 + u * (x1 - x0), a + u * (b - a), e + u * (d - e); q = ndi.map_coordinates(lu, [t + v * (bo - t) - .5, xs - .5], order=1, mode='nearest')
    col, row = np.median(q, 0), np.median(q, 1); U = (X - x0) / (x1 - x0); T = a + U * (b - a); V = (Y - T) / np.maximum(e + U * (d - e) - T, 1); f = lambda k, w, m: ss(hi, lo, np.interp(w.ravel(), (np.arange(m) + .5) / m, k)).reshape(H, W); return area(p) * f(col, U, n) * f(row, V, 2 * n)


def windows(c, body):
    """Everything inside an outline is glass, reflections of brick and sky included, except the pale frames and bars; the unframed upper windows and the shops count only their dark panes."""
    lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .6); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; hall = {h[0] for h in HALL}; shops = {s[0]: s for s in SHOPS}
    for n, level, p in WIN:
        a = area(p); s = np.s_[max(int(min(q[1] for q in p)) - 1, 0):int(max(q[1] for q in p)) + 2, max(int(min(q[0] for q in p)) - 1, 0):min(int(max(q[0] for q in p)) + 2, W)]; q = lu[s]
        if n in hall: own = a[s] * (ss(74, 54, q) if '_up' in n else ss(96, 72, q) if 'gable' in n else panes(lu, p, 146, 124)[s])
        elif n in shops:
            _, _, (x0, y0, x1, y1), cx, ty, b = shops[n]; x, y = X[s], Y[s]; ax, r = (x0 + x1) / 2, (x1 - x0) / 2; inner = lambda t: np.where(y < y0 + r, ss(0, 1, r - t - np.hypot(x - ax, y - y0 - r) + .5), ss(0, 1, r - t - abs(x - ax) + .5))
            own = inner(1.3) * ss(.9, 1.7, abs(y - ty)) * np.where(y > ty, ss(b - .5, b + .5, abs(x - cx)) * inner(2.6), 1) * ss(y1 + .5, y1 - .5, y) * ss(150, 118, q)
        else: med = np.median(q[a[s] > .5]); lim = np.clip(med + 20, 98, 146); own = panes(lu, p, lim + 18, lim)[s]
        own = own * (1 - body[s]); lab, k = ndi.label(own > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 4)), np.ones((3, 3))); own = own * keep
        m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level); per[n] = dict(level=level, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def zones(main):
    """Lit parts of the hall, one owner per pixel: corner turret, gables, walls, tower; what is left are the slopes and the two far turrets."""
    tur = area(TURRET); gab = np.maximum(area(GABLE_L), area(GABLE_R)) * (1 - tur); wall = ss(-1, 1, Y - np.interp(X, *EAVES)) * (1 - tur) * (1 - gab)
    skirt = np.interp(X, [700, 712, 808, 850, 903, 915], [388, 385, 350, 346, 368, 372]); tow = ((X > 698) & (X < 914)) * ss(1, -1, Y - skirt) * (1 - tur); far = ((X < 336) | (X > 1346)) * (1 - wall); far = far * ((Y < np.interp(X, [290, 300, 336], [640, 622, 585])) & (X < 337) | (X > 1346) & (Y < np.interp(X, [1346, 1372, 1392], [590, 625, 640])))
    return {k: v * main for k, v in dict(turret=tur, gable=gab, wall=wall, tower=tow, far=far * (1 - wall)).items()}


def flood(c, main):
    lu = c @ L; z = zones(main); foot = np.interp(X, *FOOTX); eave = np.interp(X, *EAVES); h = np.clip(foot - Y, 0, None); rise = lambda d, dist, lo, hi: lo + (hi - lo) * np.exp(-np.clip(d, 0, None) / dist); left = X < 830
    # fittings stand in the paving between the pilaster bays, so the pools follow the perspective of each wall
    bay = np.where(left, np.interp(X, [300, 340, 390, 425, 453, 484, 516, 551, 588, 628, 672, 720, 762, 830], np.arange(14)), np.interp(X, [830, 900, 945, 1000, 1048, 1092, 1134, 1168, 1200, 1233, 1262, 1290, 1335, 1384], np.arange(14)))
    fix = 1 + .24 * np.cos(2 * np.pi * bay) * np.exp(-((h - 45) / 130) ** 2); far = np.where(left, np.interp(X, [300, 830], [.74, 1]), np.interp(X, [830, 1384], [.92, .68])); start = .50 + .50 * ss(-2, 30, h)
    wall = rise(h, 170, .20, .76) * fix * far * start; gab = rise(eave - 6 - Y, 110, .40, .70); tur = rise(500 - Y, 150, .46, .72) * np.where(X > 838, .82, 1)
    side = np.where(X < 808, .90, 1.) * (1 - .22 * np.exp(-((X - 808) / 5) ** 2) * (Y > 205)); tow = rise(385 - Y, 230, .66, .92) * side
    e = wall * z['wall'] + gab * z['gable'] + tur * z['turret'] + tow * z['tower'] + .30 * z['far']; roof = np.clip(main - sum(z.values()), 0, 1); near = np.exp(-((X - 808) / 150) ** 2) * np.exp(-np.clip(Y - 350, 0, None) / 55); e = e + roof * (.05 + .20 * near)
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); return np.clip(e * np.clip(1 + .022 * v, .76, 1.18), 0, .93) * main, z


def street(back, main, paving):
    """Pools of the lamps on walls and paving; the lit walls also brighten the square in front of them."""
    w, g, foot = np.zeros((H, W)), np.zeros((H, W)), np.interp(X, *FOOTX)
    for _, x, y0, y1, _, _, k, base in LAMPS: w = w + .60 / (1 + ((X - x) / (66 * k)) ** 2 + ((Y - y1 - 6) / (72 * k)) ** 2) ** 1.4; g = g + .62 / (1 + ((X - x) / (96 * k)) ** 2 + ((Y - base - 3) / (15 * k)) ** 2) ** 1.3
    hall = .44 * np.exp(-np.clip(Y - foot, 0, None) / 34) * ss(270, 400, X) * ss(1420, 1290, X); return (1 - np.exp(-1.15 * w)) * np.maximum(back, .55 * main), (1 - np.exp(-1.2 * (g + hall))) * paving


def build(base, pl, paving):
    c = base[..., :3]; none = np.zeros((H, W)); w, lit, per = windows(c, none); lm = [area([(x - a, y0), (x + a, y0), (x + b, y1), (x - b, y1)]) * ss(60, 105, c @ L) for _, x, y0, y1, a, b, _, _ in LAMPS]; l = np.maximum.reduce(lm); f, z = flood(c, pl['main']); sw, sg = street(pl['back'], pl['main'], paving)
    lu = (c @ L)[..., None]; core = np.maximum.reduce([area(p) for p in TURRET_ARCHES]) * pl['main']; core = ndi.gaussian_filter(core, .5); rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .7)[..., None]; pale = ss(34, 14, rb)
    brick = c * [1.50, 1.26, .62] + [15, 9, 0]; stone = lu * np.array([1.42, 1.02, .54]) + [10, 4, 0]; fl = brick * (1 - pale) + stone * pale; fl[..., 1] = np.minimum(fl[..., 1], (.74 - .04 * pale[..., 0]) * fl[..., 0]); fl = fl * np.minimum(1, 244 / np.maximum(fl[..., :1], 1))      # weathered stone and clipped highlights would turn green
    frame = np.clip(1.9 * ndi.gaussian_filter(ndi.grey_dilation(lit, (3, 3)), .8), 0, 1) * ss(110, 150, c @ L); f = f * (1 - .55 * frame)      # bars in front of a lit room are seen against the light
    inside = np.array([255, 214, 140]) * (.74 + .26 * np.clip(lu / 90, 0, 1))                                     # lamps stand inside the turret, its back wall is seen through the arches
    parts = [(core * np.where(Y > 390, .92, .60), inside), (f, fl), (sw, c * [1.24, 1.0, .66] + [10, 5, 0]), (sg, c * [1.34, 1.02, .62] + [12, 6, 0])]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + (col * (a * (1 - tot))[..., None]); tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .95) * (1 - l) * (1 - .85 * w) * base[..., 3] / 255.; a[a < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for (_, _, _, _, t, b, _, _), q in zip(LAMPS, lm): lp = lp + .55 * g(q, .5 * b) + .75 * g(q, 1.6 * b) + 1.9 * g(q, 4.2 * b)
    wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .26 * g(core * (Y > 390), 5) + .16 * g(core, 14); fh = .045 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 206, 134] + wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 196, 120]) / s, ga * 255]); return w * (1 - l), l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {v[0]: dict(center_xy=[v[1], round((v[2] + v[3]) / 2, 1)], mask_pixels=int((z > .5).sum())) for v, z in zip(LAMPS, lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

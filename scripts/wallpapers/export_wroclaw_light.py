#!/usr/bin/env python3
"""Wroclaw Old Town Hall LIGHT: leaded glazing without tracery and bars, four street lanterns, warm floodlit east facade, bay window, gable, south wing and tower, light on the paving, soft glow; registered to BASE V2.

The arrangement is the project's own: beams rise from the square along the walls, from the cornice up the gable and from the roof up the tower.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
# glazing of the hall, measured on 5x crops: id, evening level (0 = dark), outline
HALL = [('s_up1', 0, [(257, 675), (259, 663), (262, 666), (264, 690), (264, 719), (257, 720)]), ('s_up2', 0, [(280, 672), (284, 656), (288, 661), (290, 675), (290, 715), (281, 717)]), ('s_up3', 0, [(309, 668), (313, 650), (317, 655), (319.5, 668), (319.5, 711), (310, 714)]),
        ('s_up4', 0, [(340, 665), (344, 641), (348, 649), (351, 664), (351, 706), (341, 709)]), ('s_up5', 0, [(374, 655), (380, 633), (384, 643), (387, 660), (387, 702), (375, 706)]), ('s_up6', 0, [(423, 650), (430, 617), (436, 628), (440, 650), (440, 692), (425, 697)]),
        ('s_up7', 0, [(499, 635), (506, 600), (514, 611), (519.5, 633), (519.5, 680), (501, 685)]), ('s_up8', 0, [(571, 630), (580, 583), (588, 593), (595.5, 613), (596, 669), (574, 676)]), ('s_up9', 0, [(633, 615), (643, 569), (652, 576), (660, 598), (661, 660), (637, 668)]), ('s_up10', 0, [(743, 600), (750, 556), (758, 547), (767, 556), (774.5, 580), (775, 645), (745, 651)]),
        ('s_low1', 0, [(255, 760), (262, 760), (262, 799), (255, 799)]), ('s_low2', 0, [(279, 758), (288.5, 758), (288.5, 798), (279, 798)]), ('s_low3', 0, [(306, 755), (317, 755), (317, 796), (306, 796)]), ('s_low4', 0, [(336, 752), (349.5, 752), (349.5, 795), (336, 795)]), ('s_low5', 0, [(369, 748), (384, 748), (384, 795), (369, 795)]),
        ('s_low6', 0, [(427, 741), (443, 741), (443, 792), (427, 792)]), ('s_low7', 0, [(498, 736), (515, 736), (515, 790), (498, 790)]), ('s_low8', 0, [(570, 729), (591.5, 729), (591.5, 789), (570, 789)]), ('s_low9', 0, [(632, 724), (657, 724), (657, 787), (632, 787)]), ('s_low10', 0, [(734, 718), (764, 718), (764, 784), (734, 784)]), ('s_low11', 0, [(857, 744), (878, 744), (878, 783), (857, 783)]),
        ('bay_left', 1., [(873, 545), (876, 529), (897, 523), (906, 527), (906, 616), (876, 622)]), ('bay_right', 1., [(921, 530), (930, 525), (965, 530), (967, 540), (966, 620), (922, 618)]),
        ('e_up1', 0, [(1066, 545), (1072, 522), (1088, 508), (1102, 518), (1112, 548), (1113, 633), (1066, 631)]), ('e_up2', 0, [(1184, 565), (1188, 540), (1203, 520), (1218, 531), (1228, 563), (1229, 641), (1184, 639)]), ('e_up3', 0, [(1282, 565), (1288, 550), (1300, 533), (1312, 546), (1320, 573), (1320, 650), (1283, 648)]),
        ('e_low1', 0, [(991, 744), (1013, 744), (1013, 782), (991, 782)]), ('e_low2', 0, [(1069, 715), (1113, 715), (1113, 779), (1069, 779)]), ('e_low3', 0, [(1288, 722), (1322, 722), (1322, 782), (1289, 782)]), ('e_low4', 0, [(1358, 754), (1372, 754), (1372, 787), (1358, 787)]),
        ('dormer1a', 0, [(652, 472), (659, 471), (659, 507), (652, 509)]), ('dormer1b', 0, [(664, 470), (671, 468), (671, 503), (664, 505)]), ('dormer2a', .5, [(774, 434), (782, 431), (782, 466), (774, 469)]), ('dormer2b', .5, [(787, 429), (796, 426), (796, 462), (787, 464)]), ('gable', 0, [(1185, 342), (1199, 345), (1199, 361), (1185, 358)]), ('tower1', 0, [(689, 330), (692, 321), (697, 323), (699, 332), (699, 358), (689, 356)]), ('tower2', 0, [(662, 368), (666, 361), (671, 368), (671, 378), (662, 379)])]
# houses: id, x0, y0, x1, y1, level
HOUSES = [('a_attic', 27, 577, 39, 594, 0), ('a_top1', 10, 613, 25, 634, .6), ('a_top2', 40, 616, 54.5, 636, 0), ('a_mid1', 0, 658, 7.5, 685, 0), ('a_mid2', 22, 660, 39, 688, .72), ('a_mid3', 52, 663, 68, 690, 0), ('a_up1', 0, 712, 8, 743, .7), ('a_up2', 20, 713, 38, 745, 0), ('a_up3', 50, 715, 67, 746, .75), ('a_shop1', 0, 771, 15.5, 833, 0), ('a_shop2', 39, 772, 64, 833, .55),
          ('b_oval', 127, 589, 136, 601, 0), ('b_attic', 124, 615, 138, 633, .6), ('b_mid1', 96, 660, 111, 686, 0), ('b_mid2', 123, 662, 138, 688, .7), ('b_mid3', 150, 664, 164, 690, 0), ('b_up1', 95, 714, 110, 746, .74), ('b_up2', 123, 715, 138, 748, 0), ('b_up3', 150, 717, 164, 749, .68), ('b_shop1', 98, 773, 125, 833, .55), ('b_shop2', 138, 774, 163, 833, 0),
          ('c_attic', 216, 629, 229, 647, 0), ('c_mid1', 191, 671, 205, 697, .7), ('c_mid2', 215, 673, 229, 699, 0), ('c_up1', 190, 722, 204, 751, 0), ('c_up2', 215, 723, 229, 752, .72), ('c_shop', 190, 777, 219, 832, .5),
          ('d_attic', 1465, 534, 1478, 556, 0), ('d_top1', 1455, 578, 1466, 597, .55), ('d_top2', 1485, 573, 1497, 592, 0), ('d_a1', 1434, 620, 1447, 643, 0), ('d_a2', 1458, 617, 1471, 641, .68), ('d_a3', 1485, 613, 1499, 638, 0), ('d_a4', 1512, 610, 1526, 634, 0), ('d_b1', 1435, 668, 1448, 696, .72), ('d_b2', 1459, 666, 1473, 694, 0), ('d_b3', 1486, 663, 1500, 692, 0), ('d_b4', 1513, 660, 1528, 690, .74),
          ('d_c1', 1436, 722, 1449, 751, 0), ('d_c2', 1460, 720, 1474, 750, .7), ('d_c3', 1487, 718, 1501, 749, .7), ('d_c4', 1514, 716, 1530, 748, 0), ('d_shop1', 1445, 778, 1470, 834, .55), ('d_shop2', 1499, 777, 1525, 834, 0),
          ('e_attic', 1633, 506, 1646, 522, 0), ('e_top1', 1614, 545, 1628, 568, .6), ('e_top2', 1651, 539, 1667, 563, 0), ('e_a1', 1563, 603, 1580, 630, 0), ('e_a2', 1602, 598, 1619, 626, .7), ('e_a3', 1638, 593, 1655, 621, 0), ('e_b1', 1564, 656, 1580, 684, .72), ('e_b2', 1604, 652, 1621, 682, 0), ('e_b3', 1641, 648, 1657, 678, .7), ('e_c1', 1567, 712, 1583, 744, 0), ('e_c2', 1607, 710, 1623, 742, .72), ('e_c3', 1642, 707, 1659, 740, 0), ('e_shop1', 1563, 773, 1591, 836, 0), ('e_shop2', 1623, 771, 1657, 836, 0)]
WIN = [(n, v, p) for n, v, p in HALL] + [(n, v, [(a, b), (c, b), (c, d), (a, d)]) for n, a, b, c, d, v in HOUSES]
# arched shop fronts: centre of the double door, transom row, half width of the wood
SHOPS = dict(a_shop1=(-9, 791, 2.4), a_shop2=(50.6, 791, 2.4), b_shop1=(111, 792, 2.6), b_shop2=(151, 792, 2.4), c_shop=(204, 793, 2.6), d_shop1=(1458.6, 795, 2.2), d_shop2=(1514, 795, 2.2), e_shop1=(1578, 791, 3), e_shop2=(1640.5, 791, 3))
# lantern glass: id, centre x, top, bottom, half width top, bottom; foot row
LAMPS = [('lamp1', 252.3, 729.5, 746.5, 7.6, 4.6, 843), ('lamp2', 421.4, 708.5, 727.5, 9.2, 5.6, 848), ('lamp3', 810.3, 674, 698, 12.0, 7.2, 861), ('lamp4', 1394.7, 698, 717.5, 11.4, 6.6, 852)]
FOOTX = ([0, 235, 241, 320, 400, 470, 560, 640, 720, 800, 860, 950, 1080, 1300, 1335, 1405, 1425, 1671], [835, 835, 838, 838, 840, 842, 844, 847, 849, 851, 853, 853, 850, 850, 847, 846, 837, 840])
EAVES = ([240, 290, 392, 455, 670, 812, 845, 1005, 1035, 1150, 1250, 1360, 1405], [640, 626, 596, 577, 517, 474, 467, 470, 462, 485, 494, 510, 520])      # top of the walls
GABLE = [(1184, 104), (1196, 112), (1364, 508), (1250, 494), (1150, 484), (1035, 466), (1030, 452)]
BAY = [(846, 466), (910, 452), (1006, 470), (1008, 520), (1006, 690), (965, 735), (944, 852), (890, 852), (888, 735), (846, 690)]
COPPER_BAY = [(905, 300), (912, 300), (918, 335), (921, 349), (930, 371), (947, 400), (965, 430), (990, 458), (1008, 472), (980, 463), (910, 452), (845, 468), (866, 446), (884, 415), (897, 375), (903, 340)]
# pinnacles of the stepped flank in front of the slope; right of x 1133 all masonry outside the gable belongs to them
PINS = [[(994, 326), (999, 326), (1002.5, 331), (1001, 338), (1002, 350), (1005, 365), (1005, 402), (1018, 403), (1018, 470), (985, 470), (985, 403), (978, 403), (991, 401), (991, 365), (994, 350), (994, 338), (990.5, 332)],
        [(1020, 272), (1025, 272), (1029, 278), (1026, 287), (1028, 300), (1031, 318), (1031, 351), (1039, 353), (1036, 440), (1030, 462), (1017, 470), (1012, 353), (1015, 351), (1015, 318), (1019, 300), (1020, 287), (1016, 280)],
        [(1045, 145), (1055, 145), (1055, 200), (1058, 225), (1060, 240), (1061, 293), (1068, 295), (1068, 300), (1064, 330), (1062, 372), (1050, 395), (1040, 420), (1036, 440), (1036, 300), (1034, 294), (1041, 293), (1042, 240), (1044, 222), (1045, 200)],
        [(1073, 243), (1078, 243), (1080, 250), (1078, 258), (1081, 275), (1081, 319), (1085, 321), (1085, 325), (1070, 355), (1064, 330), (1066, 320), (1070, 318), (1070, 275), (1073, 258), (1071, 250)],
        [(1094, 190), (1098, 190), (1101, 201), (1098, 210), (1101, 222), (1103, 235), (1103, 269), (1106, 271), (1104, 285), (1090, 300), (1086, 322), (1083, 320), (1088, 271), (1091, 268), (1091, 235), (1092, 222), (1094, 210), (1091, 201)],
        [(1117, 133), (1126, 133), (1130, 215), (1132, 220), (1112, 262), (1106, 270), (1103, 228), (1115, 220)]]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def area(p, k=6):
    x, y = [q[0] for q in p], [q[1] for q in p]; x0, y0 = max(int(min(x)) - 1, 0), max(int(min(y)) - 1, 0); x1, y1 = min(int(max(x)) + 2, W), min(int(max(y)) + 2, H)
    im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((u - x0) * k, (v - y0) * k) for u, v in p], fill=255); m = np.zeros((H, W)); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.; return m


def windows(c, body):
    """Dark grey panes inside measured outlines. Tracery, mullions and bars are lighter, reveals and shop doors are brown: both stay out."""
    lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .6); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, p in WIN:
        a = area(p); s = np.s_[max(int(min(q[1] for q in p)) - 1, 0):int(max(q[1] for q in p)) + 2, max(int(min(q[0] for q in p)) - 1, 0):min(int(max(q[0] for q in p)) + 2, W)]; q = lu[s]; hall = n in {h[0] for h in HALL}; shop = 'shop' in n
        if hall: grille = 'low' in n; own = a[s] * ss(*((100, 72) if grille else (128, 104)), q) * ss(40 if grille else 33, 28 if grille else 20, rb[s])
        else: med = np.median(q[a[s] > .5]); lim = max(med + 34, 112); own = a[s] * ss(lim + 24, lim, q) * ss(*((22, 10) if shop else (52, 36)), rb[s])
        if shop:                                                                    # wood is as dark as the glass: the frame is drawn from its measured axis
            cx, ty, b = SHOPS[n]; x, y = X[s], Y[s]; top = min(v[1] for v in p); x0, x1 = p[0][0], p[1][0]; ax, r = (x0 + x1) / 2, (x1 - x0) / 2; inner = lambda t: np.where(y < top + r, ss(0, 1, r - t - np.hypot(x - ax, y - top - r) + .5), ss(0, 1, r - t - abs(x - ax) + .5))
            own = inner(1.6) * ss(1.2, 2.2, abs(y - ty)) * np.where(y > ty, ss(b - .5, b + .5, abs(x - cx)) * inner(2.6), 1) * ss(820, 818, y) * ss(150, 118, q)
        own = own * (1 - body[s]); lab, k = ndi.label(own > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 5)), np.ones((3, 3))); own = own * keep
        m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level); per[n] = dict(level=level, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def zones(c, main):
    """Lit parts of the hall: tower brick, tower copper, gable, bay window with its copper roof, walls, slopes."""
    eaves = np.interp(X, *EAVES); tower = (X > 590) & (X < 740) & (Y < 400) & (Y < np.interp(X, [590, 720, 740], [402, 354, 345])); gable, bay, cop = area(GABLE), area(BAY), area(COPPER_BAY); wall = ss(-1, 1, Y - eaves) * (1 - bay); pin = main * ~tower * (1 - gable) * (1 - wall) * (1 - bay) * (1 - cop)
    own = ndi.gaussian_filter(np.maximum.reduce([area(p) for p in PINS] + [(X > 1133) * 1.]), .8); stone = pin * own; up = pin * (1 - own); return dict(tower=tower * main, gable=gable * main, bay=bay * main, cop=cop * main * (1 - bay), wall=wall * main * (1 - gable), stone=stone, roof=up)


def flood(c, main):
    lu = c @ L; z = zones(c, main); foot = np.interp(X, *FOOTX); h = np.clip(foot - Y, 0, None); rise = lambda d, dist, lo, hi: lo + (hi - lo) * np.exp(-np.clip(d, 0, None) / dist); east = X > 846
    fix = np.where(east, 1 + .10 * np.cos(2 * np.pi * (X - 1040) / 109), 1 + .12 * np.cos(2 * np.pi * np.interp(X, [240, 460, 672, 846], [0, 3.5, 6, 7.5]))); fade = .55 + .45 * ss(0, 60, h) * 1. + .45 * np.exp(-h / 30)
    wall = np.where(east, rise(h, 210, .46, .82), rise(h, 150, .26, .66) * np.interp(X, [240, 846], [.82, 1.])) * (1 + (fix - 1) * np.exp(-h / 260)) * np.clip(fade, 0, 1)
    bay = rise(h - 110, 170, .62, .92) * (.80 + .20 * ss(850, 915, X) + .0) * np.where(X > 978, .86, 1); gab = rise(np.interp(X, [1035, 1150, 1364], [464, 485, 508]) - Y, 230, .48, .80); tow = np.where(Y < 283, rise(283 - Y, 120, .46, .80), rise(400 - Y, 80, .50, .74)) * (.74 + .26 * ss(590, 650, X) * ss(722, 690, X) + .0)
    e = wall * z['wall'] + bay * z['bay'] + gab * z['gable'] + tow * z['tower'] + .46 * z['cop'] + z['stone'] * rise(470 - Y, 200, .26, .50) + z['roof'] * .13; v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); return np.clip(e * np.clip(1 + .022 * v, .76, 1.18), 0, .92) * main, z


def street(back, main, paving):
    """Pools of the lanterns on walls and paving, the glow of the lit walls on the square in front of them."""
    w, g, foot = np.zeros((H, W)), np.zeros((H, W)), np.interp(X, *FOOTX)
    for i, (_, x, y0, y1, a, _, base) in enumerate(LAMPS): k = a / 9.; w = w + .72 / (1 + ((X - x) / (52 * k)) ** 2 + ((Y - y1 - 8) / (62 * k)) ** 2) ** 1.4; g = g + .85 / (1 + ((X - x) / (74 * k)) ** 2 + ((Y - base - 2) / (13 * k)) ** 2) ** 1.3
    hall = (.24 + .22 * ss(780, 900, X)) * np.exp(-np.clip(Y - foot, 0, None) / 36) * ss(215, 330, X) * ss(1470, 1360, X); return (1 - np.exp(-1.15 * w)) * np.maximum(back, .55 * main), (1 - np.exp(-1.2 * (g + hall))) * paving


def build(base, pl, paving):
    c = base[..., :3]; metal = pl['front'] * (1 - paving); w, lit, per = windows(c, metal); lm = [area([(x - a, y0), (x + a, y0), (x + b, y1), (x - b, y1)]) * ss(52, 84, c @ L) * metal for _, x, y0, y1, a, b, _ in LAMPS]; l = np.maximum.reduce(lm); f, z = flood(c, pl['main']); sw, sg = street(pl['back'], pl['main'], paving)
    # brick under warm lamps keeps its red; pale plaster and copper take less yellow, so they do not turn orange
    pale = ss(120, 190, c @ L)[..., None] * z['gable'][..., None]; cool = (np.maximum(z['cop'], z['tower'] * ss(14, 2, c[..., 0] - c[..., 1])))[..., None]; warm = np.array([1.30, 1.10, .80]) * (1 - pale) * (1 - cool) + np.array([1.05, .93, .74]) * pale + np.array([1.12, 1.08, .92]) * cool
    parts = [(f, c * warm + [8, 4, 0]), (sw, c * [1.24, 1.0, .66] + [10, 5, 0]), (sg, c * [1.28, 1.02, .70] + [12, 6, 0])]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + (col * (a * (1 - tot))[..., None]); tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .95) * (1 - l) * (1 - .85 * w) * (1 - metal) * base[..., 3] / 255.
    pole = metal * np.maximum.reduce([np.exp(-((X - x) / 20) ** 2 - ((Y - y1 - 6) / (4 * b)) ** 2) for _, x, _, y1, _, b, _ in LAMPS]) * .34 * (1 - l); a = np.maximum(a, pole); rgb = np.where((metal > .5)[..., None], c * [1.6, 1.25, .8] + 14, rgb); a[a < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for (_, _, _, _, t, b, _), q in zip(LAMPS, lm): lp = lp + .55 * g(q, .35 * b) + .75 * g(q, 1.3 * b) + 1.9 * g(q, 3.4 * b)
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); fh = .05 * g(f, 14) + .045 * g(f, 42); ga = 1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 206, 134] + wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 214, 160]) / s, ga * 255]); return w * (1 - l), l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {v[0]: dict(center_xy=[v[1], round((v[2] + v[3]) / 2, 1)], mask_pixels=int((z > .5).sum())) for v, z in zip(LAMPS, lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

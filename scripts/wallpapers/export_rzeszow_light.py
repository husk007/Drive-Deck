#!/usr/bin/env python3
"""Rzeszow town hall LIGHT: panes without bars, the glass of the double street lamp, warm street light on the hall, the frontage and the square, the lit arcade, soft glow; registered to BASE V2.

The order of brightness follows Aktron's night photo, used for looking only (see lighting.json): lamps brightest, lower front of the hall bright, gable weaker, bell-cote and roofs almost dark, warm windows in the frontage, dark windows in the hall's upper floor.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_torun_light import Q, panes
from export_wroclaw_light import H, L, W, X, Y, area, ss

arch = lambda x0, y0, x1, y1, rise: [(x0, y1), (x0, y0 + rise)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + rise * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x1, y1)]
oval = lambda x, y, a, b: [(x + a * np.cos(t), y + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
# measured on 4x and 5x crops: id, evening level (0 = dark), outline inside the frame. Brown bars:
BROWN = [Q('p_up1', .74, 40, 73, 599.5, 602, 667.5, 669), Q('p_up2', 0, 158, 187, 611, 613.5, 677, 679.5), Q('p_up3', .72, 261.5, 286.5, 624, 626.5, 685, 688), Q('p_up4', .76, 336.5, 358, 633, 635.5, 691.5, 694), Q('p_up5', 0, 400.5, 419.5, 641, 643.5, 696, 698.5),
         Q('p_low1', 0, 38.5, 72.5, 743.5, 745, 808.5, 809.5), Q('p_low2', .78, 261, 286.5, 753, 754, 808.5, 809.5), Q('p_low3', 0, 336, 358, 755, 756, 808.5, 809), Q('p_low4', .76, 400.5, 419, 758.5, 759.5, 808.5, 809),
         Q('w_up1', .74, 472.5, 487.5, 651, 652.5, 702.5, 704), Q('w_up2', .70, 519, 533.5, 658, 660, 707.5, 709.5), Q('w_up3', 0, 561.5, 574, 664, 666, 711.5, 713.5), Q('w_up4', .74, 602.5, 614, 670, 672, 715.5, 717.5), Q('w_up5', 0, 638, 648.5, 676, 678, 719.5, 721),
         Q('w_door', .74, 519, 531, 764, 764.5, 774.5, 774.5), Q('w_low3', .78, 562, 574.5, 766, 767, 808.5, 809), Q('w_low4', 0, 602.5, 614, 768, 769, 808.5, 809), Q('w_low5', .74, 638.5, 648.5, 770, 770.5, 808.5, 809),
         Q('y_up1', 0, 687.5, 696, 688, 689, 726.5, 728), Q('y_up2', .74, 716.5, 724, 692, 693, 730, 731.5), Q('y_up3', .72, 742.5, 749, 696, 697, 733, 734), Q('y_up4', 0, 767, 772, 700, 701, 735.5, 736.5), Q('y_up5', .72, 788, 793.5, 703.5, 704.5, 738, 739),
         Q('y_low1', .74, 687, 696.5, 772, 773, 809, 809.5), Q('y_low2', 0, 716, 724, 773.5, 774, 809.5, 809.5), Q('y_low3', .74, 742.5, 749, 775, 776, 809.5, 809.5), Q('y_low4', .76, 767, 773, 777, 777.5, 809.5, 809.5), Q('y_low5', 0, 788, 793.5, 778, 778.5, 809.5, 809.5),
         Q('h_up1', .62, 1000.5, 1038.5, 607, 605, 671, 671), Q('h_up2', 0, 1106, 1154, 604, 602, 668.5, 668), Q('h_up3', 0, 1224, 1267.5, 600, 598, 665.5, 665), Q('h_balcony_door', 0, 1119.5, 1143, 403, 402, 432.5, 432)]
OVALS = [('h_oval_left', 0, oval(1018.3, 521.8, 14, 14.3)), ('h_oval_right', 0, oval(1245.2, 507.2, 15.6, 15.8))]
WHITE = [Q('c_up', .70, 1625, 1650, 627, 627, 664, 664), Q('c_mid', .74, 1625, 1650, 708, 708, 746, 746)]                        # white bars of the corner house
D = lambda n, v, x0, x1, y0, y1, s=.62: Q(n, v, x0, x1, y0, y0 + s * (x1 - x0), y1, y1 + .5 * s * (x1 - x0))
# side wall: only the narrow dark strip of glass is seen past the deep reveal
SIDE = [D('s_top1', 0, 1395, 1400, 530, 563), D('s_top2', 0, 1424, 1429, 546, 580), D('s_top3', .60, 1444, 1449.5, 557, 590), D('s_top4', 0, 1463, 1467, 567, 598), D('s_top5', 0, 1487, 1491, 576, 607), D('s_top6', .62, 1503, 1507, 584, 616), D('s_top7', .62, 1519, 1523, 592, 624), D('s_top8', 0, 1535, 1539, 601, 633), D('s_top9', 0, 1553, 1556.5, 615, 643), D('s_top10', .6, 1565, 1568, 622, 649), D('s_top11', 0, 1577, 1580, 629, 656),
        D('s_mid1', 0, 1354, 1360, 602, 671), D('s_mid2', .70, 1393, 1399, 621, 682), D('s_mid3', .70, 1408, 1413.5, 627, 686), D('s_mid4', 0, 1424, 1429.5, 634, 692), D('s_mid5', 0, 1444, 1449.5, 642, 698), D('s_mid6', .72, 1463, 1468, 649, 702), D('s_mid7', 0, 1487, 1492, 659, 709), D('s_mid8', .7, 1503, 1508, 664, 713), D('s_mid9', .7, 1519, 1524, 671, 719), D('s_mid10', 0, 1535, 1540, 678, 723), D('s_mid11', 0, 1553, 1557.5, 685, 728), D('s_mid12', .68, 1565, 1569, 690, 732), D('s_mid13', 0, 1577, 1581, 695, 735),
        D('s_low1', 0, 1354, 1359, 758, 817, .2), D('s_low2', .72, 1391.5, 1397, 765, 820, .2), D('s_low3', 0, 1408, 1413, 767, 820, .2), D('s_low4', .72, 1432, 1437.5, 769, 820, .2), D('s_low5', 0, 1462, 1466.5, 774, 820, .2), D('s_low6', .72, 1487, 1492, 776, 820, .2), D('s_low7', 0, 1503, 1508, 778, 820, .2), D('s_low8', 0, 1519, 1524, 780, 820, .2), D('s_low9', .7, 1535.5, 1540.5, 782, 820, .2), D('s_low10', 0, 1553.5, 1558, 784, 820, .2), D('s_low11', .7, 1565.5, 1570, 785.5, 820, .2), D('s_low12', 0, 1577, 1580.5, 786.5, 820, .2)]
FAR = [Q('f_up1', .6, 815.5, 820.5, 730, 731, 757.5, 758), Q('f_up2', 0, 830.5, 835, 732, 733, 759, 759.5), Q('f_up3', .62, 845, 849, 735, 736, 760, 760.5), Q('f_up4', 0, 862, 866.5, 738, 739, 763, 763), Q('f_up5', .6, 873, 877, 740.5, 741, 764, 764.5), Q('f_up6', 0, 882.5, 886, 742, 742.5, 765, 765.5), Q('f_up7', .55, 898, 901, 745, 745.5, 769, 769.5), Q('f_up8', 0, 909, 912, 747.5, 748, 770.5, 771),
       Q('f_low1', 0, 815.5, 821.5, 786, 786, 813, 813), Q('f_low2', .66, 830.5, 836.5, 787, 787, 813, 813), Q('f_low3', 0, 862, 867, 788.5, 788.5, 813.5, 813.5), Q('f_low4', .66, 872.5, 878.5, 789, 789, 814, 814), Q('f_low5', 0, 883, 887, 790.5, 790.5, 814, 814)]
# openings cut by an arch or by diagonal bars: panes drawn one by one, second list = bars taken out
bar = lambda x0, y0, x1, y1, r: (lambda n, m: [(x0 + n, y0 + m), (x1 + n, y1 + m), (x1 - n, y1 - m), (x0 - n, y0 - m)])((y1 - y0) / np.hypot(x1 - x0, y1 - y0) * r, (x0 - x1) / np.hypot(x1 - x0, y1 - y0) * r)
CUT = {'h_arcade1': ([[(1038.5, 771), (1045.3, 771), (1046.6, 777), (1047, 780), (1043.5, 781), (1044, 785.5), (1038.5, 785.5)], [(1038.5, 790), (1047.4, 790), (1047.4, 820), (1038.5, 820)]], []),
       'h_arcade2': ([[(1254.5, 770.5), (1268, 770.5), (1268, 785.5), (1254.5, 785.5)], [(1254.5, 791), (1268, 791), (1268, 822), (1254.5, 822)], [(1272, 770.5), (1278.6, 770.5), (1280.8, 778), (1277, 781.5), (1277.5, 785.5), (1272, 785.5)], [(1272.5, 791), (1281.4, 791), (1281.4, 822), (1272.5, 822)]], []),
       'p_door': ([arch(146.5, 739.5, 189.5, 762.5, 23)], [bar(168, 736, 168, 764, 1.4), bar(151.5, 749, 164, 763, .9), bar(177.5, 743, 170, 763, .9)])}
CUTS = [('h_arcade1', .80, CUT['h_arcade1'][0][1]), ('h_arcade2', .80, [(1253, 770), (1282, 770), (1282, 823), (1253, 823)]), ('p_door', .66, CUT['p_door'][0][0])]
WIN = BROWN + OVALS + WHITE + SIDE + FAR + CUTS; DARK = {w[0] for w in SIDE + FAR}
# glass of the double lamp: id, outline, centre, foot of the shared post
LAMPS = [('lamp_left', [(376.5, 400), (389, 394.3), (402, 392.6), (415, 394.3), (428, 401), (418.8, 446.5), (411, 444), (402, 443.3), (393, 444), (386.5, 447)], (402, 422)), ('lamp_right', [(491.8, 418), (504, 412.6), (516, 411), (529, 412.6), (541, 418.5), (533, 463), (525, 460.6), (516, 459.8), (507, 460.6), (500.5, 463.5)], (516.5, 439))]
POST = (462, 922)
FOOTX = ([0, 120, 228, 440, 520, 672, 808, 860, 922, 922.01, 990, 1045, 1100, 1160, 1212, 1278, 1350, 1375, 1480, 1555, 1592, 1671], [858, 854, 850.5, 847, 842, 838.5, 835, 831, 828.5, 857, 857, 859, 861, 863.5, 865, 867.5, 869.5, 868, 858.5, 852.5, 850.5, 848])
ARCHES = [arch(970, 741, 1048, 853, 37), arch(1080, 740, 1161, 858, 37), arch(1197, 740, 1282, 862, 37)]
CLOCK = (1130.5, 357.5, 28.4, 29.6)


def windows(c, front):
    lu = c @ L; rb = c[..., 0] - c[..., 2]; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, p in WIN:
        a = area(p); s = np.s_[max(int(min(q[1] for q in p)) - 1, 0):int(max(q[1] for q in p)) + 2, max(int(min(q[0] for q in p)) - 1, 0):min(int(max(q[0] for q in p)) + 2, W)]
        if n == 'h_arcade1': s = np.s_[769:823, 1036:1050]
        if n in CUT: a = np.maximum.reduce([area(q) for q in CUT[n][0]]) * (1 - np.maximum.reduce([area(q) for q in CUT[n][1]] + [np.zeros((H, W))])); d = a[s]
        elif n in DARK: d = ndi.grey_opening(a[s] * ss(104, 74, lu[s]), (11, 1))                                    # short shadows of the lintels are not glass
        elif n[:2] == 'c_': d = panes(lu, p, 176, 146)[s]
        elif len(p) == 4: d = panes(rb, p, 42, 24)[s]                                          # brown bars against grey glass and pale curtains
        else: d = a[s] * ss(30, 17, ndi.gaussian_filter(rb, .4)[s])
        own = ndi.gaussian_filter(d, .3) * a[s] * (1 - front[s]); lab, _ = ndi.label(own > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; own = own * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 5)), np.ones((3, 3)))
        m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level); per[n] = dict(level=level, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def flood(c, main, back, inner):
    """Light falls from the street lamps: the double lamp in the frame and those standing outside it."""
    lu = c @ L; foot = np.interp(X, *FOOTX); h = np.clip(foot - Y, 0, None); hall = X > 912; side = X > 1351.5
    front = .20 + .50 * np.exp(-((np.clip(h - 95, 0, None)) / 230) ** 1.25); front = front * (.80 + .20 * ss(0, 60, h)) * np.interp(X, [915, 960, 1130, 1350], [.90, 1, 1.02, .94]); wing = (.12 + .36 * np.exp(-np.clip(h - 60, 0, None) / 230)) * np.interp(X, [1351, 1420, 1592], [1, .90, .62])
    d = np.hypot((X - 460) / 330, (Y - 590) / 210); row = .14 + .56 / (1 + d ** 2.0) + .12 * np.exp(-h / 90) * ss(470, 700, X); e = np.where(hall, np.where(side, wing, front), row)
    roof = (~hall) & (Y < np.interp(X, [0, 100, 200, 300, 455, 467, 540, 673, 680, 811], [513, 528, 545, 561, 585, 594, 609, 632, 640, 666])); e = np.where(roof, .30 / (1 + (np.hypot(X - 460, Y - 520) / 150) ** 2), e)
    slope = np.maximum.reduce([area(p) for p in ROOFS]); gab2 = side & (Y < np.interp(X, [1351, 1488, 1600], [450, 531, 602])); e = np.where(gab2, .13, e) * (1 - .78 * slope); e = e * (1 - inner)
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .020 * v, .78, 1.16), 0, .93) * main
    far = back * np.where(X < 1000, .30 * ss(700, 800, Y) + .10, .30 * ss(560, 760, Y) + .10); return f, far


ROOFS = [[(1355, 395), (1362, 381), (1380, 384), (1380, 318), (1412, 318), (1412, 383), (1492, 374), (1483, 395), (1480, 415), (1470, 440), (1462, 500), (1482, 519), (1490, 527), (1385, 465), (1345, 440), (1352, 420)], [(1303, 310), (1329, 310), (1328, 345), (1357, 345), (1358, 390), (1341, 388), (1338, 330), (1330, 370), (1330, 392), (1316, 380), (1303, 362)], [(1489, 524), (1550, 556), (1600, 600), (1556, 578), (1490, 534)]]


def build(base, pl, paving):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = (c @ L)[..., None]; w, lit, per = windows(c, pl['front']); lm = [area(p) * ss(62, 104, lu[..., 0]) * pl['front'] for _, p, _ in LAMPS]; l = np.maximum.reduce(lm)
    inner = np.maximum.reduce([area(p) for p in ARCHES]) * pl['main'] * (Y > 739); wood = inner * ss(70, 44, ndi.gaussian_filter(lu[..., 0], 1)); f, far = flood(c, pl['main'], pl['back'], inner); foot = np.interp(X, *FOOTX)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); fl = warm([1.20, 1.0, .62], [10, 6, 0]); fl[..., 1] = np.minimum(fl[..., 1], .86 * fl[..., 0])
    # lanterns hang under the three vaults: brightest behind the crown of each arch
    mid = np.maximum.reduce([np.exp(-((X - x) / 34) ** 2 - ((Y - 772) / 44) ** 2) for x in (1012, 1124, 1242)]); inn = inner * (.40 + .42 * mid) * (1 - .55 * wood); inrgb = c * (1.35 * (lu / 110 + .02) ** -.38) * [1.18, .92, .56] + [16, 9, 2]; inrgb[..., 1] = np.minimum(inrgb[..., 1], .78 * inrgb[..., 0]); inrgb[..., 2] = np.minimum(inrgb[..., 2], .54 * inrgb[..., 0])
    cx, cy, rx, ry = CLOCK; dial = np.clip((1 - np.hypot((X - cx) / rx, (Y - cy) / ry)) * rx + .5, 0, 1) * pl['main'] * .74; dialrgb = np.minimum(lu * np.array([1.14, 1.05, .82]), 250)
    # square: pool of the lamp, spill of the lit walls, light out of the arcade
    px, py = POST; pool = 1.05 / (1 + ((X - px) / 270) ** 2 + ((Y - py + 4) / 48) ** 2) ** 1.1; hall = .40 * np.exp(-np.clip(Y - foot, 0, None) / 30) * (ss(900, 990, X) * ss(1470, 1330, X) + .45 * ss(1330, 1470, X)) + .22 * np.exp(-np.clip(Y - foot, 0, None) / 30) * ss(960, 890, X); mouth = .34 * sum(np.exp(-((X - x) / 32) ** 2) for x in (1012, 1124, 1242)) * ss(884, 860, Y) * (X > 960)
    plane = paving * (Y > foot - 2); gr = (1 - np.exp(-1.2 * (pool + hall + mouth))) * plane
    iron = paving * (Y <= foot - 2) * (X > 360) * (X < 550) * (1 - l); post = iron * np.where(Y < 540, .55 * np.exp(-((np.minimum(np.hypot(X - 402, Y - 446), np.hypot(X - 516, Y - 462))) / 46) ** 2), .30 * np.exp(-(Y - 540) / 170)); bars = paving * (Y <= foot - 2) * (X > 690) * (X < 760) * .26 * ss(745, 700, X)
    parts = [(dial, dialrgb), (inn, inrgb), (f, fl), (far, warm([1.24, 1.02, .68], [8, 4, 0])), (gr, warm([1.32, 1.05, .66], [12, 6, 0])), (post + bars, warm([1.7, 1.35, .80], [26, 15, 4]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + (np.clip(col, 0, 250) * (a * (1 - tot))[..., None]); tot = tot + a * (1 - tot)
    frame = np.clip(1.9 * ndi.gaussian_filter(ndi.grey_dilation(lit, (3, 3)), .8), 0, 1) * ss(70, 40, lu[..., 0]); rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .95) * (1 - .4 * frame) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for q in lm: lp = lp + .50 * g(q, 5) + .62 * g(q, 16) + .95 * g(q, 46) + .75 * g(q, 95)
    wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .08 * g(dial, 7) + .14 * g(inn, 10); fh = .04 * g(f, 14) + .04 * g(f, 42); ga = 1 - (1 - .80 * (1 - np.exp(-lp / .80))) * (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 210, 140] + wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 206, 142]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/rzeszow-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {v[0]: dict(center_xy=list(v[2]), mask_pixels=int((z > .5).sum())) for v, z in zip(LAMPS, lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

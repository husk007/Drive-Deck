#!/usr/bin/env python3
"""Elblag Market Gate LIGHT: measured panes of both rows of houses and of the gate, five lanterns, warm floodlight on the gate, lamp light on walls and street, soft glow. Registered to BASE V2.

The lanterns stand in the photos of the street. The floodlight arrangement is the project's own (no openable night photo of this view was found): gate brightest at its foot and around the clock, roofs dark.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_elblag_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

# panes measured on enlargements: x0, x1, top at x0 and x1, bottom at x0 and x1, evening level
A = [(0, 41, 385, 400, 748, 772, .8), (0, 42, 1190, 1205, 1655, 1672, .74), (247, 305, 18, 95, 345, 405, 0), (400, 441, 245, 290, 515, 560, .7), (245, 304, 640, 682, 1000, 1040, .82), (400, 441, 775, 805, 1100, 1130, 0), (252, 281, 1440, 1446, 1630, 1636, .5), (230, 296, 1290, 1330, 1390, 1396, .66), (405, 445, 1345, 1362, 1675, 1682, .78),
     (592, 608, 130, 145, 236, 256, .7), (585, 608, 437, 455, 670, 690, 0), (660, 679, 547, 562, 765, 782, .76), (583, 608, 886, 902, 1140, 1160, .8), (583, 608, 1392, 1402, 1664, 1668, .72), (749, 762, 480, 490, 603, 617, .7), (803, 812, 566, 575, 690, 702, 0), (749, 763, 1430, 1436, 1680, 1684, .8),
     (869, 889, 905, 915, 1034, 1046, .72), (898, 913, 935, 945, 1068, 1082, 0), (869, 890, 1176, 1186, 1338, 1350, 0), (898, 914, 1200, 1208, 1364, 1374, .76), (869, 890, 1486, 1492, 1690, 1694, .7), (898, 914, 1502, 1506, 1690, 1694, 0), (941, 959, 950, 962, 1103, 1116, 0), (978, 996, 1012, 1024, 1150, 1162, .78), (941, 960, 1232, 1242, 1384, 1394, .7), (978, 996, 1266, 1276, 1404, 1414, 0), (943, 961, 1518, 1524, 1688, 1692, .74),
     (1079, 1087, 1200, 1210, 1300, 1310, .7), (1079, 1087, 1390, 1396, 1500, 1506, 0), (1079, 1088, 1580, 1584, 1700, 1702, .72), (1095, 1102, 1410, 1416, 1510, 1516, .7), (1095, 1102, 1600, 1604, 1700, 1702, 0)]
B = [(190, 207, 1390, 1378, 1478, 1472, .6), (245, 262, 1370, 1358, 1465, 1458, 0), (305, 323, 1350, 1340, 1450, 1444, .72), (366, 387, 1332, 1318, 1436, 1428, .68), (449, 472, 1308, 1295, 1412, 1404, 0), (530, 555, 1278, 1262, 1392, 1382, .75), (187, 207, 1602, 1598, 1695, 1692, .7), (244, 263, 1592, 1588, 1693, 1690, 0), (304, 324, 1582, 1578, 1692, 1690, .66), (366, 388, 1572, 1568, 1691, 1689, .74), (449, 473, 1562, 1558, 1689, 1687, .7), (529, 557, 1550, 1546, 1689, 1687, 0), (362, 383, 1125, 1115, 1178, 1160, .5),
     (745, 773, 785, 768, 880, 868, .7), (709, 738, 985, 972, 1132, 1120, 0), (794, 827, 942, 928, 1094, 1080, .78), (709, 738, 1255, 1245, 1416, 1408, .74), (794, 828, 1226, 1213, 1398, 1388, 0), (710, 740, 1530, 1522, 1696, 1692, .8), (795, 829, 1517, 1509, 1695, 1691, .72),
     (1003, 1022, 512, 500, 606, 594, .6), (937, 981, 755, 733, 915, 893, .76), (1046, 1099, 692, 664, 862, 834, 0), (937, 981, 1062, 1044, 1256, 1242, 0), (1046, 1099, 1015, 994, 1222, 1204, .8), (937, 979, 1442, 1432, 1672, 1668, .75), (1066, 1104, 1445, 1420, 1492, 1487, .7), (1282, 1317, 300, 278, 372, 345, .5), (1228, 1271, 552, 534, 718, 694, 0), (1340, 1393, 482, 458, 652, 628, .7), (1214, 1271, 900, 878, 1130, 1114, .8), (1350, 1419, 837, 813, 1082, 1060, 0), (1216, 1273, 1370, 1354, 1668, 1665, .74), (1350, 1422, 1342, 1324, 1665, 1660, .8)]
BOX = [(f'left_{i + 1}', [(x0, a), (x1, b), (x1, d), (x0, c)], 2.125, 0, 0, v) for i, (x0, x1, a, b, c, d, v) in enumerate(A)] + [(f'right_{i + 1}', [(x0, a), (x1, b), (x1, d), (x0, c)], 2.2706, 1040, 60, v) for i, (x0, x1, a, b, c, d, v) in enumerate(B)]
BOX = [(n, [(x / k + ox, y / k + oy) for x, y in p], v) for n, p, k, ox, oy, v in BOX]
GATE = {k: 0. for k in ('pair1_l', 'pair1_r', 'pair2_l', 'pair2_r', 'pair3_l', 'pair3_r')}      # the gate tower stays dark inside
LANTERNS = {'near_left': (223, 432, 31, 310, 941), 'near_right': (374, 429, 31, 310, 941), 'left': (654, 729, 8, 654, 870), 'right_far': (1049.5, 728, 7, 1049, 846), 'right': (1106.5, 709, 7.5, 1107, 855)}


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; rb = c[..., 0] - c[..., 2]; rb = ndi.grey_opening(ndi.gaussian_filter1d(g(rb, .45), .9, axis=0), (2, 2)); w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    def add(n, a, v, p): nonlocal w, lit; x, y = zip(*p); w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), int(np.floor(min(y))), int(np.ceil(max(x))), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    for n, p, v in BOX: add(n, area(p) * main * ss(46, 34, rb) * ss(4, 14, lu), v, p)
    for n, v in GATE.items(): x, y, ww, h = R.WINDOWS[n]; x = int(round(x - 8)) + 8; p = R.arch(x, y + 1.5, 5.0, y + h - 3.5, y + 7); add(n, area(p) * main * ss(46, 32, rb), v, p)
    x, y, r = R.OCULUS; p = [(x + (r - 2.6) * np.cos(t), y + (r - 2.6) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 32)]; add('oculus', area(p) * main * ss(46, 32, rb), 0., p)
    lm = {n: area(p) * front * ss(84, 118, lu) for n, p in zip(LANTERNS, R.GLASS)}; l = np.maximum.reduce(list(lm.values()))
    gate = main * ex['gate']; house = main * (1 - ex['gate']); red = c[..., 0] - c[..., 2]; hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3); rise = R.FOOT - Y
    e = gate * (.24 + .50 * np.exp(-np.clip(rise, 0, None) / 150.) + .24 * np.exp(-((Y - 338) / 70.) ** 2)) * (1 + .10 * np.cos((X - R.CX) / 89. * np.pi)); roof = ss(282, 262, Y); e = e * (1 - .72 * roof) * (1 - .5 * ss(140, 126, Y)); hole = area(R.arch(R.CX - .5, 742, 34, 838, 777)); e = e * (1 - .55 * hole)
    d = lambda n: np.hypot(X - LANTERNS[n][0], (Y - LANTERNS[n][1]) * .82); hl = .80 * np.exp(-(np.minimum(d('near_left'), d('near_right')) / 230.) ** 1.2) + .62 * np.exp(-d('right_far') / 62.) + .78 * np.exp(-d('right') / 100.) + .07 + .17 * np.exp(-np.clip(np.interp(X, [0, 552, 1055, 1672], [934, 838, 829, 904]) - Y, 0, None) / 90.); tiles = ss(60, 84, g(red, 1)) * area([(1040, 660), (1330, 428), (1330, 535), (1048, 658)]); hl = house * hl * (1 - .7 * tiles); bk = back * (.16 + .20 * np.exp(-((X - 654) / 60.) ** 2) + .16 * np.exp(-((X - 1040) / 60.) ** 2)) * ss(770, 822, Y); bk = np.maximum(bk, back * hole * .42)
    e = np.clip(np.maximum.reduce([e, hl, bk]) * hp, 0, .84); warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); gx = np.exp(-((X - R.CX) / 120.) ** 4)
    pool = 0.
    for n, (_, _, _, x, y) in LANTERNS.items():
        if n == 'near_right': continue
        k = max((y - 800) / 60., .8); pool = pool + (1.25 if n == 'near_left' else 1.1) * np.exp(-(((X - x) / (92 * k)) ** 2 + ((Y - y) / (17. * k)) ** 2))
    st = ex['street'] * front; gr = st * (1 - np.exp(-(pool + .52 * gx * np.exp(-np.clip(Y - R.FOOT, 0, None) / 24.) + .12))) * hp; iron = front * (1 - ex['street']) * .16 * hp
    parts = [(np.clip(e, 0, .84), warm([1.14, .96, .64], [8, 4, 0])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .72], [10, 6, 0])), (iron, warm([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.40 * np.exp(-np.hypot(X - x, Y - y) / (2 + .8 * r)) + .11 * np.exp(-np.hypot(X - x, Y - y) / (8 + 2.6 * r)) for x, y, r, _, _ in LANTERNS.values()); fh = .05 * g(e * gate, 9) + .06 * g(e * gate, 36)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 200, 136] + lg[..., None] * [255, 214, 150]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/elblag-brama-targowa')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]]; assert not bad, bad
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {n: dict(center_xy=list(LANTERNS[n][:2]), mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}))

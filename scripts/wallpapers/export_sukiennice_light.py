#!/usr/bin/env python3
"""Krakow, Cloth Hall LIGHT: glazing mask, twelve arcade lanterns, lit arcade interior, attic floodlighting, light on the paving, soft glow; registered to BASE V2.

The arrangement follows two dusk photographs on Commons, by Mark Woolford and Michel Zacharz (reference only, no pixels copied):
the arcade glows amber from inside, columns and turrets stay dark, the attic and the central bay are lit from below, the brick between them is dimmer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
# openings: left edge, right edge (outer edge of the soffit), spring row left, apex x, y, spring row right
ARCHES = [(171, 316, 694, 248, 609, 696), (341, 470.6, 696, 407.6, 614, 699), (495.6, 622.4, 699, 560.4, 619, 701), (646, 770.4, 701, 709.6, 625.6, 703.6), (795.6, 909, 704, 854.4, 631, 706), (933.6, 1050, 706, 995, 631, 709),
          (1074, 1166, 709, 1121.6, 642.4, 710), (1183.6, 1267, 710, 1225.6, 647, 712), (1281, 1357, 712, 1318.6, 651.4, 715), (1370, 1439, 715, 1405, 656, 716), (1450.6, 1515, 716, 1483.6, 659.4, 718), (1527, 1589.6, 718, 1558.4, 662.6, 720)]
CV, CL, CR = [0, .16, .28, .40, .53, .635, .75, .87, 1], [0, .03, .065, .13, .205, .27, .41, .62, 1], [0, .03, .07, .13, .23, .34, .50, .71, 1]       # shared outline of the pointed arch
# columns: capital left, right, top, bottom; shaft left, right; base left, right, top
COLS = [(150, 173, 695, 710, 150, 168, 150, 171, 780), (309, 343, 697, 713, 314, 337, 311, 343, 781), (464, 498, 699, 717, 468, 491.6, 462, 498, 781), (617, 648.5, 702, 719, 619.5, 642.4, 613.6, 648.5, 780), (762, 798, 705, 721, 767.6, 792.4, 761.4, 798, 780),
        (897, 936.6, 707, 722, 902, 931.6, 896.6, 937.4, 779), (1040, 1078, 710, 724, 1045, 1072.6, 1040, 1079, 779), (1154.4, 1186.4, 712, 725, 1159.6, 1181.4, 1153.6, 1187, 779), (1254.4, 1283.6, 713.5, 726, 1259.4, 1278.6, 1253.6, 1284.4, 779),
        (1344, 1372.4, 716, 728, 1349, 1368.4, 1344, 1373.4, 778), (1426.6, 1454, 718, 729, 1431.6, 1450, 1427, 1454.6, 778), (1503.4, 1529.6, 719.5, 730, 1507.6, 1525, 1503, 1530, 778), (1578, 1604, 722, 732, 1582, 1604, 1578, 1604, 777)]
FOOT = [(170, 797), (550, 795), (850, 793), (1200, 791.5), (1590, 789.5)]
# lanterns: centre x, glass top, glass bottom, half width top, bottom
LAMPS = [(242, 672, 690, 8, 5), (398.5, 674, 691, 8.5, 5.5), (551.4, 678, 694.4, 8, 6), (699.6, 680, 696, 7.5, 5.5), (844.6, 685, 699.6, 7, 5), (987.6, 687, 701, 7, 5), (1107, 690.6, 704.5, 6.5, 5), (1212, 694.5, 708.6, 6.2, 4.6), (1304.6, 698, 710.4, 5.6, 4.2), (1391.6, 700.4, 712.6, 5.6, 4.2), (1470.6, 701.6, 714, 5.2, 4), (1544, 705, 715.6, 5, 3.8)]
# lower limit of the floodlight (balustrade, balcony) and foot of the attic
LOW = [(18, 634), (82, 594), (84, 541), (160, 543), (782, 572), (783, 574), (911, 574), (912, 551.5), (1094, 562), (1095, 588), (1174, 592), (1177, 597), (1594, 625), (1655, 625)]
ATTIC = [(18, 520), (92, 450), (150, 450), (780, 488), (782, 385), (837, 385), (907, 390), (1097, 412), (1152, 422), (1174, 428), (1177, 533), (1582, 557), (1655, 560)]
RAIL = [(160, 543, 575), (782, 572, 600), (912, 553, 590), (1092, 553, 600), (1177, 597, 622), (1594, 625, 646)]                       # rows of the pierced balustrade
# glazed part of every gate, left and right edge; the slivers beside columns 3 and 4 stay dark
GATES = [(180, 260), (338, 409), (492, 553), (643, 691), (753, 768), (792, 821), (884, 900), (934, 955), (1020, 1045), (1072, 1083), (1132, 1160), (1181, 1189), (1232, 1260), (1279, 1284), (1321, 1349), (1398, 1432), (1474, 1508)]
# outline of the pointed glazing: centre, half width, apex row, height of the arched part; a gate split by a column has one outline
HEADS = [(220, 41, 684, 32), (370, 41, 685, 31), (512, 42, 687, 31), (652, 40, 689, 30), (787, 36, 691, 29), (920, 36, 687, 30), (1052, 33, 694, 27), (1161, 30, 697, 26), (1258, 27, 699, 25), (1346, 27, 702, 24), (1419, 22, 705, 24), (1491, 17.5, 707, 23)]
UPPER = {1: .75, 2: .8, 3: .75, 5: .6, 6: .8, 9: .7, 12: .75}                    # museum rooms, by order of the masks; the others stay dark
TOWN = [(8, 724.5, 15, 735.5), (8, 745.5, 15, 757.5), (1658, 710, 1663, 716.5), (1651, 726, 1656, 736), (1664, 726, 1670, 735.5), (1651, 747, 1656, 758.5), (1664.5, 746.5, 1672, 758)]; TOWN_LEVEL = (.8, 0, .7, 0, .8, .75, 0)
TURRETS = [[(57, 558), (57, 548), (84, 508), (98, 440), (116, 440), (132, 508), (161, 541), (161, 558)], [(1600, 625), (1604, 610), (1612, 590), (1619, 555), (1632, 555), (1640, 592), (1658, 616), (1658, 625)]]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(pts, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def openings():
    """Interior seen through every arch, without the columns that stand before it."""
    foot = lambda x: np.interp(x, *zip(*FOOT)); o = []
    for i, (xl, xr, yl, xa, ya, yr) in enumerate(ARCHES):
        a, b = COLS[i], COLS[i + 1]; v = np.linspace(0, 1, 60); lu = np.interp(v, CV, CL); ru = np.interp(v, CV, CR)
        left = [(a[7], foot(a[7])), (a[7], a[8]), (a[5], a[8] - 5), (a[5], a[3]), (a[1], a[2] + 8), (a[1], a[2]), (xl, a[2])]; right = [(xr, b[2]), (b[0], b[2]), (b[0], b[2] + 8), (b[4], b[3]), (b[4], b[8] - 5), (b[6], b[8]), (b[6], foot(b[6]))]
        o.append(poly(left + [(xl + (xa - xl) * p, yl + (ya - yl) * q) for p, q in zip(lu, v)] + [(xr + (xa - xr) * p, yr + (ya - yr) * q) for p, q in zip(ru[::-1], v[::-1])] + right))
    return o


def windows(c, main, back, op):
    """Upper panes are dark and neutral, gate panes have curtains and stay greyer than the red-brown frames. Every window keeps one suggested evening level."""
    lu = c @ L; rb = c[..., 0] - c[..., 2]; gr = c[..., 1] / np.maximum(c[..., 0], 1); r = np.random.default_rng(1257); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; lamp = np.zeros((H, W), bool)
    for x, y0, y1, a, b in LAMPS: lamp |= (abs(X - x) < a + 4) & (Y > y0 - 34) & (Y < y1 + 9)
    def add(name, own, level):
        y, x = np.where(own > .5); s = np.s_[y.min():y.max() + 1, x.min():x.max() + 1]; per[name] = dict(level=round(float(level), 2), bbox_xyxy=[int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1], mask_pixels=len(y)); m[s] = np.maximum(m[s], own[s]); lit[s] = np.maximum(lit[s], own[s] * level)
    inside = np.maximum.reduce(op); pane = ss(.67, .76, ndi.gaussian_filter(gr, .4)) * ss(24, 34, lu) * ss(100, 82, lu) * inside * ~lamp * (Y < 774); head = 0
    for x, w, y, h in HEADS: head = np.maximum(head, ss(-.6, .8, Y - (y + 1.5 + h * (1 - np.sqrt(np.clip(1 - ((X - x) / w) ** 2, 0, 1))))) * (abs(X - x) < w))
    lab, _ = ndi.label((pane * head < .5) & (head > .5)); sz = np.bincount(lab.ravel()); pane = np.where((sz[lab] < 14) & (lab > 0), 1, pane)       # specks of the curtain folds are glass, long bars are frames
    pane = ndi.gaussian_filter(pane, .35) * head * inside * ~lamp * (Y < 774) * np.clip(.70 + .30 * (lu - 28) / 30, .70, 1)
    for i, (x0, x1) in enumerate(GATES):
        own = pane * (X > x0) * (X < x1) * (Y > np.interp((x0 + x1) / 2, [200, 1500], [684, 707])); lab, _ = ndi.label(own > .4); sz = np.bincount(lab.ravel()); sz[0] = 0; add(f'gate_{i + 1:02d}', own * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 20))), .50 + .40 * r.random())
    up = main * ss(17, 6, rb) * ss(150, 128, lu) * (Y > 440) * (Y < 614) * (X > 150) * (X < 1580); lab, n = ndi.label(ndi.binary_closing(ndi.binary_opening(up > .3, np.ones((2, 2))), np.ones((9, 11)))); j = 0
    for i, s in enumerate(ndi.find_objects(lab)):
        own = up * (lab == i + 1)
        if (own > .5).sum() < 90 or s[1].stop - s[1].start < 14 or s[0].stop - s[0].start < 25: continue
        j += 1; add(f'upper_{j:02d}', own, UPPER.get(j, 0))
    for i, (x0, y0, x1, y1) in enumerate(TOWN): q = (X > x0) & (X < x1) & (Y > y0) & (Y < y1); add(f'town_{i + 1:02d}', back * q * ss(165, 125, lu), TOWN_LEVEL[i])
    return m, lit, per


def lamps(c): lu = c @ L; return [poly([(x - a, y0), (x + a, y0), (x + b, y1), (x - b, y1)]) * ss(48, 105, lu) for x, y0, y1, a, b in LAMPS]


def turrets(c):
    t = np.maximum.reduce([poly(p) for p in TURRETS]); green = ss(14, 4, c[..., 0] - c[..., 1]) + ((abs(X - 107) < 8) & (Y < 462)) + ((abs(X - 1625.5) < 6) & (Y < 570)); g = ndi.binary_fill_holes(ndi.binary_closing(t * np.clip(green, 0, 1) > .5, np.ones((5, 5)))); lab, n = ndi.label(g); sz = np.bincount(lab.ravel()); sz[0] = 0
    return ndi.gaussian_filter(np.isin(lab, np.flatnonzero(sz > 150)) * 1., .6)


def flood(c, main):
    lu = c @ L; low = np.interp(X, *zip(*LOW)); at = np.interp(X, *zip(*ATTIC)); mid = (X > 782) & (X < 1174); reg = main * ss(1, -2, Y - low) * (1 - turrets(c)); up = lambda y0, d, lo, hi: hi + (lo - hi) * np.clip((y0 - Y) / d, 0, 1) ** .8
    attic = up(at, np.where(mid, 165, 105), .46, .93); body = np.where(mid, up(low, 165, .52, .88), up(low, 85, .30, .56)); e = np.where(Y < at, attic, body)
    beam = 1 + .10 * np.cos(2 * np.pi * X / np.interp(X, [160, 1590], [66, 36])) * ss(70, 0, np.where(Y < at, at, low) - Y); e = e * beam * np.where(X < np.interp(Y, [246, 440, 640], [90, 80, 80]), .55, 1)                                    # the end wall turns away
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); e = e * np.clip(1 + .030 * v, .72, 1.22)                      # mouldings are lit from below
    i = np.argsort([r[0] for r in RAIL]); xs = [r[0] for r in RAIL]; hole = main * ss(26, 44, c[..., 0] - c[..., 1]) * (Y > np.interp(X, xs, [r[1] for r in RAIL])) * (Y < np.interp(X, xs, [r[2] for r in RAIL])) * (X > 160) * (X < 1594) * ~((X > 782) & (X < 1177)); return np.maximum(np.clip(e, 0, .95) * reg, .50 * hole)


def arcade(op):
    """Direct light of the lantern in each bay plus the light bounced under the vault; neighbours add a little."""
    d = 0
    for x, y0, y1, a, _ in LAMPS: s = a * 5.2; d = d + 1 / (1 + ((X - x) / s) ** 2 + ((Y - (y0 + y1) / 2) / (s * 1.05)) ** 2) ** 1.5
    e = .36 + .59 * (1 - np.exp(-1.25 * d)); return np.maximum.reduce(op) * np.clip(e, 0, .95) * np.interp(Y, [610, 740, 800], [1, .92, .70])


def paving(front):
    """Light falls out of each bay and widens towards the viewer."""
    o = 0
    for (xl, xr, *_), a, b in zip(ARCHES, COLS, COLS[1:]):
        x0, x1 = a[7], b[6]; f = np.interp((x0 + x1) / 2, *zip(*FOOT)) + 1; d = np.maximum(Y - f, 0); w = x1 - x0; soft = 3 + .55 * d; cx = (x0 + x1) / 2 - d * (836 - (x0 + x1) / 2) / 836 * .8
        o = o + ss(-soft, soft, w / 2 + .35 * d - abs(X - cx)) * np.exp(-d / (.30 * w + 8))
    return .72 * (1 - np.exp(-1.15 * o)) * front


def surfaces(base, main, front, op, win, lamp):
    c = base[..., :3]; f = flood(c, main); inside = np.maximum.reduce(op); r = arcade(op); g = paving(front); spill = .34 * main * (1 - inside) * ss(600, 680, Y) * np.clip(ndi.gaussian_filter(inside, 16) * 1.5, 0, 1) * (Y > np.interp(X, *zip(*LOW)))      # jambs and columns catch a little of it
    a = np.maximum.reduce([f, r, g, spill]) * (1 - lamp) * (1 - .92 * win); a[a < .012] = 0; which = np.argmax([f, r, g, spill], axis=0)[..., None]
    rgb = np.select([which == 0, which == 1, which == 2], [c * [1.20, 1.03, .74] + 5, c * [1.42, 1.10, .62] + [16, 8, 0], c * [1.22, .97, .66] + [10, 4, 0]], c * [1.12, .92, .62]); return np.dstack([rgb.clip(0, 255), a * 255]), f, r


def glow(lit, lm, f, r):
    g = ndi.gaussian_filter; lp = 0
    for (_, _, _, a, _), z in zip(LAMPS, lm): lp = lp + .5 * g(z, .3 * a) + .9 * g(z, .9 * a) + 1.8 * g(z, 2.4 * a)
    wn = .12 * g(lit, 3); fh = .09 * g(f, 12) + .06 * g(f, 40); ar = .12 * g(r, 8) + .08 * g(r, 26); a = 1 - (1 - .75 * (1 - np.exp(-lp / .75))) * (1 - wn) * (1 - fh) * (1 - ar); a = np.where(a < .006, 0, a); s = np.maximum(lp + wn + fh + ar, 1e-6)[..., None]
    return np.dstack([(lp[..., None] * [255, 208, 138] + wn[..., None] * [255, 208, 142] + fh[..., None] * [255, 222, 170] + ar[..., None] * [255, 200, 118]) / s, a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    base = rd('base_reference'); pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; op = [z * pl['main'] for z in openings()]; w, lit, per = windows(base[..., :3], pl['main'], pl['back'], op); lm = lamps(base[..., :3]); l = np.maximum.reduce(lm); w = w * (1 - l); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255]); sf, f, r = surfaces(base, pl['main'], pl['front'], op, w, l)
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=glow(lit, lm, f, r)).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'lantern_{i + 1:02d}': dict(mask_pixels=int((z > .5).sum())) for i, z in enumerate(lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

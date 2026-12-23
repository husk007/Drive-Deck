#!/usr/bin/env python3
"""Katowice Spodek LIGHT: white beams grazing up the scaled bowl, an even wash on the roof ring, the glazed roof lantern, the lit ground floor under the terrace,
its ceiling lamps, three plaza lanterns, the congress centre glazing; registered to BASE V2.

Scheme after the published lighting concept of the arena (static variant): vertical white streaks on the bowl, soft light at its base, white glazed band, even ring.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
BOWL_TOP = ([66, 68, 75, 90, 120, 170, 210, 260, 320, 380, 440, 500, 560, 620, 700, 780, 860, 940, 1020, 1100, 1160, 1220, 1280, 1340, 1400, 1440, 1480, 1500, 1511, 1514], [490, 478, 465, 450, 432, 412, 400.5, 389.5, 379, 371, 365, 361, 358, 356, 354, 353, 353, 354, 356.5, 361.5, 365.5, 371, 377.5, 387, 398, 407, 420, 431, 444, 462])
BOWL_FOOT = ([66, 133, 200, 260, 330, 420, 520, 700, 860, 1000, 1100, 1200, 1300, 1400, 1514], [541, 541, 530, 525, 521, 518, 517, 518, 520, 525, 529, 538, 547, 560, 560])
RING_LOW = ([22, 30, 60, 100, 160, 240, 320, 400, 480, 560, 640, 740, 860, 980, 1100, 1200, 1300, 1400, 1460, 1500, 1540, 1562, 1570], [452, 440, 411, 390, 367, 346, 330.5, 319, 309.5, 303, 298, 294.5, 293.5, 295, 300.5, 308.5, 320, 335.5, 349, 360.5, 379, 398, 416])      # lower edge of the concrete roof ring
SOFFIT = ([44, 62, 100, 180, 240, 300, 420, 540, 760, 800, 900, 1000, 1040, 1100, 1200, 1260, 1330, 1400, 1440, 1462], [606, 588, 576, 565, 562, 560, 556.5, 556, 557, 558, 561, 565, 567, 569, 574.5, 579.5, 585, 594, 600, 606])       # underside of the terrace parapet
RAMPS = ([0, 47, 195, 325, 326, 345, 386, 420, 470, 526, 600, 709, 709.5, 762, 763, 781, 812, 813, 1172, 1172.5, 1190, 1240, 1440, 1470], [600, 604, 600, 598, 583, 584, 592, 605, 611, 617, 621, 624, 634, 634, 633, 634, 650.5, 651, 654.5, 634, 635.5, 637, 640, 640])       # front walls below this line face the plaza
FOOT = ([0, 108, 108.5, 440, 767, 850, 905, 1170, 1365, 1366, 1440, 1486, 1615, 1672], [719, 719, 734, 731, 728.5, 736, 736, 732, 725.5, 717, 711, 703, 702.5, 698])
CEILING = [(390, 564.5, 5, 1.5), (473.5, 563.6, 4, 1.4), (611, 564, 4, 1.5), (839, 568.4, 6, 1.2), (962, 571.2, 4.5, 1.5), (1083, 577.2, 3.4, 1.), (1161, 579, 5, 1.4), (1318, 590, 3.6, 1.2)]
POSTS = [('lamp1', (190, 760, 318), [(164.5, 450), (171, 448.7), (185, 448.6), (200, 449.4), (210, 451.4), (212.5, 453.2), (205, 454.6), (197, 455.8), (180, 455.6), (171, 453.6)]), ('lamp2', (1093.5, 756, 254), [(1077, 505.6), (1083, 504.8), (1094, 504.4), (1106, 505), (1113.5, 506.3), (1108, 508.3), (1100, 509.4), (1086, 509.4), (1079, 507.7)]), ('lamp3', (1552, 736, 182), [(1539.5, 555.5), (1545, 554.8), (1553, 554.4), (1562, 555), (1567, 556), (1562, 557.4), (1555, 558), (1546, 557.8)])]
HZ, F = 690., 1100.                                                          # eye level of the paving
# glazing: id, evening level, outline, mullion columns, transoms (y0, y1 at the left and right edge, half width), doors below row
WIN = [('ground_1', .72, [(118, 587), (186, 582), (186, 599), (118, 601)], [], [], None),
       ('ground_2', .86, [(302, 577), (420, 573.5), (512, 572.5), (525.5, 616), (470, 610), (420, 604), (386, 598), (345, 583), (326, 582), (302, 584)], [327, 347.5, 366.5, 387, 411.5, 436.5, 464, 491.5], [], None),
       ('ground_3', .92, [(570.5, 573), (756, 574.5), (756, 633), (709.5, 633), (709, 624), (600, 620.5), (570.5, 619.5)], [595.5, 622.5, 650.5, 677.5, 704.7, 731.7], [(596.5, 598, 1.4)], None),
       ('entrance', 1., [(795.5, 574.5), (1004.5, 579.5), (1004.5, 651.5), (882, 650), (808, 649), (783, 634)], [810.3, 833, 849.5, 869.5, 893.5, 918, 939.5, 961, 982], [(603.5, 606, 4.5)], 608),
       ('foyer', .95, [(1065, 582), (1189, 586.5), (1189, 634), (1172, 634), (1172, 653.5), (1041.5, 651.5)], [1067, 1083, 1101, 1115.3, 1129.7, 1143, 1160.3, 1176.5], [(607, 609, 4)], 611),
       ('ground_6', .84, [(1253, 591), (1323.5, 596.5), (1323.5, 637.5), (1231, 636)], [1259.3, 1273, 1285, 1297, 1306, 1314], [(613, 615, 1.2)], None),
       ('ground_7', .70, [(1383, 604), (1391, 604.5), (1391, 638), (1369, 638)], [], [], None),
       ('under_ramp', .45, [(1488, 678), (1530, 688), (1530, 701.5), (1488, 702)], [1501, 1514], [], None),
       ('left_hall', .80, [(0, 665), (46.5, 662.5), (46.5, 714), (0, 713)], [3.5, 12, 19, 29.5, 36.5, 42.5], [(672.5, 671, 1.)], None),
       ('congress', .86, [(1560, 622.5), (1600, 609), (1640, 593), (1672, 578.5), (1672, 655), (1640, 646.5), (1590, 634)], [1582, 1592.5, 1603.5, 1615.5, 1628, 1641.5, 1656], [(634, 617, .9)], None),
       ('lantern', .82, [(728, 264), (733, 255.5), (745, 248), (765, 242.5), (800, 238), (840, 235.6), (874, 235), (910, 235.6), (950, 238.5), (985, 243.5), (1003, 249), (1014, 256), (1020, 266), (1000, 269), (940, 265), (874, 264), (780, 264)], [], [], None)]
LEAVES = {'entrance': [(780, 809.5), (815, 831.5), (839, 849.6), (851.2, 863.5), (872, 892), (898.5, 915.5), (921.5, 933.5), (943.5, 957.8), (965.5, 977.5), (984, 1005)], 'foyer': [(1040, 1046.5), (1049.5, 1062), (1067.5, 1080), (1085, 1099), (1103.5, 1114), (1119, 1129), (1133, 1142), (1147, 1157), (1161.5, 1174.5), (1178, 1190)]}      # glass of the door leaves and side panes between their frames
RAILS = [([(195, 582), (300, 585), (345, 585.5), (383, 587.5), (520, 602), (560, 606), (683, 619.5)], 2.0), ([(195, 590), (300, 592), (345, 592.5), (383, 595.5), (520, 609), (600, 617), (683, 622.5)], 1.6), ([(118, 588.5), (186, 588)], 1.8), ([(118, 595.5), (186, 595)], 1.4),
         ([(1200, 625), (1440, 634)], 1.6), ([(1200, 629), (1440, 637)], 1.1), ([(1200, 633), (1440, 640)], 1.1)] + [([(x, y), (x, y + 18)], 2.) for x, y in ((420, 591), (463, 595), (490, 598), (504, 600), (533, 603), (600, 610), (622, 613), (649, 616), (347, 585), (383, 588), (130, 588), (160, 588))]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def area(p, k=6):
    x, y = [q[0] for q in p], [q[1] for q in p]; x0, y0 = max(int(min(x)) - 1, 0), max(int(min(y)) - 1, 0); x1, y1 = min(int(max(x)) + 2, W), min(int(max(y)) + 2, H)
    im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((u - x0) * k, (v - y0) * k) for u, v in p], fill=255); m = np.zeros((H, W)); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.; return m


def strokes(items, k=4):
    im = Image.new('L', (W * k, H * k)); g = ImageDraw.Draw(im)
    for p, w in items: g.line([(x * k, y * k) for x, y in p], fill=255, width=round(w * k), joint='curve')
    return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def windows(c):
    lu = c @ L; thin = ndi.grey_closing(lu, (1, 5)) - lu; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; rails = strokes(RAILS)
    for n, level, p, cols, trans, doors in WIN:
        a = area(p); x0, x1, y0, y1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p); t = (Y - y0) / (y1 - y0); own = a.copy()
        up = Y < doors - 4 if doors else np.ones((H, W), bool)
        for x in cols: own *= 1 - np.clip(1.6 - np.abs(X - x), 0, 1) * up
        for ya, yb, h in trans: own *= 1 - np.clip(h + .5 - np.abs(Y - ya - (yb - ya) * (X - x0) / (x1 - x0)), 0, 1)
        if doors: own *= np.where(Y > doors - 3, np.clip(sum(np.clip(X + .5 - u, 0, 1) * np.clip(v - X + .5, 0, 1) for u, v in LEAVES[n]), 0, 1) * np.clip(Y - doors - 1.5, 0, 1), 1)
        if n == 'lantern': own *= ss(20, 8, thin) * ss(58, 82, lu)
        else: own *= 1 - rails
        q = ndi.gaussian_filter(lu, 1.0); mid = np.median(q[own > .5]); room = np.clip(.86 + .16 * (q - mid) / (mid + 14), .6, 1)
        if n == 'lantern': own *= np.clip(.70 + .30 * t, 0, 1) * np.clip(1 - .25 * np.abs((X - 874) / 150) ** 2, .6, 1) * room
        else:                                                                                            # a hall behind the glass: ceiling with rows of lights, columns, darker floor and people-high furniture
            rng = np.random.default_rng(len(n) * 7 + int(x0)); lamp = np.exp(-((t - .16) / .07) ** 2) * (.5 + .5 * np.cos((X - x0) / 9.)) ** 3; wall = np.interp(X[0], np.arange(x0 - 20, x1 + 21, 9.), rng.uniform(.70, 1., len(np.arange(x0 - 20, x1 + 21, 9.)))); col = 1 - .38 * sum(np.exp(-np.abs((X - x) / 2.6) ** 4) for x in np.arange(x0 + rng.uniform(8, 26), x1, 41.)) * ss(.10, .2, t); low = np.interp(X[0], np.arange(x0 - 20, x1 + 21, 5.), rng.uniform(.0, .42, len(np.arange(x0 - 20, x1 + 21, 5.))))
            own *= np.clip(room * wall[None] * col * (1 - .22 * ss(.3, .9, t) - low[None] * ss(.62, .74, t)) * (.86 + .30 * lamp), .30, 1)
        m = np.maximum(m, own); lit = np.maximum(lit, own * level); per[n] = dict(level=level, bbox_xyxy=[max(int(x0) - 1, 0), max(int(y0) - 1, 0), min(int(x1) + 2, W), int(y1) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def bowl(c, main):
    """Height v along the bowl and position u around it; both follow its cone, so the beams run along the rows of scales."""
    top, foot = np.interp(X, *BOWL_TOP), np.interp(X, *BOWL_FOOT); on = main * np.clip(Y - top + 1.5, 0, 1) * np.clip(foot - Y, 0, 1) * (X > 66) * (X < 1514)
    v = np.clip((foot - Y) / np.maximum(foot - top, 8), 0, 1.02); u = np.clip((X - 766 - 25 * v) / (633 + 90 * v), -1, 1); th = np.arccos(u); n = 30; d = ((th * n / np.pi) % 1 - .5) * np.pi / n * (633 + 90 * v)          # arc distance from the beam axis, px on the unrolled bowl
    w = 6.5 + 25 * v; beam = ss(1, .955, np.abs(u)) * np.exp(-np.abs(d / w) ** 2.2) * (1.10 * np.exp(-1.35 * v) + .05); wash = .15 + .40 * np.exp(-v / .11); lu = c @ L; rel = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .6), 1., axis=0, order=1)
    return on, np.clip((wash + beam) * np.clip(1 + .016 * rel, .72, 1.22), 0, .92) * on


def build(base, pl, near):
    c = base[..., :3]; lu = c @ L; main, front, back = pl['main'], pl['front'], pl['back']; paving = near; w, lit, per = windows(c); keep = np.where(X < 1465, main, np.maximum(main, back)); w *= keep; lit *= keep; g = ndi.gaussian_filter
    ceil = [np.clip((1.15 - np.hypot((X - x) / a, (Y - y) / b)) * b * 1.3, 0, 1) * main * (1 - np.minimum(w, 1)) for x, y, a, b in CEILING]; posts = [area(p) * front for _, _, p in POSTS]; l = np.maximum.reduce(ceil + posts)
    on, f = bowl(c, main); ringt = np.where(base[..., 3] > 127, Y, H).min(0); ring = main * (Y > ringt[None]) * np.clip(np.interp(X, *RING_LOW) - Y, 0, 1) * (X > 12) * (X < 1580); hub = (X > 690) & (X < 1060); ring *= np.where(hub, Y > np.interp(X, [690, 740, 880, 980, 1060], [268, 265, 264, 267, 272]), 1); fr = ring * (.46 + .10 * np.exp(-((Y - np.interp(X, *RING_LOW)) / 9) ** 2))
    slat = main * np.clip(Y - np.interp(X, *RING_LOW), 0, 1) * np.clip(np.interp(X, *BOWL_TOP) - Y, 0, 1) * (X > 24) * (X < 1572); fs = slat * (.10 + .55 * ss(34, 0, np.interp(X, *BOWL_TOP) - Y)) * ss(20, 60, lu)          # ribs under the eave catch the light that leaves the bowl
    cap = main * hub * (Y < 262) * (1 - ss(60, 90, lu) * (Y > 236)); fc = cap * .10
    sf, rm = np.interp(X, *SOFFIT), np.interp(X, *RAMPS); under = main * np.clip(Y - sf, 0, 1) * np.clip(rm - Y + 1, 0, 1) * (X > 44) * (X < 1462); pool = np.zeros((H, W))
    for x, y, a, b in CEILING: pool += np.exp(-np.hypot((X - x) / 46, (Y - y) / 26) ** 1.5)
    fu = under * np.clip(.40 + .42 * pool - .16 * ss(20, 80, Y - sf), 0, .88)
    lower = main * area([(0, 646), (62, 641), (186, 645), (345, 657), (108, 690), (108, 719), (0, 719)]); fu = np.maximum(fu, lower * .40 * np.exp(-((X - 25) / 75) ** 2)); lit *= 1 - l; w *= 1 - l
    # stairs and landing take the light of the entrance; walls and paving that of the three lanterns
    prof = np.clip(g((lit * (Y > 600) * (Y < 655)).max(0), 26), 0, 1); stair = main * area([(806, 650), (1172, 653.5), (1205, 661), (1366, 724), (1366, 733), (879, 737), (879, 691)]); d = np.clip(Y - 651, 0, None); fst = stair * np.clip((.62 * np.exp(-d / 38) + .10) * g(np.where(np.abs(X - 985) < 200, 1., .35), 45), 0, .8) * np.clip(.62 + .0085 * (lu - 90), .35, 1.15)
    wall = main * (1 - on) * (1 - under) * (Y > 540) + front * (1 - near); e, p = np.zeros((H, W)), np.zeros((H, W))
    for _, (x, y, h), _ in POSTS:
        k = h / 318; q = (y - HZ) / 70; p += .92 / (1 + ((X - x) / (225 * q ** .8)) ** 2 + ((Y - y) / np.where(Y > y, 62 * q, 26 * q)) ** 2) ** 1.3; e += .62 / (1 + ((X - x) / (150 * k)) ** 2 + ((Y - y + .28 * h) / (120 * k)) ** 2) ** 1.4
    fw = wall * (1 - np.exp(-1.1 * e)) * ss(538, 600, Y); z0 = np.clip(Y - np.interp(X, *FOOT), 0, None); door = .40 * np.exp(-np.abs((X - 1010) / 260) ** 3) * np.exp(-z0 / 34) + .34 * np.exp(-((X - 24) / 50) ** 2) * np.exp(-z0 / 16) + .30 * ss(1600, 1665, X) * np.exp(-z0 / 14); shade = np.ones((H, W))
    for x0, x1, y0, dy, lx in ((217, 334, 757, 9, 190), (1398, 1474, 741, 6, 1552), (1593, 1656, 731, 5, 1552)): cx = (x0 + x1) / 2; s = np.sign(cx - lx); shade -= .55 * np.exp(-np.abs((X - cx - s * (x1 - x0) * .42) / ((x1 - x0) * .50)) ** 4 - np.abs((Y - y0) / dy) ** 2)      # shadow of each planter, away from its lantern
    fp = paving * (1 - np.exp(-1.15 * (p + door))) * np.clip(shade, .3, 1)
    cool, warm = np.array([1.40, 1.42, 1.45]), np.array([1.34, 1.10, .74]); amb = np.array([1.28, 1.14, .90]); tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in ((f, c * cool + 6), (fr, c * [1.30, 1.31, 1.33] + 6), (fs, c * [1.5, 1.52, 1.56] + 8), (fc, c * [1.2, 1.2, 1.2]), (fu, c * warm + [16, 9, 2]), (fst, c * warm + [8, 4, 0]), (fw, c * amb + [8, 5, 1]), (fp, c * amb + [8, 5, 1])): rgb += col * (a * (1 - tot))[..., None]; tot += a * (1 - tot)
    rgb /= np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - l) * (1 - .92 * np.minimum(w * 1.5, 1)); post = front * (1 - near)
    for (_, (x, y, h), _), b in zip(POSTS, posts): zone = post * (np.abs(X - x) < np.where(Y > 700, 12, 30)) * (Y < y + 2); a = np.where(zone > .5, np.maximum(.10, .55 * np.exp(-np.clip(Y - (y - h), 0, None) / 40) * (Y > y - h + 6)) * (1 - b), a); rgb = np.where((zone > .5)[..., None], c * [1.5, 1.28, .95] + 10, rgb)
    a *= base[..., 3] / 255.; a[a < .012] = 0
    lp = 0
    for z, r in [(z, 5.) for z in ceil]: lp = lp + .5 * g(z, .5 * r) + .9 * g(z, 2.2 * r)
    for z, r in zip(posts, (13., 10., 7.)): lp = lp + .5 * g(z, .35 * r) + .9 * g(z, 1.4 * r) + 2.4 * g(z, 4.2 * r)
    wn = .10 * g(lit, 4) + .06 * g(lit, 16); fh = .05 * g(f + fr, 10) + .06 * g(f + fr, 38); ga = 1 - (1 - .75 * (1 - np.exp(-lp / .75))) * (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 212, 146] + wn[..., None] * [255, 200, 128] + fh[..., None] * [226, 232, 244]) / s, ga * 255])
    return w, l, ceil, posts, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, ceil, posts, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    names = [f'ceiling_{i + 1}' for i in range(len(ceil))] + [p[0] for p in POSTS]
    print(json.dumps({'windows': per, 'lamps': {n: dict(center_xy=[round(float((z * X).sum() / z.sum()), 1), round(float((z * Y).sum() / z.sum()), 1)], mask_pixels=int((z > .5).sum())) for n, z in zip(names, ceil + posts)}, 'surface_alpha_max': int(sf[..., 3].max())}))

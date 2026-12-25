#!/usr/bin/env python3
"""Lodz Manufaktura LIGHT: factory glazing without its bars, seven two-headed street lanterns, warm light rising along the brick piers, the tower, wall lamps of the
end range, the glazed entrance, light on the paving and its reflection in the channel; registered to BASE V2.

The arrangement is the project's own. The part of light_on_surfaces inside water_mask is a reflection and can be split off with that mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
VX = 1405.                                                                  # vanishing column of the long facade
# glazing: id, evening level (0 = dark), outline; brick, sills and bars are removed by colour. 'cool' panes mirror the sky and are brighter than their bars
BIG = [('up1', .8, 'cool', [(0, 72), (12, 79), (30, 92), (46, 110), (46, 353), (0, 345)]), ('up2', 0, 'cool', [(143, 150), (165, 150), (190, 161), (215, 181), (229, 199), (229, 405), (143, 385)]), ('up3', .84, 'cool', [(333, 238), (350, 239), (372, 253), (390, 272), (390, 460), (341, 446), (333, 446)]), ('up4', 0, 'cool', [(428, 278), (445, 280), (462, 294), (473, 311), (473, 473), (440, 468), (428, 470)]), ('up5', .86, 'cool', [(508, 316), (522, 317), (537, 329), (548, 345), (548, 495), (508, 484)]),
       ('low1', 1., 'warm', [(0, 457), (15, 462), (33, 477), (46, 491), (46, 756), (0, 756)]), ('low2', .96, 'warm', [(143, 496), (165, 490), (190, 494), (214, 507), (229, 521), (229, 752), (143, 752)]),
       ('portal_up', 1., 'warm', [(341, 572), (398, 527), (568, 558), (568, 645), (341, 624)]), ('portal_low', 1., 'warm', [(341, 646), (433, 652), (436, 663), (490, 666), (497, 659), (568, 662), (568, 774), (341, 781)])]
UPPER = [(625, 644, 364, 383, 489, .7), (670, 690.5, 388, 404, 503, 0), (715, 732.5, 407, 422, 516, .66), (755.5, 768, 426, 441, 528, 0), (788.5, 803, 440, 455, 539, .7), (823.5, 837, 456, 471, 549, 0), (855, 867.5, 470, 484, 558, .66), (886, 897, 483, 496, 566, .7), (920, 929, 498, 508, 577, 0), (943, 951, 509, 518, 583, .66), (963, 971, 518, 527, 590, 0), (981, 988, 525, 533, 595, .7),
         (1006, 1014, 537, 546, 603, .62), (1025, 1032, 545, 553, 608, 0), (1043, 1049, 553, 560, 613.5, .62), (1058, 1063.5, 559, 566, 617, .62), (1072, 1077, 565, 571, 621, 0), (1086, 1090.5, 571, 577, 624, .62)]      # left, right, head left, head right, sill, level
LOWER = [(626, 645, 585, 600, 741, .9), (670, 691, 591, 607, 741, .84), (715, 733, 602, 615, 740.5, .9), (755, 768, 608, 622, 740, .82), (790, 803.5, 615, 627, 739.5, .9), (823, 837, 621, 632, 739, .84), (855, 868, 627, 637, 738.5, .9), (885, 897, 633, 643, 738, .8), (920, 929.5, 641, 650, 738, .88), (943, 951, 646, 654, 738, .84), (963, 970, 650, 656, 738, .84), (982, 988, 653, 661, 738, .84),
         (1006, 1014, 658, 666, 738, .86), (1025.5, 1032, 662, 668, 737.5, .82), (1043, 1049, 665, 671, 737, .86), (1058, 1063.5, 668, 673, 737, .82), (1072.5, 1077, 670, 675, 737, .84), (1086, 1090.5, 673, 677, 737, .8)]
TOWER = [('t_top1', 1024.5, 367, 1035, 398, .58), ('t_top2', 1049, 366, 1060, 397, 0), ('t_top3', 1074, 364, 1085, 395, .6), ('t_mid1', 1032.5, 430.5, 1047, 472, 0), ('t_mid2', 1062, 429, 1077, 470.5, .62)]
SLITS = [('s1', 1120, 519, 1124, 556, 0), ('s2', 1127.5, 522, 1131.5, 559, .5), ('s3', 1120, 583, 1124, 630, .55), ('s4', 1127.5, 586, 1131.5, 633, 0), ('s_door', 1120.5, 672, 1127, 698, .7), ('n1', 1146, 597, 1149.5, 640, .5), ('n2', 1153.5, 600, 1157.5, 643, 0), ('n3', 1162, 603, 1165, 645, .5), ('n4', 1169.5, 606, 1172.5, 647, .5), ('n5', 1146, 679, 1149.5, 735, .7), ('n6', 1153.5, 680, 1157.5, 735, .7), ('n7', 1161.5, 682, 1165, 735, .7), ('n8', 1169.5, 683, 1173, 735, .7)]
WING = [('w_up1', 1223.5, 629.5, 1242, 666, 0), ('w_up2', 1257, 629, 1275.5, 666, .66), ('w_up3', 1291, 629, 1309, 665.5, 0), ('w_low1', 1223.5, 691, 1242, 734, .8), ('w_low2', 1257, 691, 1275.5, 734, .8), ('w_low3', 1291, 691, 1309, 734.5, .76)]
HALLS = [('hall1', 1349, 1393, 614.5, .82), ('hall2', 1417.5, 1461.5, 614.5, .7), ('hall3', 1485.5, 1531.5, 613, .84), ('hall4', 1566, 1613.5, 611.5, .74), ('hall5', 1640, 1688, 610.5, .82)]
arch = lambda x0, y0, x1, y1, r: [(x0, y0 + r)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + r - r * np.sin(t)) for t in np.linspace(.1, np.pi - .1, 13)] + [(x1, y0 + r), (x1, y1), (x0, y1)]
WIN = [(n, v, m, p) for n, v, m, p in BIG]
for tag, rows in (('mid_up', UPPER), ('mid_low', LOWER)): WIN += [(f'{tag}{i + 1}', min(1.12 * v, 1), 'slim', [(x0, a), (x0 + .35 * (x1 - x0), a - 1), (x0 + .7 * (x1 - x0), a + .35 * (b - a)), (x1, b), (x1, s), (x0, s)]) for i, (x0, x1, a, b, s, v) in enumerate(rows)]
WIN += [(n, v, 'cool', arch(x0, y0, x1, y1, (x1 - x0) / 2)) for n, x0, y0, x1, y1, v in TOWER] + [(n, v, 'slit', arch(x0, y0, x1, y1, 3)) for n, x0, y0, x1, y1, v in SLITS] + [(n, v, 'slim', arch(x0, y0, x1, y1, 5)) for n, x0, y0, x1, y1, v in WING]
for n, x0, x1, t, v in HALLS: WIN += [(n + '_up', v * .8, 'slim', arch(x0, t, x1, 679.5, 20)), (n + '_low', v, 'slim', [(x0, 688), (x1, 688), (x1, 733), (x0, 733)])]
# lantern bowls: outline, radius of the glow, lamp foot (x, y), height of the head above the paving in px
BOWLS = [([(286, 392.3), (293, 391.5), (305, 391.5), (312.5, 393), (310, 399), (300, 401), (289, 399.6)], 9), ([(360, 410.5), (383, 410.5), (381, 417), (376, 423), (370.5, 426), (365, 423), (361.5, 417)], 9), ([(760.5, 534.5), (775, 534), (773.5, 538), (770, 540.3), (764, 539.6), (761, 537)], 5.5), ([(790.5, 541.5), (803, 541.5), (801.5, 544.5), (799, 547.8), (795, 548.6), (792, 546)], 5.5)]
SMALL = [(963, 604, 3.6, 1.7), (982, 607.4, 3.6, 1.7), (1096, 638.8, 2.8, 1.4), (1108.4, 639.6, 2.6, 1.4), (1172.2, 659, 2.1, 1.3), (1183.6, 660.4, 2.1, 1.3), (1214.8, 668.8, 1.9, 1.2), (1223.4, 669.8, 1.9, 1.2), (1254.8, 679.8, 1.6, 1.1), (1262.6, 680.4, 1.6, 1.1)]
LAMPS = [(335, 834, 434), (784, 788, 250), (972.5, 774, 169), (1101, 757, 118), (1179, 752, 92), (1219.5, 751, 82), (1258, 748, 68)]
FOOT = ([0, 78, 148, 233, 340, 567, 624, 760, 920, 1100, 1160, 1220, 1671], [811, 808, 803, 799, 790, 777, 775, 767.5, 759.5, 751, 748.5, 745, 745])
EAVE = ([0, 150, 275, 345, 570, 640, 730, 920, 1000, 1100], [-60, 10, 78, 118, 246, 294, 345, 455, 500, 556])
PIERS = [95, 284, 409, 491, 590, 657, 702, 743.5, 779, 813, 846, 877, 908.5, 936, 957, 976, 997, 1019.5, 1037.5, 1053.5, 1068, 1081.5]       # between the windows
SCONCES = [(1326.5, 683), (1405, 683), (1473.5, 682.5), (1550, 681), (1627, 682)]                     # dark wall lamps already present in BASE


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def area(p, k=6):
    x, y = [q[0] for q in p], [q[1] for q in p]; x0, y0 = max(int(min(x)) - 1, 0), max(int(min(y)) - 1, 0); x1, y1 = min(int(max(x)) + 2, W), min(int(max(y)) + 2, H)
    im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((u - x0) * k, (v - y0) * k) for u, v in p], fill=255); m = np.zeros((H, W)); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.; return m


def windows(c, metal):
    """Panes: not brick, and either brighter than the bars or without their blue-grey paint."""
    lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .5); br = c[..., 2] - c[..., 0]; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, mode, p in WIN:
        a = area(p); own = a * (1 - metal)
        if mode == 'slit': own = own * ss(112, 78, lu) * .9
        else:
            pale = ss(62, 88, lu) if mode == 'cool' else ss(86, 112, ndi.gaussian_filter(lu, .8)); room = np.maximum(ss(12, -4, br), ss(84, 58, lu)) if mode == 'slim' else ss(15, -5, ndi.gaussian_filter(br, .45)); glass = np.maximum(pale, room * ss(14, 36, lu))
            own = own * glass * (ss(62, 44, rb) if 'portal' not in n else 1); q = ndi.gaussian_filter(lu, .8); mid = np.median(q[own > .5]); y0, y1 = min(v[1] for v in p), max(v[1] for v in p); t = (Y - y0) / (y1 - y0); own = own * np.clip(.74 + .60 * (q - mid) / (mid + 12), .36, 1) * (1 - .30 * ss(.35, 1, t) - .12 * ss(.35, 0, t))      # rooms, curtains and shelves behind the glass keep their depth
        m = np.maximum(m, own); lit = np.maximum(lit, own * level); x, y = [q[0] for q in p], [q[1] for q in p]
        per[n] = dict(level=round(level, 3), bbox_xyxy=[max(int(min(x)) - 1, 0), max(int(min(y)) - 1, 0), min(int(max(x)) + 2, W), int(max(y)) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def bowls(): return [(area(p), r) for p, r in BOWLS] + [(np.clip((1.12 - np.hypot((X - x) / a, (Y - y) / b)) * b * 1.4, 0, 1), a * .62) for x, y, a, b in SMALL]


def flood(c, pl):
    """Beams stand at the piers and widen upwards; their width follows the perspective of the facade."""
    lu = c @ L; foot, eave = np.interp(X, *FOOT), np.interp(X, *EAVE); v = np.clip((foot - Y) / (foot - eave), 0, 1.3); scale = np.clip(VX - X, 60, None) / VX; e = np.zeros((H, W)); tower = area([(985, 310), (1150, 310), (1150, 505), (1100, 548), (1100, 556), (985, 494)]); hall = pl['main'] * (X < 1222)
    for x in PIERS: w = 60 * np.clip((VX - x) / VX, .05, 1); e += np.exp(-np.abs((X - x) / (w * (.30 + .72 * v))) ** 2) * (1.0 * np.exp(-1.9 * v) + .06)
    long = np.clip(.07 + .10 * np.exp(-2.2 * v) + .74 * e, 0, .88) * ss(1100, 1090, X) * (1 - tower)
    side = (.10 + .56 * np.exp(-np.clip(foot - Y, 0, None) / 60) + .20 * np.exp(-np.abs((X - 1141) / 5) ** 2)) * ss(1098, 1106, X) * (1 - tower)
    rise = np.clip((490 - Y) / 165, 0, 1.1); beams = np.exp(-((X - 1014) / (7 + 13 * rise)) ** 2) + np.exp(-((X - 1091) / (7 + 13 * rise)) ** 2) + .55 * np.exp(-((X - 1054) / (8 + 14 * rise)) ** 2); front = X < 1115
    tw = tower * np.where(front, .13 + .66 * beams * np.exp(-.85 * rise), .12 + .30 * np.exp(-1.4 * rise)) * ss(322, 332, Y + .05 * (X - 990)); sky = np.where((Y < eave - 2) & (tower < .5) & (X < 1100), .16, 1.); f = (long + side) * sky + tw
    back = np.zeros((H, W))
    for x, y in SCONCES: q = np.abs(Y - y); back += .80 * np.exp(-((X - x) / (6 + .24 * q)) ** 2) * np.exp(-q / 40) * ss(0, 5, q)
    back = np.clip(back + .10 + .10 * np.exp(-np.clip(745 - Y, 0, None) / 40), 0, .88) * ss(578, 586, Y); back = np.where(X < 1317, .09 + .26 * np.exp(-np.clip(745 - Y, 0, None) / 45), back) * ss(596, 606, Y)
    relief = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); return np.clip((f * hall + back * pl['back']) * np.clip(1 + .020 * relief, .78, 1.16), 0, .9)


def street(pl, paving, lit):
    """Pools of the lanterns on paving and walls; light of the shop windows and of the entrance on the paving in front of them."""
    g, w = np.zeros((H, W)), np.zeros((H, W)); wall = np.maximum(pl['main'], pl['back']); foot = np.interp(X, *FOOT)
    for x, y, h in LAMPS: d = max((y - 713.) / 121, .24); g += .95 / (1 + ((X - x) / (235 * d)) ** 2 + ((Y - y) / (38 * d)) ** 2) ** 1.35
    for (x, y, h), k in zip(LAMPS, (1, .60, .42, .30, .24, .21, .18)): yy = y - h + 8; w += .60 / (1 + ((X - x) / (74 * k)) ** 2 + ((Y - yy - 26 * k) / (80 * k)) ** 2) ** 1.4 * ss(-34, 8, Y - yy + 26 * (1 - k))
    prof = np.clip(ndi.gaussian_filter1d((lit * (Y > 640)).max(0), 9), 0, 1); d = np.clip(Y - foot, 0, None); sill = np.clip(1.2 * np.clip(VX - X, 90, None) / VX, 0, 1); spill = .62 * prof[None] * np.exp(-d / (5 + 30 * sill)); far = .46 * ss(1225, 1330, X) * np.exp(-d / 13); port = .66 * np.exp(-np.abs((X - 455 - .9 * d) / (118 + 1.1 * d)) ** 4) * np.exp(-d / 42)
    return (1 - np.exp(-1.1 * w)) * wall, (1 - np.exp(-1.15 * (g + spill + far + port))) * paving


def canopy(c, pl):
    """Glass roof and trusses above the entrance, lit from the hall; its outer edge stays dark."""
    u = area([(345, 492), (438, 487), (446, 492), (660, 551), (585, 556), (396, 523)]); lu = c @ L; return u * pl['main'] * (.30 + .60 * ss(55, 150, lu))


def build(base, pl, near, water, channel):
    c = base[..., :3]; paving = near * (1 - water); metal = pl['front'] * (1 - near); w, lit, per = windows(c, metal); lm = bowls(); l = np.maximum.reduce([z for z, _ in lm]); w *= 1 - l; lit *= 1 - l
    f = flood(c, pl); sw, sg = street(pl, paving, lit); can = canopy(c, pl); red = ss(18, 60, c[..., 0] - c[..., 2])[..., None]; warm = np.array([1.30, 1.12, .84]) * red + np.array([1.12, 1.0, .80]) * (1 - red)
    parts = [(f, c * warm + [8, 4, 1]), (sw, c * [1.24, 1.02, .70] + [10, 5, 0]), (can, c * [1.42, 1.16, .76] + [16, 9, 2]), (sg, c * [1.24, 1.0, .70] + [10, 5, 0])]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb += col * (a * (1 - tot))[..., None]; tot += a * (1 - tot)
    rgb /= np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - l) * (1 - .9 * w) * (1 - metal); pool = paving * channel * ss(0, 12, ndi.gaussian_filter(c[..., 2] - c[..., 0], .6)); a *= 1 - .62 * pool        # the painted basin walls lie below the kerb, out of the light
    # planters and posts take a little light from the paving and their own heads
    post = metal * (.16 + .30 * np.exp(-np.clip(Y - 440, 0, None) / 60) * (X < 420)) * (1 - l); a = np.maximum(a, post); rgb = np.where((metal > .5)[..., None], c * [1.5, 1.2, .82] + 10, rgb)
    # channel: facade, windows and bowls mirrored at the wall foot, drawn out downwards and broken by the ripples of BASE
    night = c * [.34, .40, .56] * (1 - a[..., None]) + rgb * a[..., None]; night = night * (1 - lit[..., None]) + np.array([240, 176, 96]) * lit[..., None]; night *= (np.maximum(pl['main'], pl['back']))[..., None] * (1 - near[..., None])
    for z, _ in lm: night += ndi.gaussian_filter(z, 1.2)[..., None] * [255, 206, 130]
    my = np.clip(2 * (812 - .0576 * X) - Y + 4, 0, H - 1); mir = np.dstack([ndi.gaussian_filter(ndi.map_coordinates(ndi.gaussian_filter(night[..., i], (5, 1.2)), [my - .5, X - .5], order=1), (4, .9)) for i in range(3)])
    lw = c @ L; rip = np.clip(1 + (ndi.gaussian_filter(lw, .5) - ndi.gaussian_filter(lw, (5, 14))) / 60, .7, 1.25); s = mir.max(2) / 255. * rip; ra = np.clip(1.0 * s, 0, .58) * water; rc = mir / np.maximum(mir.max(2, keepdims=True), 1e-3) * 205
    rgb = rgb * (1 - water[..., None]) + rc * water[..., None]; a = np.where(water > .5, ra, a); a *= base[..., 3] / 255.; a[a < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for z, r in lm: lp = lp + .7 * g(z, .45 * r) + 1.1 * g(z, 1.6 * r) + 2.6 * g(z, 4.2 * r)
    wn = .12 * g(lit, 3) + .05 * g(lit, 12); fh = .035 * g(f, 14) + .03 * g(f, 40); ga = 1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 206, 134] + wn[..., None] * [255, 200, 128] + fh[..., None] * [255, 206, 146]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--water', type=Path, required=True); ap.add_argument('--channel', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; wm = np.asarray(Image.open(a.water).convert('L')) / 255.; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255., (wm > .5) * 1., np.asarray(Image.open(a.channel).convert('L')) / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    names = ['lamp1_left', 'lamp1_right', 'lamp2_left', 'lamp2_right'] + [f'lamp{i // 2 + 3}_{("left", "right")[i % 2]}' for i in range(len(SMALL))]
    print(json.dumps({'windows': per, 'lamps': {n: dict(center_xy=[round(float((z * X).sum() / z.sum()), 1), round(float((z * Y).sum() / z.sum()), 1)], mask_pixels=int((z > .5).sum())) for n, (z, _) in zip(names, lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

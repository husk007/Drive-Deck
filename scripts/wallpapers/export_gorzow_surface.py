#!/usr/bin/env python3
"""Gorzow Cathedral SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
Snow lies on roofs, the helm, string courses, sills, lamps, signal mast, planters, shrubs, boughs, pavement and street; wheel tracks and rails show through. Panes, arches and walls stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_gorzow_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(831., 1.7, 1400.); g = ndi.gaussian_filter; one = np.ones((H, W)); P = lambda *p: [R.F(*q) for q in p]
STEEP = [P((964, 476), (990, 448), (998, 412), (1010, 388), (1042, 364), (1054, 352), (1162, 350), (1200, 377), (1223, 412), (1236, 456), (1263, 479), (1183, 435), (1061, 435)), P((1071, 238), (1076, 215), (1096, 201), (1115, 201), (1134, 212), (1142, 238))]
ROOFS = [P((768, 853), (929, 570), (967, 576), (1065, 705), (1136, 772), (903, 737), (780, 846)), P((1258, 638), (1279, 639), (1338, 723), (1452, 827), (1240, 783), (1240, 757), (1258, 748)), P((396, 1552), (663, 1305), (694, 1262), (772, 1221), (772, 1284), (640, 1398), (512, 1512), (498, 1524)), P((612, 1543), (655, 1490), (771, 1305), (763, 1500))]
LEDGES = [(P((898, 1343), (1180, 1362), (1466, 1380)), 1.8), (P((768, 1391), (896, 1337)), 1.7), (P((1108, 575), (1132, 570)), 1.4), (P((1132, 570), (1234, 591)), 1.5), (P((1158, 1326), (1204, 1327)), 1.5), (P((1146, 1579), (1238, 1580)), 1.6), (P((1156, 1072), (1212, 1078)), 1.4), (P((948, 1786), (990, 1788)), 1.5), (P((1070, 1788), (1112, 1788)), 1.5), (P((1274, 1788), (1314, 1789)), 1.5), (P((1394, 1788), (1438, 1789)), 1.5), (P((810, 1572), (842, 1566)), 1.4),
          (P((1050, 1060), (1100, 1064)), 1.3), (P((1262, 1086), (1330, 1092)), 1.3), (P((1052, 245), (1088, 229)), 1.3), (P((1088, 229), (1124, 229)), 1.3), (P((1124, 229), (1161, 246)), 1.3), (P((1053, 331), (1088, 311)), 1.3), (P((1088, 311), (1126, 311)), 1.3), (P((1126, 311), (1163, 331)), 1.3), (P((536, 1684), (600, 1685)), 1.4), (P((718, 1782), (742, 1780)), 1.3),
          ([(0, 482), (38, 504)], 2.6), ([(38, 504), (60, 518), (81, 533)], 2.4), ([(82, 533), (101, 573)], 2.2), ([(41, 508), (72, 512)], 2.), ([(0, 553), (62, 561)], 1.8), ([(0, 632), (31, 634)], 1.8), ([(0, 654), (32, 664)], 1.8), ([(0, 738), (52, 740)], 1.8), ([(0, 759), (54, 763)], 2.2), ([(54, 763), (84, 776)], 2.0), ([(63, 641), (84, 656)], 1.5), ([(62, 672), (82, 682)], 1.5)]
RAILS = [[(205, 941), (300, 914), (372, 899), (392, 888), (381, 880), (330, 869)], [(322, 941), (425, 908), (450, 893), (436, 883), (360, 868)], [(540, 941), (596, 916), (612, 902), (590, 890), (480, 870), (380, 856)], [(650, 941), (684, 918), (686, 906), (664, 894), (560, 874), (430, 857)]]
KERB = [(330, 846), (500, 858), (600, 868), (700, 879), (800, 888), (930, 895), (1100, 899), (1300, 896), (1500, 887), (1672, 879)]


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); n = 0
    pl = lambda p: np.maximum(poly(p), 0); val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind
    for h in R.houses():
        b = h[2]; m = pl(R.on_house(h, 0, [(1612, 660.4), (1612 + 40 * b, 660.4), (1612 + 40 * b, 697), (1612, 697)])) * (ob if h[1] == 1 else om) * (1 - ex['hall']); q = np.clip(.96 - .20 * ss(1.0, 2.2, wind) - .22 * ss(-6, -22, hp), 0, 1); A = merge(A, m * q, val)
        for y, t in ((698.5, 1.7), (751.5, 1.3), (789, 1.2), (739.5, 1.2), (838, 1.2)):
            if h[1] == 1 and y != 698.5: continue
            if y in (698.5, 789): spans = [(1612, 1612 + 40 * b, 0)]
            else: spans = [(1618, 1647, i) for i in range(b) if not (y == 838 and i == h[3])]
            for x0, x1, i in spans:
                (a0, b0), (a1, b1) = R.on_house(h, i, [(x0, y), (x1, y)])
                if a1 - a0 < 5 or a0 > W - 5: continue
                n += 1; a, s = ledge([(a0, b0), (min(a1, W), b1)], t if h[1] == 2 else 1.1, .5, 9900 + n); A = merge(A, a * (ob if h[1] == 1 else om) * (1 - ex['hall']) * .9, s)
    hall = om * (ex['hall'] > 0)
    for p in ROOFS: q = np.clip(.95 - .20 * ss(.9, 2.2, wind) - .10 * ss(-7, -24, hp), 0, 1); A = merge(A, pl(p) * hall * ss(196, 170, lu) * q, val)
    streak = noise((H, W), (7, 1.6), 9803)
    for p in STEEP: A = merge(A, pl(p) * hall * np.clip(.62 - .34 * ss(.2, 1.5, streak), 0, 1), val)
    r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 700) * (Y > 118); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(g(rim(ob, 2), .5), 0, 1) * ob * .5, .95 * one); lip = ndi.grey_dilation(om, (5, 1))
    for p, t in LEDGES: n += 1; a, s = ledge(p, t, .7, 9800 + n); A = merge(A, a * lip * .95, s)
    foot = np.clip(om + ob, 0, 1) * ss(3., 0, R.foot - Y + 1.2 * noise((H, W), (1, 5), 9804)); A = merge(A, foot * .8, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; st = ex['street'] * of; hp = lu - g(lu, (1.6, 5)); depth = ss(846, 890, Y); rel = G.relief(9850, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one
    kerb = np.interp(X, *zip(*KERB)); island = poly([(0, 845), (285, 860), (332, 876), (336, 888), (300, 902), (150, 926), (0, 941)]); road = ss(-1, 1.5, Y - kerb) * (1 - island) * (X > 0); road = np.where(X < 330, (1 - island) * ss(840, 844, Y), road)
    rails = np.maximum.reduce([poly([(x, y - .9) for x, y in p] + [(x, y + 1.1) for x, y in p[::-1]]) for p in RAILS]); wheel = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(0, 990), (600, 922), (1100, 914), (1672, 900)], .34, .75), ([(300, 990), (800, 936), (1200, 925), (1672, 912)], .34, .75), *[(p, .42, .6) for p in RAILS])])
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(560, 862), (700, 866), (870, 884), (960, 878), (1030, 868), (1250, 866), (1672, 866)], .5, .85), ([(900, 862), (930, 876), (960, 890)], .4, .8), ([(1672, 870), (1420, 876), (1240, 886)], .32, .8))]) * (1 - road)
    prints = ss(-.2, 1., G.field(.55, 9853) + .5 * G.field(1.2, 9854)); thin = ss(.7, 2.0, G.field(4., 9855) + .7 * G.field(1.4, 9856)); joint = ss(-3, -13, hp) * depth
    cover = .97 - walk * (.18 + .42 * prints) - road * (.12 + .46 * wheel + .10 * prints) - thin * (.18 + .28 * joint) - .10 * joint - .85 * rails; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) - road * (.03 + .13 * wheel) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255. * ss(0, 1, noise((H, W), (1, 3), 9857) * .8 + 1.6)), A[1])      # trunks stand in the snow, not under it
    A = merge(A, boughs(tw, 9851)[0] * .85, .95 * one)
    sh = ex['shrub'] * of; a, s = clumps(np.dstack([base[..., :3], sh * 255]), -.35, .75, 2.2); A = merge(A, g(a, .4) * sh * .94, s + .08); A = merge(A, np.clip(g(rim(sh, 3), .6) * 1.2, 0, 1) * sh * .9, .97 * one); n = 0
    for x0, y0, x1, y1 in R.PLANTERS: n += 1; a, s = ledge([(x0 - .5, y0 + 1), ((x0 + x1) / 2, y0 - 1.5), (x1 + .5, y0 + 1)], 4.2, 1.2, 9860 + n); A = merge(A, a * .96, s)
    # lamp heads, arms of the tram poles, signal mast and signals, collars and tops of the poles
    for p, t in [([(x - 9, y - 1.3), (x + 9, y - 1.3)], 1.9) for x, y in R.HEADS.values()] + [([(153, 540), (236, 540)], 1.5), ([(327, 643), (396, 644)], 1.2), ([(138.5, 442), (153.5, 442)], 3.), ([(319.5, 610), (327.5, 610)], 2.), ([(1384, 656), (1404, 636), (1432, 620.5), (1472, 610.5), (1576, 600.5)], 2.2), ([(1575, 583.5), (1591, 583.5), (1606, 586.5)], 2.8), ([(1376, 739.5), (1389, 739.5), (1398, 744)], 2.2), ([(1355, 741), (1366, 739)], 2.)] + [([(x, t), (x + 28, t)], 1.2) for x, t in ((519, 663.6), (1184, 639.6), (1524, 633.6))]: n += 1; a, s = ledge(p, t, .6, 9860 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'brick': ((170, 90, 60), .60), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'stone': ((150, 150, 150), .65), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; hall = (ex['hall'] > 0) * om; tile = np.zeros((H, W)); metal = np.zeros((H, W))
    for h in R.houses(): b = h[2]; tile = np.maximum(tile, poly(R.on_house(h, 0, [(1612, 647), (1612 + 40 * b, 647), (1612 + 40 * b, 698), (1612, 698)])) * (ob if h[1] == 1 else om) * (hall == 0))
    for p in ROOFS[2:]: tile = np.maximum(tile, poly(p) * hall)
    for p in ROOFS[:2] + [P((1040, 20), (1175, 20), (1175, 345), (1236, 456), (1266, 482), (1183, 435), (1061, 435), (960, 480), (990, 440), (1040, 345))]: metal = np.maximum(metal, poly(p) * hall)
    arch = poly(P((1146, 1862), (1146, 1800), (1188, 1733), (1230, 1800), (1230, 1862))) * hall; o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', ob), ('plaster', om), ('brick', hall), ('roof_tile', tile), ('metal', metal), ('paving', ex['street'] * of), ('stone', ex['planter'] * of), ('grass', ex['shrub'] * of), ('metal', ex['iron'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)) * (1 - .8 * arch); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/gorzow-katedra')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

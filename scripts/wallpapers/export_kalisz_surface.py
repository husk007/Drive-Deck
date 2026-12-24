#!/usr/bin/env python3
"""Kalisz Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, trunks_front, crowns_<season>_front, BASE front, ground_<season>, snow_cover_front.
Snow lies on roofs, cornices, gables, sills, finials, lamps, benches, planters, shrubs, boughs and the paving. Panes, arches and walls stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_kalisz_base_v2 as R
from export_hiellego_surface import ledge
from export_kalisz_light import BOX, FA, FB
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(821., 1.7, 1400.); g = ndi.gaussian_filter; one = np.ones((H, W)); P, PA, PB = (lambda *p: [R.F(*q) for q in p]), (lambda *p: [FA(*q) for q in p]), (lambda *p: [FB(*q) for q in p])
EAVE = np.interp(X, [0, 140, 222, 222.5, 345, 360, 482, 1189, 1243, 1243.5, 1343, 1456, 1456.5, 1537, 1672], [629, 647, 653, 685, 704, 701, 712, 688, 680, 746, 740, 730, 662, 656, 638])
# town hall: cornices, gable, string course, tower (photo points, enlargement points), depth of snow
LEDGES = [(P((721, 732), (955, 648)), 2.6), (P((955, 648), (1124, 755)), 2.6), (P((753, 696), (952, 625)), 1.4), (P((952, 625), (1097, 718)), 1.4), (P((389, 1113), (749, 1018)), 2.2), (P((353, 1151), (870, 1011)), 2.4), (P((870, 1012), (1127, 1118)), 2.4), (P((262, 1296), (371, 1272)), 2.2), (P((240, 1365), (340, 1346)), 2.4),
          (P((332, 1305), (576, 1105)), 2.4), (P((576, 1105), (870, 1210)), 2.6), (PA((390, 590), (1280, 412)), 2.2), (P((870, 1205), (985, 1232)), 2.4), (P((985, 1140), (1127, 1119), (1352, 1070)), 2.6), (P((1364, 1072), (1465, 1127), (1590, 1198), (1729, 1268), (1802, 1305)), 2.6), (P((985, 1233), (1372, 1168)), 2.6), (P((1372, 1168), (1510, 1230), (1740, 1335), (1820, 1368)), 2.6),
          (PA((45, 1266), (222, 1240)), 2.2), (PA((222, 1240), (1285, 1163)), 2.6), (PA((1285, 1163), (1515, 1186)), 2.4), (PB((75, 1186), (840, 1120)), 2.6), (PB((840, 1120), (1440, 1200), (1700, 1225)), 2.4), (PA((362, 890), (508, 874)), 1.8), (PA((634, 854), (792, 838)), 1.8), (PA((930, 818), (1110, 798)), 1.8), (PA((365, 1160), (508, 1158)), 1.8), (PA((634, 1138), (794, 1134)), 1.8), (PA((930, 1108), (1108, 1106)), 1.8), (PA((1350, 302), (1445, 332)), 1.6),
          (PB((126, 860), (300, 844)), 1.8), (PB((420, 826), (608, 806)), 1.8), (PB((140, 795), (290, 776)), 1.6), (PB((433, 752), (600, 737)), 1.6), (PB((130, 1118), (300, 1104)), 1.6), (PB((425, 1096), (610, 1084)), 1.6), (PB((130, 1444), (285, 1438)), 1.6), (PB((428, 1434), (590, 1428)), 1.6)]


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9701) + .5 * noise((H, W), (2, 5), 9702); hall = ex['hall']; house = om * (1 - np.clip(hall, 0, 1))
    red = ss(34, 56, g(c[..., 0] - c[..., 2], .8)); roof = house * ss(1.5, -1.5, Y - EAVE); stack = np.zeros((H, W))
    for x0, x1, y0, y1 in ((201, 225, 607, 631), (244, 268, 614, 641), (311, 334, 632, 655), (1273, 1293.5, 696.5, 713), (1371, 1390, 685, 702)): stack = np.maximum(stack, ((X >= x0) & (X < x1) & (Y > y0 + 3) & (Y < y1)) * 1.)
    tile = roof * (1 - stack) * np.maximum(red, ndi.grey_closing(red * roof, (5, 5))); wallish = ss(150, 175, g(lu, .8)) * (1 - red); A = merge(A, tile * (1 - wallish) * np.clip(.95 - .26 * ss(.9, 2.2, wind) - .16 * ss(-7, -24, hp), 0, 1), .93 + .005 * np.clip(hp, -20, 10) + .02 * wind)
    r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 760) * (Y > 100); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(g(rim(ob, 2), .5), 0, 1) * ob * .5, .95 * one)
    lip = ndi.grey_dilation(om, (5, 1)); n = 0
    for p, t in LEDGES: n += 1; a, s = ledge(p, t, .7, 9710 + n); A = merge(A, a * lip * .95, s)
    # belfry roof under the lantern, eaves and sills of the houses, side wall sills
    q = np.maximum(poly(P((774, 551), (873, 500), (884, 480), (971, 482), (1049, 541), (1075, 563), (1068, 572), (945, 486), (781, 553))), 0); A = merge(A, g(q, .4) * om * .9, .95 * one)
    for a0, a1, y0, y1 in ((0, 140, 630, 648), (140, 222, 648, 655), (223, 345, 686, 705), (361, 402, 702, 707), (402, 482, 707, 714), (1243, 1343, 747, 741), (1343, 1456, 741, 731), (1457, 1536, 663, 657), (1537, 1672, 656, 639), (0, 222, 785, 785), (1457, 1672, 792, 792)): n += 1; a, s = ledge([(a0, y0), (a1, y1)], 1.8, .6, 9710 + n); A = merge(A, a * om * (1 - hall) * .9, s)
    for m, p, _ in BOX:
        if m[:5] in ('front', 'wing_'): continue
        (x0, _), (x1, _), (x2, y2), (x3, y3) = p; n += 1; k = (y2 - y3) / max(x2 - x3, 1); e = 1.6 if m[0] != 's' else 3.0; a, s = ledge([(x3 - 1.4, y3 + 1.9 - 1.4 * k), (x2 + e, y2 + 1.9 + e * k)], 1.4, .6, 9760 + n); A = merge(A, a * om * .92, s)
    foot = om * ss(3., 0, R.foot - Y + 1.2 * noise((H, W), (1, 5), 9703)); dark = ss(100, 80, g(lu, 1.)) * hall; A = merge(A, foot * (1 - dark) * .8, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; om = rd('occlusion_main')[..., 3] / 255.; st = ex['street'] * of; hp = lu - g(lu, (1.6, 5)); depth = ss(858, 900, Y); rel = G.relief(9750, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one
    tw = rd('trunks_front'); A = merge(A, boughs(tw, 9751)[0] * (1 - of) * .85, .95 * one)
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(560, 941), (600, 890), (612, 862), (614, 857)], .5, .85), ([(1100, 941), (930, 885), (742, 862), (700, 858)], .4, .8), ([(1320, 935), (1100, 880), (880, 862), (800, 858)], .32, .8), ([(365, 915), (420, 880), (440, 858), (452, 848)], .3, .7))]); prints = ss(-.2, 1., G.field(.55, 9753) + .5 * G.field(1.2, 9754)); thin = ss(.7, 2.0, G.field(4., 9755) + .7 * G.field(1.4, 9756)); joint = ss(-3, -13, hp) * depth
    cover = .97 - walk * (.18 + .42 * prints) - thin * (.20 + .30 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    sh = ex['shrub'] * of; a, s = clumps(np.dstack([base[..., :3], sh * 255]), -.35, .75, 2.2); A = merge(A, g(a, .4) * sh * .94, s + .08); A = merge(A, np.clip(g(rim(sh, 3), .6) * 1.2, 0, 1) * sh * .9, .97 * one)
    # kerb tops, bench seats and backs, bins, lamps
    kerb = np.maximum(poly([(0, 894), (70, 896), (195, 886), (195, 889), (70, 900), (0, 898)]), np.maximum(poly([(319, 881), (358, 881), (358, 883.5), (319, 884)]), np.maximum(poly([(1466, 894), (1552, 906), (1672, 906), (1672, 911), (1552, 911), (1466, 898)]), poly([(1366, 884), (1381, 885), (1381, 888), (1366, 887)])))); A = merge(A, g(kerb, .4) * of * .95, .96 * one); n = 0
    for p, t in [([(191, 865), (266, 861)], 3.0), ([(204, 889), (289, 884.5)], 3.6), ([(291, 863.5), (320, 863.5)], 3.2), ([(1421, 868), (1470, 873)], 3.0), ([(1393, 890), (1455, 896)], 3.4), ([(1381, 868), (1409, 868)], 3.2)] + [([(cx - w, y + 2), (cx - .5 * w, y - .45 * h), (cx, y - h), (cx + .5 * w, y - .45 * h), (cx + w, y + 2)], 3.0) for cx, y, w, h in ((257, 660, 14, 12), (294.5, 660, 14, 12), (1454.5, 614, 16, 13), (1500.3, 619, 15.5, 12))]: n += 1; a, s = ledge(p, t, .8, 9780 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
    r = ndi.grey_opening(rim(ss(.3, .7, g((ex['planter'] & ~ex['shrub']) * of, .6)), 3, 1), (1, 3)); A = merge(A, np.clip(1.2 * g(r, .5), 0, 1) * of * .85, .97 * one)
    for k in ('corner_front', 'corner_side'): x, y = R.WALL_LAMPS[k]; n += 1; a, s = ledge([(x - 4.5, y - 4.5), (x, y - 8), (x + 4.5, y - 4.5)], 1.6, .5, 9780 + n); A = merge(A, a * ndi.grey_dilation(om, (3, 3)) * .9, s)
    lamp = rd('lamps_mask')[..., 3] / 255.; t = tw[..., 3] / 255. * (Y > 700) * (1 - of); return A[0] * (1 - np.minimum(3 * lamp, 1)) * np.where((t > .3) & (abs(X - 92) > 60) & (abs(X - 1572) > 60), 1, 1), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'stone': ((150, 150, 150), .65), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); lu = g(c @ L, 1.); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; hall = ex['hall']; tile = om * (1 - hall) * (Y < EAVE) * ss(34, 56, g(c[..., 0] - c[..., 2], .8)); belfry = hall * (Y < 352) * ss(135, 110, lu); arch = hall * (Y > 780) * ss(108, 92, lu) * (X < 815); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('roof_tile', ob), ('plaster', om), ('roof_tile', tile), ('metal', belfry), ('paving', ex['street'] * of), ('stone', ex['planter'] * of), ('grass', ex['shrub'] * of), ('metal', ex['lamp'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)) * (1 - .8 * arch); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['plaster'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/kalisz-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((np.maximum(sb, sf)[..., 3] > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))

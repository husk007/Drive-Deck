#!/usr/bin/env python3
"""Bielsko-Biala town hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front (square, beds, lamps), ground_<season>, snow_cover_front. Panes and lantern glass stay dry and free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bielsko_base_v2 as R
from export_bielsko_plants import GROUND_SILLS
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(800., 1.7, 1400.); g = ndi.gaussian_filter
FOOT = np.interp(X, [0, 60, 61, 325, 344, 345, 836, 837, 850, 1160, 1171, 1172, 1575, 1576, 1671], [878.5, 878.5, 877.5, 885, 885, 897, 889, 885.5, 885.5, 882, 880, 880, 876, 871.5, 871])
TOP = np.interp(X, *R.FOOT)
f1 = lambda p, x: float(np.interp(x, *zip(*p)))
CORN = np.interp(X, [55, 135, 187, 330, 341, 445, 780, 781, 1180, 1181, 1310, 1340, 1450], [664, 628, 603, 537, 533, 460, 497, 480, 513, 541, 549, 541, 556])     # top of the main cornice: roofs above it
PATHS = [([(990, 886), (985, 905), (930, 965)], 1.5), ([(-5, 912), (600, 908), (1100, 900), (1680, 890)], 1.0), ([(1130, 884), (1300, 888), (1680, 884)], .6)]
PEDIMENTS = dict(left_front=[[(495, 546), (535, 530.5), (576, 555)], [(593, 552), (633, 541), (670, 557)], [(708, 562), (745, 549), (778, 568)]], right_wing=[[(1200, 604), (1228, 592), (1254, 608)], [(1257, 608), (1284, 597), (1304, 610)]], tower_base=[[(1363, 610), (1391, 597), (1417, 612)]], pavilion_side=[[(340, 585), (355, 565), (377, 573)], [(380, 567), (400, 544), (425, 554)]],
                 side=[[(x - .034 * y + 14, y + 10), (x, y), (x + 8, y + 6)] for x, y in ((86, 681), (99.5, 676), (117.5, 667.5), (152, 657), (171, 647.5), (206, 633), (232, 621), (262.5, 608), (292.5, 595))])
COURSES = [([(60, 775), (137, 761), (185, 750), (323, 715)], 1.4), ([(326, 714), (440, 689), (452, 686.5)], 2.0), ([(452, 686.5), (780, 697), (868, 699)], 2.2), ([(869, 669), (887, 664.5), (1127, 676.5)], 2.4), ([(1127, 709), (1172, 712)], 2.0), ([(1168, 718.5), (1310, 722)], 2.0), ([(1311, 722.5), (1340, 719.5), (1441, 725)], 2.0), ([(1255, 523), (1338, 510), (1430, 519.5)], 1.8), ([(1246, 361), (1331, 343), (1428, 352)], 1.6), ([(1242, 387), (1331, 361), (1436, 377)], 2.2), ([(782, 664), (868, 667)], 1.4), ([(1128, 676), (1166, 678.5)], 1.4)]
STEPS = [(873, 1121, 866.3), (860, 1133, 871.6), (850, 1143, 876.8), (839, 1160, 882)]


def slate(base, om):
    c = base[..., :3]; m = (ss(10, 0, c[..., 0] - c[..., 2]) * ss(140, 112, c @ L) * (Y < CORN + 1) * om * ~((X > 1240) & (Y < 455)) > .5); m = ndi.binary_closing(np.pad(m, 6), np.ones((5, 5)))[6:-6, 6:-6]; return ndi.binary_opening(m, np.ones((4, 4))) & (om > 0)


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); patch = noise((H, W), (7, 16), 8201); fine = noise((H, W), (1.2, 2.4), 8202)
    s = slate(base, om); steep = (X > 440) & (X < 1130); k = np.where(steep, .66, .86); cov = k + (1 - k) * .4 * np.clip(patch, -1.5, 1) - .30 * ss(-3, -13, hp) - np.where(steep, .22, 0) * ss(-.2, 1.4, patch + .5 * fine); A = merge(A, g(s.astype(float), .6) * s * np.clip(cov, 0, .97), .92 + .005 * np.clip(hp, -10, 8) + .02 * patch)
    lip = ndi.grey_dilation(np.maximum(om, ob), (5, 1)); items = [(p, t) for p, t in COURSES] + [([(a, y), (b, y)], 1.7) for a, b, y in STEPS[:-1]] + [([(x - .56 * w, y - .5), (x + .56 * w, y - .5)], 1.5 if w > 20 else 1.0) for x, y, w in GROUND_SILLS if w > 10]
    for key, q in R.FACETS.items():
        for p in PEDIMENTS[key]:
            o = []
            for x, y in p: t, st, e = f1(q['top'], x), f1(q['start'], x), f1(q['sill'], x); d = t + .345 * (e - t); o.append((x, d + (y - st) / (e - st) * (e - d)))
            items.append((o, 1.6 if key != 'side' else 1.1))
        for a, b in q['win']: x = (a + b) / 2; e = f1(q['sill'], x); t = f1(q['top'], x); d = t + .345 * (e - t); r = (d - t) / 52; pl, pr = q['pad']; b1 = d - 5.5 * (.7 if key == 'side' else 1); items += [([(a - pl - 3 * r, b1 + .6 * r), (b + pr + 2.6 * r, b1 + .6 * r)], 1.3 * r + .1), ([(a - 5 * r, e + .5), (b + 5 * r, e + .5)], 1.4 * r + .1)]
    for u0, u1, v in ((-163, -94, 17), (-68, -54, 17), (54, 65, 17), (91, 149, 17), (-94, -68, 21.6), (65, 91, 21.6), (-55, 55, 66)): items.append(([(R.AX + u0, R.YT(R.AX + u0) - v), (R.AX + u1, R.YT(R.AX + u1) - v)], 2.2))
    for n, (p, t) in enumerate(items): a, sh = ledge(p, 1.2 * t, .5, 8210 + n); A = merge(A, a * lip * .95, sh)
    st = om * ss(118, 150, lu) * (Y < CORN + 2) * (1 - s); r = np.maximum(rim(ndi.grey_opening(om, (1, 3)), 2) * (Y < 700), rim(ndi.grey_opening(st, (2, 4)), 2)); A = merge(A, np.clip(1.25 * g(r, .45), 0, 1) * om * ss(-1.7, -.6, fine) * .92, .96 * one)
    iron = ((X > 452) & (X < 616) & (Y < np.interp(X, [452, 515, 616], [388, 361, 372]))) | ((X > 814) & (X < 1062) & (Y < np.interp(X, [814, 822, 1062], [346, 346, 377]))); A = A[0] * (1 - .72 * iron), A[1]                                # only a thin line on the cresting
    helm = om * (X > 1236) * (X < 1440) * (Y < np.interp(X, [1240, 1331, 1436], [316, 288, 302])); up = np.clip(lu - np.roll(lu, 2, 0), 0, 60) / 26.; A = merge(A, helm * np.clip(.75 * ss(210, 292, Y) * ss(-.9, .7, patch + .4 * fine) * (Y > 255) + g(up, .5) - .35, 0, 1) * .80, .94 * one)
    hedge = ob * (Y > 846) * ((X < 70) | (X > 1430)); A = merge(A, hedge * np.clip(ss(8, 1, Y - np.where(X < 100, 858, 849)) + .4 * ss(0, 12, hp), 0, .92), .93 * one); A = merge(A, np.clip(1.2 * g(rim(ob, 2), .4), 0, 1) * ob * .9, .95 * one)
    tb = boughs(rd('trunks_back'), 8290)[0]; A = merge(A, tb * (1 - om) * .85, .95 * one); cover = rd('trunks_back')[..., 3] / 255. * (1 - om) * (tb < .04) * (Y < 846); return A[0] * (1 - np.minimum(2.4 * glass, 1)) * (1 - of) * (1 - .9 * cover), A[1]


def lamp_mask(rd):
    z = np.zeros((H, W), np.float32); e = np.zeros((H, W, 3), np.float32)
    for i, (x, f) in enumerate(R.LAMPS): e, z = R.lamp(e, z, x, f, 760 + i)
    return z.astype(float) * (rd('terrain_near')[..., 3] > 0)


def faces():
    m = np.zeros((H, W))
    for bt, (x0, x1), bot in zip(R.BEDTOP, (R.BED_L, R.BED_R), (([345, 836], [897.5, 889]), ([1172, 1575], [880.5, 876.5]))): t = np.interp(X, *bt); m = np.maximum(m, (X >= x0) & (X < x1) & (Y >= t + 2.6) & (Y < np.interp(X, *bot)))
    return m * 1.


def front(rd):
    near = rd('terrain_near')[..., 3] / 255.; lu = rd('base_reference')[..., :3] @ L; lp = lamp_mask(rd); hp = lu - g(lu, (2.0, 7)); depth = ss(885, 925, Y); rel = G.relief(8300, ((3.6, .055), (1.4, .035), (.6, .020))); A = np.zeros((H, W)), np.ones((H, W)); on = near * (1 - np.clip(1.2 * lp, 0, 1)) * (Y > 855)
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.85, .7, .5))]) * (Y > FOOT); prints = ss(-.2, 1., G.field(.7, 8303) + .5 * G.field(1.4, 8304)); thin = ss(.7, 2.1, G.field(5., 8305) + .7 * G.field(1.7, 8306)) * (Y > FOOT); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = np.where(Y > FOOT, ss(-.5, 3, Y - FOOT + noise((H, W), (1, 9), 8309)), 1); A = merge(A, on * (.62 + .38 * edge) * cover.clip(0, 1) * (1 - .90 * faces()), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    ev = rd('ground_winter'); a = ev[..., 3] / 255.; c, s = clumps(ev, -.55, .75); top = np.clip(1.4 * g(rim(a, 3), .8), 0, 1); hold = np.clip(.92 * c + top * a, 0, .95) * ss(-1.9, -.6, noise((H, W), (4, 9), 8310)); A = A[0] * (1 - a), A[1]; A = merge(A, hold, s); glass = rd('lamps_mask')[..., 3] / 255.
    for i, (x, f) in enumerate(R.LAMPS):
        t = f - R.LAMP_H; tops = [([(gx - 8.6, gt + 8.6), (gx - 4, gt + 3.2), (gx - 2.4, gt + .8), (gx + 2.4, gt + .8), (gx + 4, gt + 3.2), (gx + 8.6, gt + 8.6)], 1.7) for gx, gt in R.lanterns(x, f)]
        for p, d in tops + [([(x - 5.4, f - 33), (x + 5.4, f - 33)], 1.4), ([(x - 4.2, f - 54.5), (x + 4.2, f - 54.5)], 1.2), ([(x - 14, t + 53.5), (x - 7, t + 56.6), (x, t + 57.6), (x + 7, t + 56.6), (x + 14, t + 53.5)], 1.2)]: q, sh = ledge(p, d, .5, 8320 + i); A = merge(A, q * .94 * (1 - glass), sh)
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'grass': ((60, 170, 60), .55), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near = rd('terrain_near')[..., 3] / 255.; lp = lamp_mask(rd); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; hedge = ob * (Y > 848) * ((X < 70) | (X > 1430)); string = np.interp(X, [60, 185, 323, 440, 780, 868, 1127, 1172, 1310, 1340, 1441], [775, 750, 715, 689, 697, 703, 708, 712, 722, 720, 725])
    low = om * (Y > string); roof = np.maximum(slate(base, om) * 1., om * (X > 1236) * (X < 1440) * (Y < np.interp(X, [1240, 1331, 1436], [316, 288, 302]))); bed = near * _soil(); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', np.maximum(om, ob)), ('grass', hedge), ('stone', low), ('metal', roof), ('paving', near * (Y > FOOT - 1)), ('stone', near * (Y <= FOOT - 1)), ('stone', faces() * near), ('grass', bed), ('metal', lp)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


def _soil(): return R.build()[2]['soil'] * 1.


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/bielsko-biala-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum.reduce([rd(k)[..., 3] for k in ('base_reference', 'trunks_back', 'ground_winter')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3] * (rd('trunks_back')[..., 3] == 0), sf[..., 3] * (rd('ground_winter')[..., 3] == 0))
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 250) | (gl > 250))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))

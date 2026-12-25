#!/usr/bin/env python3
"""Koszalin Cathedral SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
Snow lies on copper and tiled roofs, buttress caps, sills, spruces, hedges, monument, steps, wall, lanterns, boughs, lawn and paving. Walls, panes and lamp glass stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_koszalin_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(733., 1.6, 1500.); g = ndi.gaussian_filter; one = np.ones((H, W))
SLATE = [(1108, 300), (1138, 285), (1218, 194), (1222, 182), (1282, 182), (1290, 196), (1372, 276), (1408, 300), (1314, 252), (1312, 251)]
TILE = [(1408, 652), (1483, 648), (1590, 639.5), (1600, 642), (1616, 650), (1640, 634), (1672, 623), (1672, 668), (1600, 673), (1594, 682.5), (1408, 682.5)]
LEDGES = [([(276, 684), (320, 684)], 1.8), ([(384, 681), (452, 685)], 2.2), ([(540, 684), (600, 688)], 1.8), ([(186, 687), (222, 686)], 1.8), ([(300, 681), (352, 681)], 1.6), ([(494, 682), (540, 682)], 1.6), ([(746, 744), (782, 744)], 1.6), ([(872, 743), (902, 743)], 1.6), ([(1000, 747), (1017, 747)], 1.4), ([(1036, 747), (1055, 747)], 1.4), ([(1172, 412), (1312, 390)], 1.7), ([(1312, 390), (1400, 425)], 1.7), ([(1300, 516), (1316, 508)], 1.4), ([(1316, 508), (1406, 530)], 1.5), ([(1220, 117), (1246, 108)], 1.6), ([(1246, 108), (1276, 118)], 1.6), ([(1222, 150), (1278, 150)], 1.4), ([(739, 206), (755, 206)], 1.6), ([(1324, 763.5), (1404, 764)], 1.8), ([(1286, 696), (1320, 692)], 1.8)]


def copper(base, om): c = base[..., :3]; return g(ndi.binary_opening(ndi.binary_closing(ndi.median_filter((c[..., 1] - c[..., 0]) , 5) > 1, iterations=2), iterations=1) * 1., .5) * om * (Y > 130) * (Y < 700) * (X < 1290) * (1 - (X > 1112) * (Y < np.interp(X, [1112, 1146, 1187, 1222, 1281], [391, 409, 424, 471, 541])))


def back(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind
    q = np.clip(.95 - .20 * ss(.9, 2.2, wind) - .16 * ss(-6, -20, hp), 0, 1); A = merge(A, copper(base, om) * q, val); A = merge(A, poly(SLATE) * om * np.clip(.86 - .30 * ss(.3, 1.7, wind) - .12 * ss(-5, -18, hp), 0, 1), val); A = merge(A, poly(TILE) * ob * q, val)
    dome = poly([(1220, 128), (1228, 116), (1245, 108), (1262, 116), (1276, 128), (1276, 134), (1220, 134)]) * om; A = merge(A, dome * np.clip(.62 - .3 * ss(.2, 1.5, wind), 0, 1), val)
    r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 700); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(1.3 * g(rim(ob * (X > 1400), 2), .5), 0, 1) * ob * .92, .95 * one); lip = ndi.grey_dilation(om, (5, 1))
    for n, (p, t) in enumerate(LEDGES): a, s = ledge(p, t, .6, 9800 + n); A = merge(A, a * lip * .95, s)
    sp = ob * (X < 200) * (ndi.maximum_filter(base[..., 1] - base[..., 0], 5) > -6); a, s = clumps(np.dstack([base[..., :3], sp * 255]), -.15, .85, 2.4); A = merge(A, g(a, .5) * sp * .92, s + .06); A = merge(A, np.clip(1.2 * g(rim(sp, 3), .6), 0, 1) * sp * .85, .97 * one); A = merge(A, sp * np.clip(.10 + .30 * ss(2, 12, hp), 0, .5), .92 * one)
    return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; hp = lu - g(lu, (1.6, 5)); depth = ss(780, 880, Y); rel = G.relief(9850, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one; mon = ex['monument']; tall = mon * (Y < 806) * (X > 1040) * (X < 1180) * (1 - (Y > 804)); body = poly(R.PEDESTAL) * (Y < 812); hd = ex['hedge'] * of; lp = ex['lamp']
    wallt = np.interp(X, [1176, 1210, 1330, 1672], [786, 788, 803, 846]); wallb = np.interp(X, [1176, 1318, 1343, 1500, 1672], [800, 816, 824, 852, 893]); brick = ss(-.5, .5, Y - wallt - np.interp(X, [1176, 1672], [3, 17])) * ss(.5, -.5, Y - wallb) * (X > 1176) * (1 - ex['steps'])
    st = of * (1 - np.clip(np.maximum(body, ex['figure']), 0, 1)) * (1 - hd) * (1 - np.clip(1.2 * lp, 0, 1)) * (1 - brick); walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(-10, 880), (300, 868), (700, 878), (1150, 905), (1672, 925)], .5, .85), ([(420, 941), (560, 870), (700, 822), (850, 806)], .4, .8), ([(900, 900), (1000, 815), (1040, 803)], .3, .6))]); turf = rd('ground_summer')[..., 3] / 255.; walk = walk * (1 - turf)
    prints = ss(-.2, 1., G.field(.55, 9853) + .5 * G.field(1.2, 9854)); thin = ss(.7, 2.0, G.field(4., 9855) + .7 * G.field(1.4, 9856)); joint = ss(-3, -13, hp) * depth; cover = .97 - walk * (.18 + .42 * prints) - thin * (.16 + .26 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    # upright faces of the three steps: lower edges of the stone in shade stay visible
    sp = ex['steps'] * (1 - body)
    for p in ([(709, 850), (1168, 879), (1370, 851)], [(738, 836), (1163, 862), (1343, 835)], [(767, 822), (1158, 847), (1318, 820)]): x, y = zip(*p); yy = np.interp(X, x, y); h = np.interp(X, x, (5.5, 7.5, 5.5)); m = ss(h + .5, h - .5, np.abs(Y - yy)) * sp * (X > x[0]) * (X < x[-1]); A = A[0] * (1 - .86 * m), A[1]
    tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255. * ss(0, 1, noise((H, W), (1, 3), 9857) * .8 + 1.6)), A[1]); A = merge(A, boughs(tw, 9851)[0] * .85 * (1 - ex['figure']), .95 * one)
    a, s = clumps(np.dstack([base[..., :3], hd * 255]), -.25, .8, 2.2); A = merge(A, g(a, .4) * hd * .7, s + .06)
    tops = [(x0, x1, y0) for x0, x1, y0, *_ in R.HEDGES] + [(417, 727, 756), (981, 1058, 764), (1164, 1323, 762)]
    for n, (x0, x1, y0) in enumerate(tops): t = np.where(hd > .4, Y, 9999).min(0); t = ndi.gaussian_filter1d(np.where(t < 9000, t, y0).astype(float), 2)[None]; m = hd * (X > x0) * (X < x1) * ss(8.5, 3, Y - t + 1.6 * noise((H, W), (1, 3), 9870 + n)); A = merge(A, m * .97, .97 - .012 * np.clip(Y - t, 0, 8))
    F = ex['figure'] * of; r = ndi.grey_opening(rim(F, 3), (1, 2)); A = merge(A, np.clip(1.3 * g(r, .5), 0, 1) * F * .95, .97 * one); folds = ss(4, 16, lu - np.roll(lu, 3, 0)) * F * ss(478, 484, Y); A = merge(A, g(folds, .5) * .35, .94 * one); n = 0
    for p, t in [([(1068, 641), (1112, 638), (1153, 641)], 2.2), ([(1058, 655), (1069, 651.5)], 2.), ([(1152, 651.5), (1163, 656)], 2.), ([(1048, 788), (1059, 783)], 2.4), ([(1163, 783), (1176, 789)], 2.4), ([(1077, 688), (1109, 687)], 1.3)] + [([(x - 14 * k, f - h + 13 * k), (x - 6 * k, f - h + 5 * k), (x + 6 * k, f - h + 5 * k), (x + 14 * k, f - h + 13 * k)], max(4 * k, 1.8)) for x, f, h in R.LAMPS for k in (h / 214.,)]: n += 1; a, s = ledge(p, t, .6, 9860 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'brick': ((170, 90, 60), .60), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'stone': ((150, 150, 150), .65), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; turf = rd('ground_summer')[..., 3] / 255. * of; wallt = np.interp(X, [1176, 1210, 1330, 1672], [786, 788, 803, 846]); wallb = np.interp(X, [1176, 1318, 1343, 1500, 1672], [800, 816, 824, 852, 893]); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', ob * (X > 1400)), ('grass', ob * (X < 200)), ('roof_tile', poly(TILE) * ob), ('brick', om), ('metal', copper(base, om)), ('metal', poly(SLATE) * om), ('metal', om * (Y < 184) * (X > 1200)), ('paving', of), ('brick', of * (Y > wallt) * (Y < wallb) * (X > 1176)), ('stone', np.maximum(ex['steps'], ex['monument']) * of), ('grass', turf * (1 - ex['steps'])), ('grass', ex['hedge'] * of), ('metal', ex['figure'] * of), ('metal', ex['lamp'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/koszalin-katedra')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

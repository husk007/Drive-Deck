#!/usr/bin/env python3
"""Plock, Tumskie Hill SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, BASE main, snow_cover_back, BASE front, trunks_front, ground_winter, snow_cover_front. snow_cover_front also carries the snow on the boughs of the front trees.
The Vistula carries no snow and no ice and has its own mask. The paving class (reflections, splashes) is the road with its kerbs; walls are only toned.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_plock_base_v2 as R
import repair_plock_hill as P
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_plock_plants import turf_mask
from export_town_surface import X, Y, merge, noise, paint, poly, rim

g = ndi.gaussian_filter; one = np.ones((H, W)); F = lambda *p: [P.F(*q) for q in p]
TILES = [F((931, 569), (1224, 579), (1226, 630), (971, 621)), F((1286.5, 493), (1356, 567), (1335, 564), (1289, 562), (1240, 563), (1221, 566)), F((778, 621), (892, 620), (888, 642), (778, 642)), F((704, 556), (719, 526), (742, 514), (735, 556))]
COPPER = [F((633, 517), (652, 505), (744, 503), (757, 513), (690, 512)), F((698, 426), (712, 430), (730, 458), (749, 488), (742, 504), (654, 504), (647, 488), (666, 458), (684, 430)), F((975, 410), (993, 470), (1011, 504), (940, 504), (957, 470)), F((1117, 415), (1135, 474), (1153, 508), (1082, 508), (1099, 474)), F((938, 560), (941, 560), (941, 619), (885, 619), (892, 590))]
LEDGES = [(F((964, 638), (1226, 640)), 1.2), (F((937, 621.5), (964, 630)), 1.6), (F((732, 625), (779, 625)), 1.3), (F((1340, 636), (1369, 654)), 2.2), (F((940, 527.6), (1011, 527.6)), 1.1), (F((1083, 531.6), (1153, 531.6)), 1.1)] + [(F((x, y), (x + w, y)), 2.) for x, y, w in ((789.5, 606, 11), (852.5, 608, 11), (1202, 561, 13), (1098, 583, 20))] + [(F((x - 2, 682), (x + 10, 682)), 1.3) for x in range(984, 1216, 29) if abs(x + 4 - 1108) > 14] + [(F((x - 1.5, 674.5), (x + 8.5, 674.5)), 1.3) for x in (800, 822, 844, 866)]


FAR_ROAD = [(1101, 604), (1096, 622), (1089, 640), (1078, 652), (1042, 670), (1000, 694), (984, 713), (977, 734), (962, 754), (946, 766), (946, 786), (1004, 766), (1005, 751), (1017, 721), (1030, 707), (1066, 678), (1100, 657), (1120, 638), (1118, 606)]
TURRET = F((681, 518), (681, 476), (690.8, 462), (701, 476), (701, 518))


def zones(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; of = rd('occlusion_front')[..., 3] / 255.; tf = turf_mask(c, ex) * of; solid = of * (1 - ex['iron']); low = R.LOWER(X); road = np.maximum((X < 950) * ss(-1, .5, Y - R.KERB(X) + 1) * ss(1, -.5, Y - low), poly(FAR_ROAD))
    road = np.clip(road, 0, 1) * solid * (1 - tf) * (1 - ex['hill']) * ~ex['pier']; rest = np.clip(solid - np.maximum.reduce([tf, road, ex['path'], ex['pier'] * 1.]), 0, 1); return dict(front=of, turf=tf, road=road, path=ex['path'] * solid, pier=ex['pier'] * solid, stone=rest)


def back(rd, ex, z):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); of = z['front']; glass = rd('windows_mask')[..., 3] / 255.; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind; A = np.zeros((H, W)), one
    red = ss(40, 62, g(c[..., 0] - c[..., 2], .8)); q = np.clip(.95 - .20 * ss(1.0, 2.2, wind) - .16 * ss(-6, -24, hp), 0, 1)
    for i, p in enumerate(TILES): A = merge(A, poly(p) * om * q * (red if i == 0 else 1), val - (.12 * ss(1289, 1262, (X - P.OX) / P.S) if i == 1 else 0))
    streak = noise((H, W), (8, 1.8), 9803)
    for i, p in enumerate(COPPER): px = (X - P.OX) / P.S; cx = (698, 698, 975, 1117, 938)[i]; A = merge(A, g(poly(p), .4) * om * (1 - poly(TURRET)) * np.clip((.9 if i == 0 else .60) - .34 * ss(.1, 1.4, streak) - .12 * ss(0, 40, np.abs(px - cx)), 0, 1), val - .10 * ss(0, -40, px - cx))
    r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 508); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); lip = ndi.grey_dilation(om, (5, 1))
    for n, (p, t) in enumerate(LEDGES): a, s = ledge([(float(x), float(y)) for x, y in p], t, .6, 9800 + n); A = merge(A, a * lip * .95, s)
    # far bank: fields and clearings white, woods only dusted; bridge: chords, deck and pier heads
    land = ob * ~ndi.binary_dilation(ex['water'], np.ones((2, 1))) * (1 - np.clip(2 * ex['bridge'], 0, 1)); field = np.maximum(ss(6, 24, g(c[..., 0] - c[..., 2], 1.)) * ss(92, 122, g(lu, 1.)), .30 + .35 * ss(-2, 10, hp)); A = merge(A, land * field * .9 * ss(436, 444, Y), .93 + .02 * wind); on = lambda y: (X > 831) & (X < W)
    for y, t in ((465, 1.5), (495, 1.6)): A = merge(A, np.clip(Y + 1 - (y - t), 0, 1) * np.clip(y + .3 - Y, 0, 1) * ob * (X > 831) * (ex['bridge'] > .02) * .8, .96 * one)
    A = merge(A, boughs(rd('trunks_back'), 9811)[0] * (1 - np.maximum(om, of)) * .8, .95 * one); foot = om * ss(3., .6, R.crest[None] - Y + 1.2 * noise((H, W), (1, 5), 9804)); A = merge(A, foot * .8, .93 * one)
    return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of) * (1 - ex['water']), A[1]


def front(rd, ex, z):
    base = rd('base_reference'); lu = base[..., :3] @ L; hp = lu - g(lu, (1.8, 3)); wide = g(lu - g(lu, 7), 1.4); depth = ss(520, 900, Y); drift = noise((H, W), (7, 26), 9905); fine = noise((H, W), (1.6, 1.3), 9907); A = np.zeros((H, W)), one; relief = g(lu, 12) - g(lu, 60)
    blades = ss(6, 22, abs(hp)) * ss(.2, 1.4, fine + .5 * drift); A = merge(A, z['turf'] * np.clip(.985 - (.12 + .34 * depth) * blades - .20 * ss(1.2, 2.4, drift), 0, 1), .925 + .0035 * np.clip(wide, -26, 16) + .0024 * np.clip(relief, -30, 24) + .015 * drift)
    prints = ss(-.2, 1.2, noise((H, W), (1.4, 2.6), 9903)); A = merge(A, z['path'] * (.94 - .34 * prints), .89 - .05 * prints)
    t = (Y - R.KERB(X)) / np.maximum(R.LOWER(X) - R.KERB(X), 1); ruts = np.maximum.reduce([np.exp(-((t - v) / .055) ** 2) for v in (.22, .40, .62, .80)]) * (X < 970) + .40 * (X >= 970); A = merge(A, z['road'] * np.clip(.93 - .46 * ruts - .10 * ss(.8, 2., drift), 0, 1), .90 - .07 * ruts + .02 * drift)
    top = g(lu, .9) - g(np.roll(lu, -4, 0), 1.6); A = merge(A, z['stone'] * np.clip(ss(-4, 16, top) + .22, 0, 1) * .93, .95 * one)      # caps on the upper side of each stone
    top_side = Y < np.interp(X, [1092, 1170, 1254, 1360, 1454, 1550, 1567], [734, 722, 704, 687, 669, 654, 652]); deck = z['pier'] * top_side * ss(104, 132, g(lu, .7)); A = merge(A, deck * (.92 - .22 * prints), .93 * one); rail = rim(z['pier'], 2, 1); A = merge(A, np.clip(1.2 * g(rail, .4), 0, 1) * z['pier'] * top_side * .6, .96 * one)
    tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255.), A[1]); A = merge(A, boughs(tw, 9851)[0] * .85, .95 * one)
    for n, (x, y, h) in enumerate(R.LAMPS): k = h / 46.; a, s = ledge([(x + 1 * k, y - h - 1.6 * k), (x + 7 * k, y - h - 3.6 * k), (x + 14 * k, y - h - 3.4 * k)], 1.1 * k + .3, .4, 9860 + n); A = merge(A, a * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)) * (1 - ex['water']), A[1]


TYPES = {'brick': ((205, 95, 60), .50), 'plaster': ((220, 205, 150), .50), 'roof_tile': ((190, 70, 50), .75), 'metal': ((90, 90, 110), .70), 'stone': ((90, 160, 220), .60), 'gravel': ((200, 180, 140), .70), 'grass': ((60, 170, 60), .45), 'wood': ((140, 100, 60), .70), 'paving': ((0, 120, 255), .90)}


def wet(rd, ex, z):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; tile = np.maximum.reduce([poly(p) for p in TILES]) * om; copper = np.maximum.reduce([poly(p) for p in COPPER]) * om; pale = om * (g(c.min(2), .8) > 140); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('grass', ob * ~ex['water']), ('metal', ex['bridge'] * ob), ('brick', om), ('plaster', pale), ('metal', copper), ('roof_tile', tile), ('stone', z['stone']), ('grass', z['turf']), ('gravel', z['path']), ('paving', z['road']), ('wood', z['pier']), ('metal', ex['iron'] * z['front'])]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)) * (1 - ex['water']); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/plock-wzgorze-tumskie')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]; z = zones(rd, ex); wm = ex['water'] * 1.
    sb, sf = paint(back(rd, ex, z)), paint(front(rd, ex, z)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex, z); save(w, o / 'wetness_mask.png'); save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum.reduce([rd(q)[..., 3] for q in ('base_reference', 'trunks_front', 'trunks_back')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3]); tw = rd('trunks_front')[..., 3]
    rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'snow_on_water_px': int(((S > 25) & (wm > 0) & (tw < 5)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

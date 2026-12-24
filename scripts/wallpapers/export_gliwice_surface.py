#!/usr/bin/env python3
"""Gliwice radio tower SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front (lawns, paving, boxes, lamps), ground_<season>, snow_cover_front.
Snow lies on the upper side of beams, on decks, footings, roofs, hedges and the ground; upright timber, panes and lamp glass stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_gliwice_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(838., 1.7, 1500.); g = ndi.gaussian_filter
PATHS = [([(1130, 850), (1230, 868), (1480, 928)], .9), ([(-5, 866), (140, 868), (620, 870), (1010, 872), (1200, 869)], .8), ([(400, 858), (800, 858)], .8)]
line = np.where((X > 1077) & (X < 1294), 845.5, R.HB - .5)


def lamp_mask(near):
    z, e = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
    for i, v in enumerate(R.LAMPS): e, z = R.lamp(e, z, *v, 850 + i)
    return z.astype(float) * near


def roof(om): return om * (X > 1076) * (Y < np.interp(X, [1078, 1125, 1126, 1298], [804.5, 804.5, 798, 798])) * (Y > 781)


def back(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); hp = lu - g(lu, (3, 3)); fine = noise((H, W), (1.1, 2.6), 8402); wind = noise((H, W), (5, 14), 8403)
    # distant woodland dusted, roofs of the houses covered, hedge with a cap
    wood = ob * (1 - ex['hedge']); A = np.zeros((H, W)), one; A = merge(A, wood * np.clip(.20 + .34 * ss(-2, 8, hp) + .10 * fine, 0, .62), .92 * one); r = rim(wood, 2); A = merge(A, np.clip(1.2 * g(r, .5), 0, 1) * wood * .30, .90 * one)
    for x, y, w, h, *_, gable in R.HOUSES: e = y - .46 * h; p = [(x - w * .30, y - h), (x + w * .42, y - h), (x + w * .54, e), (x - w * .07, e)] if gable else [(x - w * .55, e), (x - w * .28, y - h), (x + w * .28, y - h), (x + w * .55, e)]; A = merge(A, poly(p) * wood * .90, .94 + .02 * wind)
    ht = R.hedge_top(); A = merge(A, ex['hedge'] * np.clip(ss(6.5, 1.5, Y - ht + 1.1 * fine) + .22 * ss(2, 12, hp), 0, .95), .95 * one)
    tb = boughs(rd('trunks_back'), 8490)[0]; A = merge(A, tb * (1 - om) * .85, .95 * one); cover = rd('trunks_back')[..., 3] / 255. * (1 - om) * (tb < .04) * (Y < 832); A = A[0] * (1 - .9 * cover) * (1 - om), A[1]
    # lattice: only the upper side of level and slanted beams
    tw = om * (X < 1000) * (Y < R.LEG); up = np.zeros_like(tw); up[1:] = tw[:-1]; e = np.clip(tw - up, 0, 1); lean = ndi.uniform_filter1d(e, 5, axis=1); lev = ss(.30, .62, lean); t = np.maximum(e, .7 * np.roll(e, 1, 0) * tw) * lev; t = np.where(Y > 440, np.maximum(t, .45 * np.roll(e * lev, 2, 0) * tw), t); inner = np.clip(lu - np.roll(lu, 2, 0) - 22, 0, 40) / 40. * tw * ss(.45, .8, ndi.uniform_filter1d((lu - np.roll(lu, 2, 0) > 18) * tw, 9, axis=1)); A = merge(A, np.clip(1.25 * np.maximum(t, .9 * inner), 0, 1) * ss(-1.9, -.8, fine) * .93, .96 * one)
    lip = ndi.grey_dilation(om, (3, 1)); items = [([(R.AX - 10, 65.4), (R.AX + 10, 65.4)], 1.2), ([(R.AX - 12, 67.8), (R.AX - 8.4, 67.8)], .8)]
    for p in R.PLINTHS: s = R.half(R.LEG) / 150; x = [R.AX + (q[0] - 622) * s for q in p]; items.append(([(x[0] - .5, R.LEG + 1.4), (x[1] + .5, R.LEG + 1.4)], 2.0))
    for n, (p, th) in enumerate(items): a, sh = ledge(p, th, .7, 8410 + n); A = merge(A, a * lip * (1 - (tw > .6) * (Y > 820) * (Y < R.LEG)) * .95, sh)
    rf = roof(om); A = merge(A, rf * np.clip(.95 - .12 * ss(-4, -14, hp) - .25 * ss(1., 2.2, wind), 0, 1), .93 + .004 * np.clip(hp, -14, 8) + .02 * wind); bl = om * (X > 1076) * (Y < 800); A = merge(A, np.clip(1.25 * g(rim(bl, 2), .4), 0, 1) * bl * .95, .97 * one)
    for n, (x0, x1) in enumerate(((1097, 1114), (1162, 1175.4), (1193.6, 1207.4), (1215, 1224), (1230, 1243), (1255, 1268.4))): a, sh = ledge([(x0, 830.4 if n else 835), (x1, 830.4 if n else 835)], 1.2, .4, 8430 + n); A = merge(A, a * om * .9, sh)
    return A[0] * (1 - np.minimum(2.4 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    near = rd('terrain_near')[..., 3] / 255.; lu = rd('base_reference')[..., :3] @ L; lp = lamp_mask(near); hp = lu - g(lu, (1.6, 5)); depth = ss(856, 905, Y); rel = G.relief(8500, ((4.2, .055), (1.5, .035), (.6, .020))); one = np.ones((H, W)); A = np.zeros((H, W)), one; on = near * (1 - np.clip(1.2 * lp, 0, 1)) * (1 - ex['box']) * (Y > 844)
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.95, .7, .6))]) * (Y > line + 3); prints = ss(-.2, 1., G.field(.7, 8503) + .5 * G.field(1.4, 8504)); thin = ss(.8, 2.1, G.field(6., 8505) + .7 * G.field(1.9, 8506)); tuft = ss(3, 13, hp) * depth
    cover = .975 - walk * (.18 + .40 * prints) - thin * (.12 + .22 * tuft) - .06 * tuft; edge = ss(-.5, 2.5, Y - line + .8 * noise((H, W), (1, 9), 8509)); A = merge(A, on * (.55 + .45 * edge) * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) - .05 * np.exp(-np.clip(Y - line, 0, None) / 2.5))
    bx = ex['box'] * near; t = ss(4.6, 2.2, Y - 851.5 + .9 * noise((H, W), (1, 3), 8511)); A = merge(A, bx * np.clip(t + .20 * ss(2, 14, hp), 0, .96), .97 - .10 * ss(853, 857, Y)); glass = rd('lamps_mask')[..., 3] / 255.
    for i, (x, f, h) in enumerate(R.LAMPS): k = h / 226.; t0 = f - h; a, sh = ledge([(x - 15.5 * k, t0 + 3 * k), (x - 13 * k, t0 + 1.7 * k), (x + 13 * k, t0 + 1.7 * k), (x + 15.5 * k, t0 + 3 * k)], max(2.6 * k, 1.1), .5, 8520 + i); A = merge(A, a * .95 * (1 - glass), sh)
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'grass': ((60, 170, 60), .55), 'stone': ((90, 160, 220), .60), 'timber': ((150, 100, 50), .60), 'plaster': ((220, 205, 150), .55), 'metal': ((40, 40, 40), .55)}


def wet(rd, ex):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near = rd('terrain_near')[..., 3] / 255.; lp = lamp_mask(near); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; tw = om * (X < 1000); turf = rd('ground_summer')[..., 3] / 255. * near; o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('grass', ob), ('timber', tw), ('stone', tw * (Y >= R.LEG)), ('metal', tw * (Y < 82) * (al > 0)), ('plaster', om * (X > 1000)), ('stone', om * (X > 1000) * (Y > 827)), ('metal', roof(om)), ('paving', near), ('grass', np.maximum(turf, ex['box'])), ('metal', lp)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b & (X < 1000) & (Y < R.LEG)] = TYPES['timber'][0]; o[b & (o.sum(2) == 0)] = TYPES['grass'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/gliwice-radiostacja')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum.reduce([rd(k)[..., 3] for k in ('base_reference', 'trunks_back')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3] * (rd('trunks_back')[..., 3] == 0), sf[..., 3])
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 250) | (gl > 250))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))

#!/usr/bin/env python3
"""Zabrze water tower SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front (lawns, paths, beds, lamps), ground_<season>, snow_cover_front.
Snow lies on the steep tank roof as a thin broken cover, on ridges, eaves, low roofs, ledges, sills, the ring walkway, hedge, beds, grasses and ground; walls, panes and lamp glass stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zabrze_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim
from export_zabrze_light import GLASS, WIN

G = Ground(R.HZ, 1.7, 1500.); g = ndi.gaussian_filter; P = lambda p: [R.P(*q) for q in p]
PATHS = [([(-5, 857), (300, 857), (700, 858), (1100, 857), (1676, 856)], 1.0), ([(800, 858), (830, 885), (780, 944)], .8), ([(783, 850), (815, 862)], .8), ([(1078, 850), (1040, 860), (860, 872)], .7)]
ROOF = [(184, 249), (370, 181), (586, 241), (601, 300), (628, 446), (372, 389), (127, 458), (152, 440)]
LOW_ROOFS = [[(196, 846), (268, 823), (345, 808), (347, 829), (199, 850)], [(406, 811), (463, 805), (520, 823), (576, 838), (576, 844), (406, 830)]]
# ledges on the photo with depth of the snow in frame px
LEDGES = [([(126, 458.5), (372, 389)], 1.5), ([(372, 389), (632, 446)], 1.5), ([(184, 249), (224, 235)], 1.3), ([(308, 205), (370, 181)], 1.4), ([(455, 197), (586, 241)], 1.4), ([(224, 237.5), (306, 206)], 2.0), ([(384, 170), (412, 166), (436, 172), (452, 183)], 1.6), ([(610, 285), (628, 296)], 1.4), ([(643, 322), (722, 298.5)], 1.6), ([(723, 271.5), (901, 215.5)], 1.8), ([(596, 566), (708, 541)], 1.1), ([(628, 862), (706, 852.5)], 1.8),
          ([(213, 654), (349, 623)], 1.2), ([(404, 612), (550, 648)], 1.2), ([(213, 692), (349, 664)], .8), ([(404, 664), (555, 690)], .8), ([(228, 556), (349, 528)], 1.0), ([(405, 498), (537, 521)], 1.1), ([(197, 930), (345, 915)], 1.5), ([(409, 920), (581, 929)], 1.5), ([(222, 952), (311, 945)], .9), ([(438, 944), (542, 949)], .9), ([(219, 1050), (314, 1045)], .9), ([(448, 1044), (482, 1044)], .9)]
SILLS = [(n, p) for n, _, p in WIN if n[:2] in ('u_', 'm_', 'g_')]


def lamp_mask(near):
    z, e = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
    for i, v in enumerate(R.LAMPS): e, z = R.lamp(e, z, *v, 950 + i)
    return z.astype(float) * near


def panes(om): return np.maximum.reduce([poly(P(p)) for n, _, p in WIN if n not in GLASS]) * om


def back(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); hp = lu - g(lu, (3, 3)); fine = noise((H, W), (1.1, 2.6), 8602); wind = noise((H, W), (6, 15), 8603); wood = ob * (1 - ex['hedge'])
    A = np.zeros((H, W)), one; A = merge(A, wood * np.clip(.20 + .34 * ss(-2, 8, hp) + .10 * fine, 0, .62), .92 * one); r = rim(wood, 2); A = merge(A, np.clip(1.2 * g(r, .5), 0, 1) * wood * .30, .90 * one)
    for x, y, w, h, *_ in R.HOUSES: e = y - .68 * h; A = merge(A, poly([(x - w * .53, e), (x - w * .36, y - h), (x + w * .36, y - h), (x + w * .53, e)]) * wood * .90, .93 + .02 * wind)
    ht = R.hedge_top(); A = merge(A, ex['hedge'] * np.clip(ss(6, 1.5, Y - ht + 1.1 * fine) + .22 * ss(2, 12, hp), 0, .95), .95 * one)
    tb = boughs(rd('trunks_back'), 8690)[0]; A = merge(A, tb * (1 - om) * .85, .95 * one); cover = rd('trunks_back')[..., 3] / 255. * (1 - om) * (tb < .04) * (Y < 822); A = A[0] * (1 - .9 * cover) * (1 - om), A[1]
    # steep roof: thin, broken, thicker towards the flared eaves; slate courses show through
    rf = poly(P(ROOF)) * om; py = (Y - R.OY) / R.S; px = (X - R.OX) / R.S; eave = np.interp(px, [127, 372, 628], [458, 389, 446]); d = np.clip(eave - py, 0, None); t = np.clip(.52 + .13 * wind + .08 * fine + .035 * hp + .36 * np.exp(-d / 13) - .10 * ss(60, 170, d), 0, .93); dorm = poly(P([(226, 238), (306, 207), (306, 268), (296, 278), (237, 298)])); hip = np.maximum.reduce([np.clip(1.6 - abs(px - np.interp(py, [181, 389], a)) * R.S, 0, 1) for a in ((370, 367), (381, 397))]); A = merge(A, rf * t * (1 - dorm) * (1 - .55 * hip), .90 + .006 * np.clip(hp, -12, 8) + .02 * wind)
    for p in LOW_ROOFS: q = poly(P(p)) * om; A = merge(A, q * np.clip(.90 + .06 * wind - .25 * ss(-3, -14, hp), 0, .96), .93 + .02 * wind)
    lip = ndi.grey_dilation(om, (3, 1))
    for n, (p, th) in enumerate(LEDGES): a, sh = ledge(P(p), th, .8, 8610 + n); A = merge(A, a * lip * .95, sh)
    for n, (_, p) in enumerate(SILLS): y = max(q[1] for q in p) + 1.5; a, sh = ledge(P([(min(q[0] for q in p) - 1, y), (max(q[0] for q in p) + 1, y)]), 1.2, .5, 8650 + n); A = merge(A, a * om * .9, sh)
    keep = 1 - np.minimum(6 * panes(om), 1); inner = np.maximum.reduce([poly(P(p)) for n, _, p in WIN if n in GLASS]); return A[0] * keep * (1 - inner * (glass > .02)) * (1 - of), A[1]


def front(rd, ex):
    near = rd('terrain_near')[..., 3] / 255.; lu = rd('base_reference')[..., :3] @ L; lp = lamp_mask(near); hp = lu - g(lu, (1.6, 5)); depth = ss(846, 900, Y); rel = G.relief(8700, ((4.2, .055), (1.5, .035), (.6, .020))); one = np.ones((H, W)); A = np.zeros((H, W)), one; on = near * (1 - np.clip(1.2 * lp, 0, 1)) * (Y > 838); line = np.where((X > 474) & (X < 1104), 847.5, R.HB)
    walk = np.maximum.reduce([G.track(p, h) for p, h in PATHS]) * (Y > line + 1); prints = ss(-.2, 1., G.field(.7, 8703) + .5 * G.field(1.4, 8704)); thin = ss(.8, 2.1, G.field(6., 8705) + .7 * G.field(1.9, 8706)); tuft = ss(3, 13, hp) * depth
    cover = .975 - walk * (.18 + .40 * prints) - thin * (.12 + .22 * tuft) - .06 * tuft; edge = ss(-.5, 2.5, Y - line + .8 * noise((H, W), (1, 9), 8709)); path = g(ex['path'], .6); rimp = np.clip(np.roll(path, 1, 0) - path, 0, 1) + np.clip(path - np.roll(path, 1, 0), 0, 1); sh = .925 + .10 * rel * depth - walk * (.05 + .10 * prints) - .05 * np.exp(-np.clip(Y - line, 0, None) / 2.5) - .10 * np.clip(rimp * 2, 0, 1) - .03 * path
    A = merge(A, on * (.55 + .45 * edge) * cover.clip(0, 1), sh); gr = rd('ground_winter'); plant = gr[..., 3] / 255. * ((ex['turf_free'] > 0)); a, s = clumps(np.dstack([gr[..., :3], plant * 255]), .1, 1.1, 2.0); top = np.clip(plant - np.roll(plant, 2, 0), 0, 1); a = np.clip(np.maximum(.75 * a, .95 * g(top, .5)), 0, .95); body = ss(.35, .8, plant); A = A[0] * (1 - body), A[1]; A = merge(A, a * plant * (1 - np.clip(1.2 * lp, 0, 1)), s)
    glass = rd('lamps_mask')[..., 3] / 255.
    for i, (x, f, h) in enumerate(R.LAMPS): k = h / 212.; t0 = f - h; a, sh = ledge([(x - 17 * k, t0 + 4 * k), (x - 9 * k, t0 + 1. * k), (x + 9 * k, t0 + 1. * k), (x + 17 * k, t0 + 4 * k)], max(2.6 * k, 1.1), .5, 8720 + i); A = merge(A, a * .95 * (1 - glass), sh)
    return A


TYPES = {'paving': ((0, 120, 255), .80), 'grass': ((60, 170, 60), .55), 'brick': ((190, 90, 50), .60), 'slate': ((70, 70, 90), .70), 'glass_wall': ((150, 200, 230), .30), 'metal': ((40, 40, 40), .55)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near = rd('terrain_near')[..., 3] / 255.; lp = lamp_mask(near); dry = np.maximum(panes(om), rd('lamps_mask')[..., 3] / 255.); turf = near * (1 - ex['path']); gz = np.maximum.reduce([poly(P(p)) for n, _, p in WIN if n in GLASS]) * om; brick = om * (g(c[..., 0] - c[..., 2], .8) > 22) * (1 - gz); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('grass', ob), ('metal', om), ('slate', poly(P(ROOF)) * om), ('slate', np.maximum(*[poly(P(p)) for p in LOW_ROOFS]) * om), ('brick', brick), ('glass_wall', gz), ('paving', near), ('grass', turf), ('metal', lp)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); under = ((om > .5) & (abs(X - 700) < 240) & (Y > np.interp(X, [467, 669, 875], [292, 236, 282]))); a = np.where(under, a * (.35 + .65 * ss(430, 700, Y)), a); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/zabrze-wieza-cisnien')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    from export_zabrze_plants import grasses, plant
    ex['turf_free'] = plant(grasses(), 'winter')[..., 3] > 60
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = panes(rd('occlusion_main')[..., 3] / 255.) * 255, rd('lamps_mask')[..., 3]; al = np.maximum.reduce([rd(k)[..., 3] for k in ('base_reference', 'trunks_back', 'ground_winter')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3] * (rd('trunks_back')[..., 3] == 0), sf[..., 3])
    plants = rd('ground_winter')[..., 3] > 100
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (gw > 250) & ~plants).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 250) | (gl > 250))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))

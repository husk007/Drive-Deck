#!/usr/bin/env python3
"""Gliwice radio tower LIGHT: windows of the building, six park lamps, floodlight on the timber lattice, red obstruction lights, pools of light on lawn and paving, soft glow. Registered to BASE V2.

The arrangement is the project's own: no openable night photo was found. The red obstruction lights are seen on the city's evening photo (looked at only).
Obstruction lights are part of light_on_surfaces and light_glow, because lamps_mask is coloured warm by the compositor.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_gliwice_base_v2 as R

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
WIN = [('annex', .84, box(1097.6, 816.5, 1113.4, 834)), ('w1', .92, box(1162.6, 812, 1174.8, 829.4)), ('w2', 0, box(1194.2, 812, 1206.8, 829.4)), ('w3', .84, box(1215.6, 812, 1223.4, 829.4)), ('w4', .90, box(1230.6, 812, 1242.4, 829.4)), ('w5', 0, box(1255.6, 812, 1267.8, 829.4))]
RED = [(x + s * (float(R.half(y)) + 1.0), y) for y in (256.5, 429.) for x, s in ((R.AX, -1), (R.AX, 1))] + [(R.AX, 52.5)]
CENTRES = [(x, f - h + 17 * h / 226.) for x, f, h in R.LAMPS]


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front = pl['main'], pl['front']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, v, p in WIN:
        a = area(p) * (1 - front) * ss(150, 105, lu); w = np.maximum(w, a); lit = np.maximum(lit, a * v); x, y = [q[0] for q in p], [q[1] for q in p]; per[n] = dict(level=v, bbox_xyxy=[int(min(x)) - 1, int(min(y)) - 1, int(max(x)) + 2, int(max(y)) + 2], mask_pixels=int((a > .5).sum()))
    lm = [area(R.glass(i)) * front * ss(110, 160, lu) for i in range(len(R.LAMPS))]; l = np.maximum.reduce(lm)
    tw = main * (X < 1000); foot = tw * (Y >= R.LEG); h = np.clip(R.LEG - Y, 0, None); u = (X - R.AX) / np.maximum(R.half(np.clip(Y, R.TOP, R.LEG)), 1); hp = lu - g(lu * al, 1.5) / np.maximum(g(al, 1.5), .1)                         # ground projectors: strongest low, a second set on the decks
    e = tw * (.36 + .40 * np.exp(-h / 150) + .24 * np.exp(-((Y - 480) / 60) ** 2) + .24 * np.exp(-((Y - 225) / 50) ** 2)) * (1 - .22 * ss(-.2, 1., u)) * np.clip(1 + .018 * hp, .6, 1.3) * ss(18, 52, lu); e = e * ss(52, 84, Y); e = np.where(foot > 0, tw * .52, e)
    bl = main * (X > 1000); roof = bl * (Y < np.interp(X, [1078, 1125, 1126, 1298], [805, 805, 798.5, 798.5])); wall = bl * (1 - (roof > 0)); at = [(1105, 838, 40), (1185, 838, 34), (1249, 838, 34), (1290, 838, 26)]; e = np.maximum(e, wall * (.13 + .32 * np.maximum.reduce([np.exp(-((X - x) / s) ** 2 - ((Y - y) / 34) ** 2) for x, y, s in at]))); e = np.clip(e, 0, .88)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); timber = warm([1.75, 1.46, 1.02], [16, 10, 3]); plaster = warm([1.10, .98, .70], [8, 5, 0]); wl = np.where((X < 1000)[..., None], timber, plaster); wl = np.where((foot > 0)[..., None], warm([1.08, .98, .76], [8, 5, 0]), wl)
    pool = sum(np.exp(-(((X - x) / (.9 * h0 + 26)) ** 2 + ((Y - f) / (.085 * h0 + 5)) ** 2)) for x, f, h0 in R.LAMPS) + .9 * np.exp(-(((X - R.AX) / 120) ** 2 + ((Y - 863) / 13) ** 2)) + .35 * np.exp(-(((X - 1190) / 90) ** 2 + ((Y - 846) / 8) ** 2)); post = front * (Y < R.HB - 1); near = np.maximum.reduce([(abs(X - x) < 3 + .05 * h0) * (Y < f + 1) * (Y > f - h0 * .9) * 1. for x, f, h0 in R.LAMPS]) * ss(112, 92, lu); post = np.maximum(post, near * front)
    gr = front * (1 - post) * (1 - np.exp(-(.72 * pool + .04))) + post * .24 * (1 - ss(0, 1, l)); hedge = ex['hedge'] * np.clip(sum(.30 * np.exp(-((X - x) / (.6 * h0 + 20)) ** 2) for x, f, h0 in R.LAMPS) + .22 * np.exp(-((X - R.AX) / 100) ** 2), 0, .4)
    parts = [(e, wl), (hedge, warm([1.35, 1.25, .8], [6, 4, 2])), (gr, warm([1.24, 1.08, .74], [12, 7, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al
    red = np.maximum.reduce([np.clip(2.1 - np.hypot(X - x, Y - y), 0, 1) for x, y in RED]) * (al > .25); rgb = rgb * (1 - red[..., None]) + np.array([255, 74, 52.]) * red[..., None]; a = np.maximum(a, red * np.minimum(al, .98)); a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); lg = sum(.34 * np.exp(-np.hypot(X - x, Y - y) / (1.5 + 8 * h0 / 226)) + .085 * np.exp(-np.hypot(X - x, Y - y) / (7 + 34 * h0 / 226)) for (x, y), (_, _, h0) in zip(CENTRES, R.LAMPS)); f = e * (main > 0); fh = .06 * g(f, 9) + .07 * g(f, 36); rd = sum(.50 * np.exp(-np.hypot(X - x, Y - y) / 2.6) + .07 * np.exp(-np.hypot(X - x, Y - y) / 9) for x, y in RED)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)) * (1 - np.clip(rd, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg + rd, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 204, 140] + lg[..., None] * [255, 216, 154] + rd[..., None] * [255, 70, 48]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/gliwice-radiostacja')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'lamp_{i + 1}': dict(center_xy=[round(CENTRES[i][0], 1), round(CENTRES[i][1], 1)], foot_xy=list(R.LAMPS[i][:2]), mask_pixels=int((m > .5).sum())) for i, m in enumerate(lm)}, 'obstruction_lights': [[round(float(x), 1), y] for x, y in RED], 'surface_alpha_max': int(sf[..., 3].max())}))

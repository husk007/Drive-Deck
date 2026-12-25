#!/usr/bin/env python3
"""Pojezierze Pomorskie SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the hills, headlands, reeds and the slope under the trees (back), and on the grass slope with stalks standing out of it (front). Boughs of the near trees stay bare. The lake does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
import repair_pomorskie_base_v2 as R
from export_pomorskie_plants import save, zones
from export_town_surface import clumps, merge, paint
from repair_pomorskie_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r):
    ln = z['N'] @ L; q, s = clumps(np.dstack([z['F'], z['up'] * 255]), -.5, 1.2, 1.6); A = merge((zero, one), z['far_wood'] * np.clip(.34 * g(q, .6) + .22, 0, .85), .82 + .2 * (g(s, .8) - .80)); A = merge(A, z['field'] * .82, .90 * one)
    q, s = clumps(np.dstack([z['B'], z['wood'] * 255]), -.4, 1.3, 2.6); A = merge(A, z['wood'] * np.clip(.40 * g(q, .6) + .06, 0, .8), .80 + .6 * (s - .80)); flat = np.clip(noise((1.2, 14), 90), -1.5, 1.5); A = merge(A, z['reed'] * (.62 + .12 * flat), .90 * one)
    q, s = clumps(np.dstack([z['B'], z['fringe'] * 255]), -.5, 1.1, 1.6); A = merge(A, z['fringe'] * np.clip(.40 * q + .06, 0, .75), s * .98); lb = z['B'] @ L; fb = g(lb, .7) - g(lb, 4); bare = ss(.9, 2.2, noise((3, 9), 91) + .06 * np.clip(-fb, -8, 12)); A = merge(A, z['soil'] * (.94 - .6 * bare), .86 + .03 * noise((6, 26), 97) - .05 * bare + .004 * np.clip(fb, -9, 9))
    fr = z['turf']; d = r['d']; fine = g(ln, .7) - g(ln, 4); near = ss(20, 260, d); form = noise((9, 60), 92) * .6 + noise((4, 24), 93) * .4; blades = ss(12, 34, fine) * (.10 + .70 * near) + ss(14, 32, -fine) * (.05 + .40 * near); tuft = ss(.9, 2.3, noise((3, 6), 94) * .8 + noise((11, 30), 95) * .7 + .3 * near); above = ss(-3, -13, d)
    a = fr * (.965 - .30 * tuft * (.4 + near)) * (1 - blades) * (1 - .82 * above); sh = .915 + .030 * form + .003 * np.clip(fine, -9, 7) - .06 * tuft + .010 * noise((1.2, 5), 96); return A, (a, sh)


TYPES = {'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['far_wood']), ('grass', z['field']), ('wood', z['wood']), ('grass', z['reed']), ('grass', z['fringe']), ('grass', z['soil']), ('grass', z['turf'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-pojezierze-pomorskie')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[(m[..., 3] == 0) | r['water']] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_outside_base_px': int(((S > 25) & (m[..., 3] == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

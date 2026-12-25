#!/usr/bin/env python3
"""Vistula valley SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the plain, meadows and dry sand; the wet rim of every sandbar stays bare. Boughs stay bare. The river does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_wisla_base_v2 as R
from export_wisla_plants import save, zones
from export_town_surface import clumps, merge, paint
from repair_wisla_base_v2 import H, HOR, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r):
    lb = z['B'] @ L; near = ss(420, 860, Y); q, s = clumps(np.dstack([z['B'], z['wood'] * 255]), -.5, 1.2, 1.6); A = merge((zero, one), z['wood'] * np.clip(.36 * g(q, .6) + .20, 0, .85), .82 + .2 * (g(s, .8) - .80)); A = merge(A, z['field'] * .88, .91 + .015 * noise((.8, 9), 90))
    fine = g(lb, .7) - g(lb, 4); tall = np.clip(ss(9, 26, fine) * (.25 + .55 * near) + ss(9, 24, -fine) * (.22 + .45 * near), 0, .85); tuft = ss(.8, 2.2, noise((3, 7), 94) * .8 + noise((9, 26), 95) * .7); av = (.94 - .30 * tuft) * (1 - tall); sv = .90 + .025 * noise((6, 24), 92) - .05 * tuft + .003 * np.clip(fine, -9, 7)
    d = ndi.distance_transform_edt(~r['water']) / np.maximum((Y - HOR) / 420, .12); damp = ss(5, 17, d + 3.5 * noise((2, 9), 96)) * ss(126, 158, g(lb, 1.5)); a = damp * (.96 - .30 * ss(1.3, 2.4, noise((3, 12), 97))); v = np.clip(z['veg'], 0, 1); sh = .925 + .02 * noise((8, 34), 98) + .0022 * np.clip(fine, -9, 7); A = merge(A, v * av + z['sand'] * a, sv * v + sh * (1 - v))
    f = r['occ']['front']; return (A[0], A[1]), (A[0] * (f > 0), A[1])      # full depth on the soft edge of the plane: no seam


TYPES = {'sand': ((230, 190, 90), .70), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['wood']), ('grass', z['field']), ('sand', z['sand']), ('grass', z['veg'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['sand'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-dolina-wisly')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[..., 3] *= np.clip(r['land'] * 2 - 1, 0, 1); v[(m[..., 3] == 0) | r['water']] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_outside_base_px': int(((S > 25) & (m[..., 3] == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

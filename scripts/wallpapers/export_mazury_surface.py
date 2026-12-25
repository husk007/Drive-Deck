#!/usr/bin/env python3
"""Mazury SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the wood of the headlands and on the two near banks, broken by sticks and earth, gone from the strip washed by the waves; reeds stand out of it. The lake does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_mazury_base_v2 as R
from export_mazury_plants import save, zones
from export_town_surface import clumps, merge, paint
from repair_mazury_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r):
    lu = r['near'][..., :3].astype(float) @ L; land = r['occ']['front'].astype(float); sc = np.maximum(Y - 421, 30) / 420; reach = ss(5, 24, r['d'] / sc + 6 * noise((3, 13), 90) + 3 * noise((1.2, 5), 91))
    fine = g(lu, .8) - g(lu, 5); form = noise((7, 40), 92) * .6 + noise((3, 17), 93) * .4; thin = ss(.9, 2.3, form + .10 * np.clip(-fine, -4, 10)); a = reach * (.96 - .60 * thin) * (1 - .55 * ss(9, 20, -fine)); s = .86 + .045 * form + .008 * np.clip(fine, -9, 7) - .05 * thin + .012 * noise((1.3, 6), 94)
    d = np.maximum(ndi.distance_transform_edt(land > .5), 1); s = s - .16 * np.exp(-d / 5); gr = np.clip(z['reed'] * 1.1, 0, 1); foot = ss(.25, .85, g(gr, (6, 9))); s = s - .10 * foot; front = a * land * (1 - .95 * gr) * (1 - .35 * foot)
    t = np.dstack([z['c'], z['back'] * 255]); q, sh = clumps(t, -.5, 1.2, 2.2); wood = z['back'] * np.clip(.52 * q + .10, 0, .85) * (1 - .45 * z['haze']); wood = wood * (1 - z['beds']); return merge((zero, one), wood, sh - .04 * z['haze']), (front, s)


TYPES = {'sand': ((230, 190, 90), .70), 'reeds': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['back']), ('sand', r['occ']['front']), ('reeds', z['reed'] * r['occ']['front'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-mazury')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[(m[..., 3] == 0) | r['water']] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m[..., 3], (11, 5)); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

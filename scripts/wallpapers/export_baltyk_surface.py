#!/usr/bin/env python3
"""Baltyk SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the pines, wind-packed snow on the dunes with sand showing on crests and ripples, thinner towards the sea; the strip washed by the waves stays bare and marram grass stands out of the snow. The sea does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_baltyk_base_v2 as R
from export_baltyk_plants import save, zones
from export_town_surface import clumps, merge, paint
from repair_baltyk_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r):
    lu = r['near'][..., :3].astype(float) @ L; near, front, water = r['occ']['main'].astype(float), r['occ']['front'].astype(float), r['water']; land = near * (1 - g(ndi.binary_dilation(water) * 1., .7)) * ~water
    scale = np.clip((Y - 418) / 300., .02, 1.7); d = ndi.distance_transform_edt(~ndi.binary_dilation(water)); shore = d / (4 + 62 * scale); rag = .22 * noise((3, 16), 90) + .10 * noise((1.2, 5), 91); reach = ss(.75, 1.7, shore + rag)      # waves wash the strip beside the sea
    fine = g(lu, .8) - g(lu, 4); form = np.clip(g(lu, 7) - g(lu, 46), -14, 14); patch = .55 * noise((9, 60), 92) + .35 * noise((3, 18), 93); dune = ss(-60, 60, X + 1.35 * (Y - 424) - 1010); thin = ss(.5, 1.9, patch + .16 * np.clip(fine, -6, 6) + .05 * form + .7 * (1 - dune) - .25)
    a = reach * (.95 - .62 * thin); s = .885 + .011 * form + .010 * np.clip(fine, -8, 8) - .05 * thin + .012 * noise((1.4, 7), 94); lab, _ = ndi.label((z['grass'] > .5) & (g(z['blade'] @ L, .8) < 138), np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; tuft = g(ndi.binary_dilation(n[lab] > np.interp(Y, [440, 560, 650], [8, 24, 56])) * 1., .6); gr = np.clip(z['grass'] * 1.15, 0, 1) * np.clip(tuft * 1.2, 0, 1); drift = g(z['grass'], (3, 5)); a = np.maximum(a, .9 * reach * ss(.05, .3, drift)) * (1 - .93 * gr) * (1 - .55 * z['fringe']); A = (a * land, s)
    t = np.dstack([z['c'], z['back'] * (1 - z['bark']) * 255]); q, sh = clumps(t, -.45, 1.3, 3.2); far = ss(1250, 860, X); wood = z['back'] * np.clip((.60 * q + .10) * (1 - far) + .34 * far, 0, .9); wood = wood * (.35 + .65 * ss(-2, -26, r['up'])); b = merge((zero, one), wood, sh); m = 1 - near
    B = merge((b[0] * m, b[1]), A[0], A[1]); return B, (A[0] * ss(.02, .3, front), A[1])


TYPES = {'sand': ((230, 190, 90), .70), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['back']), ('sand', r['occ']['main']), ('grass', np.maximum(z['grass'], z['fringe']))]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-baltyk')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[(m[..., 3] == 0) | r['water']] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m[..., 3], (11, 5)); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

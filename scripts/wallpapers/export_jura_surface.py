#!/usr/bin/env python3
"""Jura, Ogrodzieniec SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Snow lies on the meadow, on turf-covered ledges of the limestone, on wall tops and tower rims; upright masonry and rock stay bare. The path is trodden, so its snow is thinner.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_jura_base_v2 as R
from export_jura_plants import branches, save, zones
from export_town_surface import merge, paint
from repair_jura_base_v2 import H, L, W, X, Y, g, noise, poly, ss

one, zero = np.ones((H, W)), np.zeros((H, W)); move = lambda v, k, ax: ndi.shift(v, (k, 0) if ax == 0 else (0, k), order=1, mode='nearest')


def ledges(z):
    """Tops of walls, towers and rocks: just under the outline against the sky or against the plane behind."""
    a = z['main']; lu = z['lu']; hard = 1 - np.clip(z['grass'] + z['stone'], 0, 1); wob = noise((1, 5), 41); up = lambda t: np.clip(a - move(a, t, 0), 0, 1)
    rim = np.maximum(up(2) * .95, up(4) * ss(-.6, .5, wob) * .9) * (Y < 600) * hard; line = np.clip(g(lu, (.8, 2.)) - move(g(lu, (.8, 2.)), 3, 0), 0, 99); shelf = z['near'] * hard * (X > 640) * ss(8, 22, line) * ss(-1.2, .2, noise((2, 6), 42)) * .72; crest = z['arch'] * hard * ss(16, 36, line) * ss(-.2, .8, noise((1.5, 5), 43)) * .40
    turf = z['turf'] * ss(-1.2, .4, noise((2, 5), 44) + .06 * np.clip(lu - g(lu, 5), -12, 12)) * .92; return np.clip(np.maximum.reduce([g(rim, .5), g(shelf, .5), g(crest, .5), g(turf, .6)]), 0, .95), .95 + .03 * wob - .02


def ground(z):
    m = np.clip(z['grass'] + z['stone'], 0, 1); lu = z['lu']; fine = g(lu, .8) - g(lu, 4); tall = ss(1.5, 3.1, .13 * -fine + .60 * noise((1.1, 1.8), 95) + .45 * noise((3, 8), 89) + 1.15 * noise((14, 46), 92)); path = g(ss(.55, .9, g(z['stone'], 1.6)) * ss(118, 150, g(lu, 2.5)), 1.)
    a = .97 - .55 * tall; rock = ss(.5, .9, g(z['stone'], 1.)) * (1 - path) * ss(20, 45, np.abs(g(lu, .8) - g(lu, 9))); a = a * (1 - .18 * rock); a = a * (1 - path) + path * (.66 + .14 * np.clip(fine / 9, -1, 1) + .06 * noise((3, 8), 93))
    s1, s2 = g(lu, (5, 8)), g(lu, (14, 26)); rel = np.clip(s1 - s2, -10, 10) * .007 + np.clip(s2 - g(lu, (45, 80)), -12, 12) * .006; w = noise((7, 34), 96); wide = noise((26, 90), 97); shade = .91 + rel + .020 * w + .030 * wide + .010 * noise((1.2, 5), 98) - .07 * path - .05 * tall; return a * m, shade


def build(z, r):
    q = ground(z); led = ledges(z); lf = z['fc'] @ L; n = noise((3, 5), 91); o = merge((zero, one), z['wood'] * np.clip(.24 + .45 * ss(-3, 9, g(lf, .8) - g(lf, 5)) + .06 * n, 0, .8) * (1 - z['main']), .82 + .05 * n); o = merge(o, z['farland'] * .22, .84 * one); roof = z['back'] * (X > 1560) * (Y > 438) * (Y < 486) * (1 - z['wood']) * ss(-2, 12, g(z['fc'] @ L, .8) - move(g(z['fc'] @ L, .8), 4, 0)); o = merge(o, roof * .8 * (1 - z['main']), .94 * one)
    lu = z['lu']; bt = z['bush'] * np.clip(.14 + .62 * ss(-3, 10, g(lu, .7) - g(lu, 6)) + .05 * n, 0, .85); o = merge(o, bt, .85 + .05 * n); o = merge(o, *led); o = merge(o, *q); deck = poly([(1204, 428), (1236, 432), (1160, 446), (1005, 463), (900, 479), (832, 486), (832, 482), (900, 473.5), (1000, 459), (1140, 440)], .7) * z['main']; o = merge(o, deck * (.74 + .10 * n), .93 + .02 * n); br = branches()[..., 3] / 255.; tw = np.clip(br - move(br, 1.4, 0), 0, 1) * ss(566, 540, Y) * .75
    # hollow round the foot of the tree and its soft shadow
    x, y = 236, 571; foot = np.exp(-(((X - x) / 34) ** 2 + ((Y - y) / 6) ** 2)); o = (o[0], o[1] - .10 * foot * np.clip(z['grass'] + z['stone'], 0, 1)); f = merge((q[0] * ss(.02, .3, z['front']), q[1]), tw, .97 * one); return o, f


TYPES = {'stone': ((90, 160, 220), .55), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('stone', al), ('wood', z['wood']), ('wood', z['farland']), ('wood', z['bush']), ('grass', z['turf']), ('grass', z['grass'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al > 0; a = np.minimum(a, al); a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-jura')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f); br = branches()[..., 3]
    for v, k in ((sb, m[..., 3]), (sf, np.maximum(m[..., 3], br))): v[..., 3] = np.minimum(v[..., 3], k); v[k == 0] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); up = np.maximum(m[..., 3], br); rep = {'types_px': n, 'checks': {'snow_outside_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

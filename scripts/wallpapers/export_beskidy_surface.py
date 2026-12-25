#!/usr/bin/env python3
"""Beskidy, Babia Gora SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Mountains: open belt almost white with stones and gullies showing, dwarf pine half buried, frosted forest, white meadows.
Ridge: snow fills the ground between the tussocks, dry blades stand out of it. Order: BASE back, crowns, BASE main, ground, snow_cover_back, BASE front, ground, snow_cover_front.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_beskidy_base_v2 as R
from export_beskidy_plants import save, zones
from export_town_surface import merge, paint, rim
from repair_beskidy_base_v2 import H, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def mountains(z):
    lu, b = z['lu'], z['back']; hp = lu - g(lu, 3); form = np.clip(g(lu, 5) - g(lu, 34), -14, 14); n = noise((5, 12), 91); belt = np.clip(z['open'] + z['pine'] + z['stones'], 0, 1); A = (zero, one)
    A = merge(A, belt * (.94 - .22 * ss(1.4, 2.4, noise((1.2, 4), 92)) * ss(.5, 1, z['open'])), .93 + .010 * form + .004 * n); A = (A[0] * (1 - z['pine'] * (.30 + .34 * ss(3, -5, hp))) * (1 - .45 * z['stones'] * ss(2, -5, hp)), A[1])
    f = np.clip(z['spruce'] + z['leafy'], 0, 1); high = ss(620, 430, Y); q = g(ss(-7, 12, g(lu, .9) - g(lu, 7)), .7); A = merge(A, np.clip(.12 + .10 * high + q * (.40 + .30 * high) + .03 * n, 0, .85) * f * (1 - .30 * z['leafy']), .74 + .16 * q); A = merge(A, z['meadow'] * .95, .92 + .012 * form)
    return merge(A, z['hill'] * (.42 + .16 * ss(-3, 6, hp)), .84 * one)


def move(v, k, axis): return ndi.shift(v, (k, 0) if axis == 0 else (0, k), order=0, mode='nearest')


def ridge(z):
    """Alpha and shade of the snow on the whole ridge: a smooth cover, tall tussocks stand out of it."""
    lu, m = z['lu'], z['turf']; fine = lu - g(lu, 2.4); near = ss(0, 260, z['up']); dens = g(z['gold'], (5, 9)); tall = g(ss(1, 10, fine) * z['gold'], (4, 7)); e = ss(.42, .78, dens * .55 + tall * 1.15 + .13 * noise((13, 30), 93) - .10 * ss(60, 0, z['up'])); out = np.clip(e * (.55 + .45 * near), 0, 1); rag = .20 * noise((1.3, 2.2), 98) + .14 * noise((3, 6), 99) + .016 * np.clip(g(fine, .7), -12, 14); bare = ss(.16, .56, out + rag * ss(.01, .16, out))
    dust = ss(.2, 1.3, noise((3, 9), 94) - .05 * np.clip(fine, -12, 12)); a = .97 * (1 - bare) + bare * (.08 + .30 * dust); line = np.clip(g(fine, .6), 0, 40) * ss(2.5, 6, g(ss(12, 20, fine), 1.6) * 30); lone = ss(13, 22, line) * ss(30, 120, z['up']) * ss(.02, .30, g(out, 9)); a = np.maximum(a * (1 - .85 * lone), .03)
    s1, s2 = g(lu, (4, 6)), g(lu, (11, 18)); light = lambda v, k: v - .5 * (move(v, k, 0) + move(v, -k, 1)); mound = np.clip(light(s1, 5), -9, 9) * .013 + np.clip(light(s2, 14), -9, 9) * .013; lee = g(out, 4) * (1 - bare) * np.clip(g(move(out, 9, 0), 4) * 1.2, 0, 1); shade = .89 + 1.25 * mound + .02 * noise((4, 26), 96) + .012 * noise((1.2, 5), 97) - .55 * lee - .05 * out; return a * m * (1 - ss(.25, .7, z['stone'])), shade


def build(z, r):
    a, s = ridge(z); of = r['occ']['front'].astype(float); st = ss(.25, .7, z['stone']); big = ndi.grey_dilation(st, (5, 5)); cap = g(np.clip(big - move(st, 7, 0), 0, 1), .7); q = merge((a, s), cap * .96, .97 * one); f = (q[0], q[1]); b = merge(mountains(z), q[0], q[1]); return b, (f[0] * of, f[1])


TYPES = {'stone': ((90, 160, 220), .55), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['back']), ('grass', z['open'] + z['meadow']), ('stone', z['stones']), ('grass', z['near']), ('stone', z['stone'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-beskidy')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); sb, sf = paint(b), paint(f); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); m = r['base']
    S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m[..., 3], (11, 5)); rep = {'types_px': n, 'checks': {'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'snow_outside_base_px': int(((S > 25) & (m[..., 3] == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

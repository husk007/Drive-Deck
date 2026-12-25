#!/usr/bin/env python3
"""Bieszczady, Polonina Carynska SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Mountains: frosted bare beech forest, white mountain meadows. Spur: wind-packed snow, tussocks showing on its edge. Near ridge: deep snow where the herbs died back, tall dry blades stand out of it.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_bieszczady_base_v2 as R
from export_bieszczady_plants import save, zones
from export_town_surface import merge, paint
from repair_bieszczady_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def mountains(z):
    lu, b = z['fl'], z['back'] * (1 - z['near']); q = g(ss(-5, 9, g(lu, .8) - g(lu, 6)), .6); n = noise((5, 14), 91); form = np.clip(g(lu, 5) - g(lu, 34), -14, 14); far = ss(.1, .7, z['depth']); high = ss(560, 240, Y); top = b * ss(236, 196, Y + 5 * noise((5, 12), 90)) * ss(330, 420, X) * ss(960, 860, X) * (1 - far) * (1 - z['wood'])
    A = merge((zero, one), b * (.46 + .16 * far + (.22 * q + .02 * n) * (1 - far)), .80 + .06 * far + .008 * form + .06 * q * (1 - far)); A = merge(A, z['wood'] * (1 - z['near']) * np.clip(.10 + .10 * high + q * (.42 + .22 * high) + .04 * n, 0, .85), .74 + .16 * q); A = merge(A, top * .78, .90 + .012 * form); return merge(A, z['pasture'] * (1 - z['near']) * .72, .90 + .010 * form)


def move(v, k, axis): return ndi.shift(v, (k, 0) if axis == 0 else (0, k), order=0, mode='nearest')


def ground(z):
    """Alpha and shade of the snow on spur and ridge: a smooth cover, tussocks stand out of it."""
    lu, m, fr = z['lu'], z['turf'], z['front']; fine = lu - g(lu, 2.4); near = fr * ss(560, 900, Y); dens = g(z['gold'], (5, 9)); tall = g(ss(1, 10, fine) * (z['gold'] + .5 * z['red']), (4, 7)); e = ss(.42, .80, dens * .5 + tall * 1.1 + .13 * noise((13, 30), 93) + .16 * fr); out = np.clip(e * (.45 + .5 * near), 0, 1)
    rag = .20 * noise((1.3, 2.2), 98) + .14 * noise((3, 6), 99) + .016 * np.clip(g(fine, .7), -12, 14); bare = ss(.18, .58, out + rag * ss(.01, .16, out)); dust = ss(.2, 1.3, noise((3, 9), 94) - .05 * np.clip(fine, -12, 12)); a = .97 * (1 - bare) + bare * (.10 + .32 * dust)
    spur = m * (1 - fr); peek = ss(.7, 2.8, g(-fine, .8) * .30 + .45 * noise((1.2, 2.6), 95) + .55 * noise((3, 10), 89) + 1.0 * noise((11, 40), 92) + .5 * ss(60, 0, z['up']) - .5); a = a * (1 - spur) + spur * np.maximum(.95 - .62 * peek, .2)
    s1, s2 = g(lu, (4, 6)), g(lu, (11, 18)); light = lambda v, k: v - .5 * (move(v, k, 0) + move(v, -k, 1)); mound = np.clip(light(s1, 5), -9, 9) * .010 + np.clip(light(s2, 14), -9, 9) * .012; lee = g(out, 4) * (1 - bare) * np.clip(g(move(out, 9, 0), 4) * 1.2, 0, 1)
    side = g(ss(768, 792, X + .16 * (Y - 420)), (3, 5)) * spur; shade = .90 + 1.2 * mound + .02 * noise((4, 26), 96) + .012 * noise((1.2, 5), 97) - .5 * lee * fr - .05 * out - .16 * side - .10 * g(fr, (10, 14)) * spur; return a * m * (1 - .85 * ss(.3, .7, z['stone'])), shade


def build(z, r):
    a, s = ground(z); of = z['front']; st = ss(.3, .7, z['stone']); cap = g(np.clip(ndi.grey_dilation(st, (3, 5)) - move(st, 5, 0), 0, 1), .7) * z['near']; q = merge((a, s), cap * .92, .97 * one); return merge(mountains(z), q[0], q[1]), (q[0] * ss(.02, .3, of), q[1])


TYPES = {'stone': ((90, 160, 220), .55), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['back']), ('grass', z['pasture']), ('grass', z['near']), ('stone', z['stone'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-bieszczady')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[m[..., 3] == 0] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m[..., 3], (11, 5)); rep = {'types_px': n, 'checks': {'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'snow_outside_base_px': int(((S > 25) & (m[..., 3] == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

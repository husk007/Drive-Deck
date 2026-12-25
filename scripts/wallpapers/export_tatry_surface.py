#!/usr/bin/env python3
"""Tatry, Morskie Oko SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow of the massif follows real snow: the May photo of Malgorzata Gajecka (CC BY-SA 3.0) registered to this view, filled up to midwinter on everything that does not hang; right of that photo
and on Mnich the same rule works on the light and dark of the rock. Order: BASE back, BASE main, snow_cover_back, BASE front, ground_winter, snow_cover_front. The lake stays open: no ice in assets-v1.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tatry_base_v2 as R
from export_mszczonow_trunks import save
from export_tatry_plants import zones
from export_town_surface import clumps, merge, paint, rim
from repair_tatry_base_v2 import H, L, W, X, Y, g, noise, poly, ss

one = np.ones((H, W))


def back(m, own, ex, z):
    lu, al = z['lu'], z['al']; b = z['back']; n = noise((5, 10), 91); hp = lu - g(lu, 3); seen = g(ex['valid'] * 1., 6) * ss(1172, 1130, X); may = ex['may_snow']
    lit = ss(-2, 16, lu - g(lu, 14)) * .75 + .25 * ss(-3, 10, hp); steep = ss(.2, 1.1, noise((40, 5), 92)) * ss(520, 420, Y); rule = np.clip(.18 + .85 * lit - .35 * steep + .10 * n, 0, .94); full = np.maximum(may * .97, np.clip(.62 * rule + .5 * g(may, 3), 0, .9)); a = full * seen + rule * (1 - seen)
    a = np.maximum(a, np.clip(z['grass'] * .85 + z['scrub'] * (.25 + .55 * ss(-2, 9, hp)), 0, .93) * (Y > 300) * (.75 + .25 * ss(-1, 1, n))); screes = b * ss(108, 140, g(lu, 1.5)) * (Y > 380); a = np.maximum(a, screes * .92); a = np.maximum(a, rim(al, 3) * b * .9)
    A = merge((np.zeros((H, W)), one), a * b, .90 + .004 * np.clip(hp, -22, 14) + .015 * n)
    s = (own == 2) * al * (1 - ex['lake']); t = np.dstack([z['c'], s * 255]); q, sh = clumps(t, -.5, 1.5, 4.); fleck = ss(-2, 9, g(lu, .8) - g(lu, 5)); q = (.45 * q + .30 * fleck + .14) * (.9 + .1 * np.clip(n, -1, 1)); open_ = s * ss(20, 40, z['warm']) * ss(58, 78, g(lu, 2)); A = merge(A, np.maximum(q * .86, open_ * .8) * s, sh); A = merge(A, s * .10, .84 * one)
    return A[0] * (1 - (z['front'] > .5)) * (1 - ex['lake']), A[1]


def front(m, own, ex, z):
    lu, f = z['lu'], z['front']; hp = lu - g(lu, 2); stones = f * (1 - z['veg']) * (1 - z['bark']); q, s = clumps(np.dstack([z['c'], z['veg'] * 255]), -.35, .85, 3.); A = merge((np.zeros((H, W)), one), np.clip(.74 * g(q, .6) + .12 + .10 * ss(-2, 10, hp), 0, .92) * z['veg'], .5 * s + .46)
    lit = g(lu, 1.6); up = lit - np.roll(lit, 5, 0); lid = ss(112, 146, lit + .5 * np.clip(up, -30, 30)); cap = np.clip(lid * (.86 + .10 * noise((2, 4), 95)), 0, .96); A = merge(A, stones * cap, .94 + .0032 * np.clip(hp, -26, 14)); b = z['bark']; A = merge(A, rim(b, 1) * b * .8, .95 * one)
    lk = ndi.binary_dilation(ex['lake'] > .5, np.ones((4, 1))); return A[0] * f * (1 - g(lk * 1., .7)), A[1]


TYPES = {'stone': ((90, 160, 220), .55), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .55)}


def wet(m, own, ex, z):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, q in [('stone', z['back'] + z['front']), ('grass', np.maximum(z['grass'], z['scrub'])), ('wood', (own == 2) * z['al']), ('grass', z['veg']), ('wood', z['bark'])]: q = np.clip(q, 0, 1); col, w = TYPES[k]; o[q > .5] = col; a = a * (1 - q) + w * q
    a *= z['al'] * (1 - ex['lake']); a[a < .01] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['stone'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-tatry')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    m, own, ex = R.build(); ex['lake'] = (ex['lake'] > .5) * 1.; z = zones(m, own, ex); sb, sf = paint(back(m, own, ex, z)), paint(front(m, own, ex, z)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(m, own, ex, z); save(w, o / 'wetness_mask.png'); wm = ex['lake']; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m[..., 3], (11, 5)); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

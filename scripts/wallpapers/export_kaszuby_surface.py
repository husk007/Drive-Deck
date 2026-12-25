#!/usr/bin/env python3
"""Kaszuby SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the woods and fields beyond the lake and on the headlands (back), and an even cover on the meadow slope with turf and dry lupin stems standing out of it (front). The lake does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
import repair_kaszuby_base_v2 as R
from export_kaszuby_plants import field, lupins, save, zones
from export_town_surface import clumps, merge, paint
from repair_kaszuby_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r, old):
    lf, ln = z['F'] @ L, z['N'] @ L; q, s = clumps(np.dstack([z['F'], z['up'] * 255]), -.5, 1.2, 1.8); hz = z['haze']; A = merge((zero, one), (z['up'] - z['field']) * np.clip(.30 * g(q, .7) * (1 - .45 * hz) + .16 + .22 * hz, 0, .85), .84 + .25 * (g(s, .8) - .80) - .03 * hz); A = merge(A, z['field'] * (.80 - .25 * hz), (.91 - .04 * hz))
    q, s = clumps(np.dstack([z['N'], z['wood'] * 255]), -.4, 1.3, 2.6); A = merge(A, z['wood'] * np.clip(.46 * g(q, .6) + .07 + .10 * ss(560, 400, Y), 0, .86), .80 + .6 * (s - .80)); A = merge(A, r['spit'] * ss(398, 450, X) * (.74 + .10 * np.clip(noise((1.2, 18), 90), -1.5, 1.5)), .90 * one)
    # slope: tufts of the turf thin the cover near the viewer; long shallow drifts
    fr = r['front']; fine = g(ln, .7) - g(ln, 4); near = ss(740, 930, Y); form = noise((9, 60), 92) * .6 + noise((4, 24), 93) * .4; tuft = ss(.75, 2.3, noise((2.2, 4.5), 94) * .8 + noise((9, 26), 95) * .7 + .05 * np.clip(-fine, -8, 12) + .25 * near); a = fr * (.965 - tuft * (.34 + .42 * near)); sh = .915 + .030 * form + .005 * np.clip(fine, -9, 7) - .07 * tuft + .010 * noise((1.2, 5), 96)
    crest = np.exp(-np.maximum(r['d'], 0) / 9); sh = sh + .03 * crest; w = np.clip(old[..., 3] * 1.05, 0, 1); lee = np.roll(g(w, (1.2, 2.0)), 3, 1); foot = g(w, (3, 4)); sh = sh - .12 * lee - .05 * foot; return A, (a * (1 - .96 * w), sh)


TYPES = {'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.
    for k, q in [('wood', z['up']), ('grass', z['field']), ('wood', z['wood']), ('grass', r['spit']), ('grass', r['front'])]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-kaszuby')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r, lupins(field(r), 'winter')); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[(m[..., 3] == 0) | r['water']] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'snow_on_water_px': int(((S > 25) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_outside_base_px': int(((S > 25) & (m[..., 3] == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

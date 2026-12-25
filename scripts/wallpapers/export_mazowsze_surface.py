#!/usr/bin/env python3
"""Mazowsze SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Snow on the fields, the verge, the grass strip and thinner in the wheel tracks; caps on the heads and root flares of the willows. Withies and upright bark stay bare.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_mazowsze_base_v2 as R
from export_mazowsze_plants import save, trunks, zones
from export_town_surface import clumps, merge, paint, rim
from repair_mazowsze_base_v2 import H, L, W, X, Y, g, noise, ss

one, zero = np.ones((H, W)), np.zeros((H, W))


def build(z, r):
    lb = z['B'] @ L; near = ss(650, 900, Y); q, s = clumps(np.dstack([z['B'], z['wood'] * 255]), -.5, 1.2, 1.6); A = merge((zero, one), z['wood'] * np.clip(.24 * g(q, .8) + .16, 0, .6), .82 + .2 * (g(s, .8) - .80)); A = merge(A, z['far'] * .92, .91 + .015 * noise((.8, 14), 90))
    fine = g(lb, .7) - g(lb, 4); tall = np.clip(ss(10, 30, fine) * (.24 + .26 * near) + ss(12, 32, -fine) * (.18 + .24 * near), 0, .7); tuft = ss(.8, 2.2, noise((3, 9), 94) * .8 + noise((9, 26), 95) * .7); av = (.95 - .30 * tuft) * (1 - tall) * (1 - .35 * z['herb']); sv = .90 + .025 * noise((6, 24), 92) - .05 * tuft + .003 * np.clip(fine, -9, 7)
    rut = ss(-.6, 1.4, noise((3, 5), 96) + .6 * noise((10, 14), 97)); k = z['soil']; kv = z['veg']; w = np.maximum(k + kv, 1e-3); sa = (.94 - .34 * rut) * (1 - .5 * ss(12, 28, -fine)); A = merge(A, (kv * av + k * sa) / w * np.clip(w * 1.3, 0, 1), (kv * sv + k * (.885 + .02 * noise((5, 18), 98) + .003 * np.clip(fine, -9, 7))) / w)
    # willows: upper faces of heads and roots, behind the withies that spring from them
    b = r['bole']; c = r['bole_c']; lu = c @ L; up = np.zeros((H, W)); drift = np.zeros((H, W))
    for i, p in enumerate(R.BOLES):
        o = r['own'] == i + 1; hx, hy = R.HEADS[i]; t = max(int(round((9, 7, 5, 3, 2, 2)[i])), 1); e = rim(b * o, t, 1); d = np.zeros((H, W)); k = (4, 3, 2, 1, 1, 1)[i]; d[k:] = lu[:-k]; face = ss(4, 20, lu - d) * ss(52, 88, lu) * (b * o); top = ss(hy + 46 * t / 9, hy + 12 * t / 9, Y); foot = ss(735, 775, Y) * (i == 0) * ss(300, 350, X); up = np.maximum(up, np.clip(np.maximum(e * ss(-1.0, .9, noise((2.2, 4.5), 61)) * .8, face * .8) * np.maximum(top, foot), 0, 1)); s = b * o; dn = np.zeros((H, W)); w = (13, 8, 7, 4, 3, 3)[i]
        for j in range(1, w): dn[:-j] = np.maximum(dn[:-j], ((s[:-j] > .5) & (s[j:] < .3)) * (1 - j / w))
        dn = g(dn * ((X > 320) | (i > 0)), (.8, 1.8)); low = max(q[1] for q in p); drift = np.maximum(drift, ss(.18, .5, dn + .16 * noise((1.4, 4.0), 63)) * (dn > .02) * ss(low - 9 * w, low - 6 * w, Y))
    up = np.maximum(np.clip(g(up, .8) * 1.5, 0, .92), np.clip(g(drift, .6) * 1.1, 0, .95)) * (1 - .9 * r['front_wood']); f = r['occ']['front']; C = merge((A[0] * (f > 0), A[1]), up, .90 + .05 * np.clip((lu - 80) / 50, -1, 1)); return A, C


TYPES = {'soil': ((230, 190, 90), .75), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = z['al']; tr = np.clip(trunks(r)[0][..., 3] / 255., 0, 1)
    for k, q in [('wood', z['wood']), ('grass', z['far'] + z['veg']), ('soil', z['soil']), ('wood', r['bole'] * (tr > .5))]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['grass'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-mazowsze')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True); r = R.build(); r['front_wood'] = r['wood'] * (r['bole'] < .5); z = zones(r); b, f = build(z, r); m = r['base'][..., 3]; tr = trunks(r)[0][..., 3]
    sb, sf = paint(b), paint(f); sb[m == 0] = 0; sf[(m == 0) & (tr == 0)] = 0; save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); S = np.maximum(sb[..., 3], sf[..., 3]); V = (m > 0) | (tr > 0)
    rep = {'types_px': n, 'water_px': 0, 'checks': {'snow_outside_material_px': int(((S > 25) & ~V).sum()), 'wetness_outside_material_px': int(((w[..., 3] > 0) & ~V).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

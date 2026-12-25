#!/usr/bin/env python3
"""Bialowieza Forest SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Snow lies on the litter, thinner under the overhang of the fallen giant, and as caps on the upper side of every log. Upright living trunks stay bare.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_bialowieza_base_v2 as R
from export_bialowieza_plants import save, stems, zones
from export_town_surface import merge, paint
from repair_bialowieza_base_v2 import BACKLOGS, BRANCHES, GIANT, H, L, LIMB, MOSSLOG, RIGHTLOG, ROOTS, STUB, W, X, Y, g, noise, poly, ss

one, zero = np.ones((H, W)), np.zeros((H, W)); move = lambda v, k, ax: ndi.shift(v, (k, 0) if ax == 0 else (0, k), order=1, mode='nearest')
CAPS = [(GIANT, [(20, 9), (100, 27), (300, 37), (540, 33), (600, 18), (700, 7), (830, 6), (850, 13), (1100, 13), (1400, 20), (1672, 16)], 1), (STUB, [(232, 7), (360, 6)], 2), (LIMB, [(40, 4), (165, 2.5)], 3), (RIGHTLOG, [(1088, 9), (1300, 14), (1672, 19)], 4), (BACKLOGS[0], [(735, 6), (980, 7), (1320, 9)], 5), (BRANCHES[0], [(0, 6), (160, 6)], 6), (BRANCHES[1], [(0, 10), (330, 13), (620, 14)], 7), (BRANCHES[2], [(360, 7), (770, 9)], 8), (MOSSLOG, [(40, 9), (250, 12)], 9)]


def caps(z):
    lu = z['lu']; hp = np.clip((g(lu, .8) - g(lu, 5)) / 12, -1.5, 1.5); o = (zero, one); lee = zero.copy(); soft = noise((2, 7), 41); wide = noise((3, 26), 42)
    for p, t, i in CAPS:
        m = poly(p); top = np.where(m.max(0) > .5, np.argmax(m > .5, 0), 0).astype(float); on = m.max(0) > .5; k = np.interp(X[0], *zip(*t))[None] * (1 + .22 * wide); d = Y - top[None]; body = np.clip(d + 1.5 + 1.2 * ss(0, 8, k), 0, 1); a = body * ss(1.12, .62, d / k + .13 * soft - .10 * hp) * on[None]; a = g(a * np.maximum(m, body * (d < 1)), .5)
        o = merge(o, a * .97, .97 - .20 * np.clip(d / k, 0, 1) ** 1.6 + .02 * hp + .015 * wide)
        low = np.where(on, H - 1 - np.argmax(m[::-1] > .5, 0), 0).astype(float)[None]; lee = np.maximum(lee, np.exp(-np.clip(Y - low, 0, 99) / (12. if i in (1, 4) else 5.)) * (Y > low) * on[None])
    lee = g(lee, (1.5, 9))
    # broken timber: thin snow where a splinter faces up
    q = poly(GIANT) * (X > 540); line = np.clip(g(lu, (.8, 2.)) - move(g(lu, (.8, 2.)), 3, 0), 0, 99); s = q * ss(9, 24, line) * ss(-.7, .5, noise((3, 8), 43)) * .72; return merge(o, g(s, .5), .93 * one), lee


def ground(z, lee):
    m = z['litter']; lu = z['base'] @ L; hp = g(lu, .7) - g(lu, 4); near = ss(420, 860, Y); w = noise((6, 30), 96); wide = noise((22, 80), 97); fine = noise((1.1, 1.8), 95); poke = ss(2.2, 3.5, .10 * hp + .70 * fine + .5 * noise((3, 7), 89) + 1.05 * noise((14, 40), 92)) * (.35 + .65 * near); poke = g(poke, .7); m = m * ss(30, 60, X + 60 * ss(392, 404, Y)); a = .965 - .62 * poke - .55 * lee * ss(-1, .6, noise((3, 6), 90) + 1.4 * lee)
    s1, s2 = g(lu, (5, 8)), g(lu, (16, 28)); rel = np.clip(s1 - s2, -12, 12) * .009; return np.clip(a, 0, 1) * m, .90 + rel + .022 * w + .028 * wide + .012 * noise((1.2, 5), 98) - .22 * lee - .05 * poke


def build(z, r):
    c, lee = caps(z); q = ground(z, lee); of = z['front']; tb, tf = stems(r); far = ss(352, 390, Y + 3 * noise((3, 20), 99)) * (1 - z['main']) * .85 * (1 - .8 * tb[..., 3] / 255.); ta = tf[..., 3] / 255.; foot = np.clip(ta - move(ta, -5, 0), 0, 1) * (Y > 395) * (Y < 530) * (1 - of) * ss(-1.1, .3, noise((1.5, 5), 45)) * .95
    b = merge((zero, one), far, .88 * one); b = merge(b, *q); b = merge(b, *c); cut = np.maximum(of, 0); f = (q[0] * of, q[1]); f = merge(f, c[0] * np.maximum(of, ndi.grey_dilation(of, (7, 3)) * ((X < 1300) & (Y < 700))), c[1]); f = merge(f, g(foot, .6), .93 * one); return b, f


TYPES = {'litter': ((120, 70, 40), .60), 'wood': ((140, 100, 60), .60), 'moss': ((60, 170, 60), .40)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['near'][..., 3] / 255.; ms = g(ss(.40, .30, g(r['bg'], 1.5)) * ss(-9, 0, g(r['gr'], 1.5)), 1.) * r['wood']
    for k, q in [('litter', al), ('wood', r['wood']), ('moss', ms)]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a = np.minimum(a, al); a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['litter'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-bialowieza')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f)
    for v in (sb, sf): v[..., 3] = np.minimum(v[..., 3], ndi.maximum_filter(m[..., 3], (5, 3)))
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); rep = {'types_px': n, 'checks': {'snow_outside_base_px': int(((S > 25) & (ndi.maximum_filter(m[..., 3], (5, 3)) == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

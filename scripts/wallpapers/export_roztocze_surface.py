#!/usr/bin/env python3
"""Roztocze, Stawy Echo SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py).

Snow on the wood, thin on the reeds, thick on the beach, gone from the strip washed by the pond; on the boardwalk it lies on the deck and on the tops of the rails, never on upright posts. The pond does not freeze.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_roztocze_base_v2 as R
from export_roztocze_plants import FOOT, save, tree, zones
from export_town_surface import cap, clumps, merge, paint
from repair_roztocze_base_v2 import DX, H, HOR, L, OUTER, W, X, Y, g, noise, poly, ss

one, zero = np.ones((H, W)), np.zeros((H, W)); at = lambda p: [(x + DX, y) for x, y in p]
DECK = [(669, 678), (669, 684), (647, 684), (647, 690), (629.5, 714), (629.5, 747), (606, 748), (600.5, 752), (548, 828), (548, 876), (518, 880), (504, 889), (467, 943), (1191, 943), (1154, 888), (1149, 882), (1113, 882), (1109.5, 876), (1109.5, 832), (1054, 755), (1049, 749), (1025, 748), (1023, 743), (1024, 716), (1005, 691), (1001, 685), (984, 684), (983, 678)]
LOW = ([(190, 985), (236, 941), (289, 889), (371.5, 823), (504, 707), (548, 671), (600, 626.5), (629, 604), (671, 577)], [(981, 577), (1005, 590.5), (1024, 603), (1054, 627), (1109.5, 671), (1154, 707), (1289.5, 823), (1372, 891), (1429, 941), (1500, 1003), (1590, 1080)])      # lower edge of the hand rails
MID = [[(630, 656), (646, 639)], [(549, 747), (600, 687)], [(376, 937), (440, 860), (503, 789)], [(1006, 639), (1023, 656)], [(1055, 688), (1108, 744)], [(1155, 794), (1278, 940)]]


def rails():
    """Upper faces of the two hand rails: from the outer edge to a little over half of the rail."""
    o = zero
    for k, low in enumerate(LOW):
        top = [p for p in OUTER if (p[0] < 671 if k == 0 else p[0] > 984) and p[1] < 943]; lx = X[0] - DX; t = np.interp(lx, *zip(*sorted(top))); b = np.interp(lx, *zip(*low)); q = .50 * (b - t); inside = (lx > (76 if k == 0 else 983)) & (lx < (669 if k == 0 else 1590)); o = np.maximum(o, np.clip(Y - t[None] + 1.8, 0, 1) * np.clip((t + q)[None] - Y + .5 * noise((1, 5), 95 + k), 0, 1) * inside[None])
    return o


def build(z, r):
    lu = r['near'][..., :3].astype(float) @ L; land = r['land'].astype(float); sc = np.maximum(Y - HOR, 30) / 420; reach = ss(6, 26, r['d'] / sc + 6 * noise((3, 13), 90) + 3 * noise((1.2, 5), 91)); fine = g(lu, .8) - g(lu, 5); form = noise((9, 46), 92) * .6 + noise((3, 17), 93) * .4; thin = ss(1.1, 2.5, form + .10 * np.clip(-fine, -4, 10))
    a = reach * (.97 - .50 * thin) * (1 - .35 * ss(9, 20, -fine)); s = .88 + .045 * form + .007 * np.clip(fine, -9, 7) - .05 * thin + .012 * noise((1.3, 6), 94); s = s - .12 * ss(0, 1, g(r['occ']['front'], (9, 12)) * 1.6) * (1 - r['occ']['front']); gr = np.clip(z['tuft'] * 1.1, 0, 1); hollow = np.exp(-(((X - FOOT[0]) / 88) ** 2 + ((Y - FOOT[1]) / 15) ** 2)); beach = a * land * (1 - .92 * gr) * (1 - .30 * ss(.2, .8, g(gr, (6, 9)))) * (1 - .55 * hollow); s = s - .10 * hollow
    q, sh = clumps(np.dstack([z['c'], z['back'] * 255]), -.8, 1.4, 1.8); w = z['back'] * np.clip(.42 * q + .10, 0, .8); o = merge((zero, one), w, sh - .03); m = z['reed'] * (z['refl'] <= 0) * (Y <= r['bank'][None]) * (1 - z['bush']); q, sh = clumps(np.dstack([z['mea'], m * 255]), -.7, 1.1, 1.6); lie = ss(-1.4, 1.2, noise((1.6, 22), 96)) * ss(1.02, .80, (Y - HOR) / (r['bank'][None] - HOR)); o = merge(o, m * np.clip(.42 * q + .50 * lie, 0, .88), sh * .98)
    q, sh = clumps(np.dstack([z['mea'], z['bush'] * 255]), -.2, 1.2, 1.8); o = merge(o, z['bush'] * np.clip(.62 * q, 0, .8), sh); o = merge(o, beach, s)
    ar = r['arch'][..., 3] / 255.; al = r['arch'][..., :3].astype(float) @ L; gap = g(al, .7) - g(al, (6, 9)); d = poly(at(DECK)).astype(float); dp = 1 - np.exp(-ndi.distance_transform_edt(d > .5) / 5); f = merge((zero, one), d * ar * (.96 - .30 * ss(12, 34, -gap)) * (1 - .32 * ss(1.0, 2.2, noise((5, 24), 97))), .84 + .07 * dp + .028 * noise((3, 14), 98) + .0022 * np.clip(gap, -26, 14)); f = merge(f, rails() * np.clip(.95 - .22 * ss(1.2, 2.4, noise((3, 9), 99)), 0, 1), .95 + .02 * noise((2, 8), 100))
    for i, p in enumerate(MID): ca, cs = cap(at(p), 3.2 + 2.6 * (max(y for _, y in p) - 640) / 300, 120 + i); f = merge(f, ca * .92, cs)
    return o, f


TYPES = {'paving': ((0, 120, 255), .80), 'sand': ((230, 190, 90), .70), 'reeds': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .55)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.; fr = r['occ']['front']
    for k, q in [('wood', z['back']), ('sand', r['land'].astype(float)), ('reeds', np.maximum(z['reed'] * (Y <= r['bank'][None]), z['tuft'])), ('wood', fr), ('paving', poly(at(DECK)) * fr)]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * ~r['water']; a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-roztocze')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f); sb[(m[..., 3] == 0) | r['water']] = 0; up = ndi.maximum_filter(m[..., 3], (11, 5))
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png'); wm = r['water'] * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    rep = {'types_px': n, 'water_px': int(wm.sum()), 'checks': {'back_snow_on_water_px': int(((sb[..., 3] > 25) & (wm > 0)).sum()), 'front_snow_off_boardwalk_over_6px': int(((sf[..., 3] > 25) & (ndi.maximum_filter(r['arch'][..., 3], 13) == 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

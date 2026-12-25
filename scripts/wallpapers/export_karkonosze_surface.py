#!/usr/bin/env python3
"""Karkonosze, Sniezne Kotly SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view.

Walls: snow only on ledges, gullies and the rim, steep rock stays bare. Screes and valley floor: deep snow, stones and dwarf pine showing. Station: roof edge and tower top.
Near plane: snow on the boughs of dwarf pine and spruce, caps on the boulders, deep snow over the moss. The sapling stands in front of the snow.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_karkonosze_base_v2 as R
from export_karkonosze_plants import save, trunk
from export_town_surface import cap, clumps, merge, paint
from repair_karkonosze_base_v2 import H, L, W, X, Y, g, noise, poly, ss

one, zero = np.ones((H, W)), np.zeros((H, W))
# foot of the cliffs: above it rock stands steep, below it lie screes and turf
FOOT = [(0, 372), (60, 392), (140, 418), (200, 462), (280, 492), (345, 494), (400, 486), (465, 490), (500, 425), (560, 468), (620, 484), (690, 512), (750, 524), (800, 516), (850, 524), (900, 530), (945, 546), (1000, 522), (1080, 520), (1150, 492), (1230, 462), (1300, 430), (1360, 380), (1420, 318), (1500, 268), (1672, 230)]
BOULDERS = [[(222, 842), (285, 795), (340, 784), (400, 788), (440, 806), (510, 826), (562, 880), (520, 892), (380, 866), (300, 872), (240, 850)], [(180, 908), (215, 880), (250, 871), (296, 880), (298, 902), (240, 925)], [(0, 868), (30, 874), (62, 888), (40, 905), (0, 930)], [(735, 772), (770, 743), (800, 730), (835, 733), (880, 743), (962, 786), (880, 790), (760, 782)]]


def move(v, k): return ndi.shift(v, (k, 0), order=0, mode='nearest')


def stones(r):
    c = r['near'][..., :3].astype(float); near = r['near'][..., 3] / 255.; bare = ss(9, 4, g(c[..., 1] - c[..., 0], 1.2)); return near * np.maximum(np.maximum.reduce([poly(p, 1.2) for p in BOULDERS[:3]]), poly(BOULDERS[3], 1.) * bare)


def far(r):
    b = r['base'][..., 3] / 255.; c = r['far'][..., :3].astype(float); lu = c @ L; near = r['near'][..., 3] / 255.; m = b * (1 - near); foot = np.interp(X, *zip(*FOOT)) + 7 * noise((3, 9), 81); wall = ss(5, -5, Y - foot); rim = np.clip(Y - r['top'][None], 0, 400)
    fine = lu - g(lu, 2.2); up = g(lu, .9) - move(g(lu, .9), 3); grass = np.clip(r['zone']['meadow'] + r['zone']['dwarf'], 0, 1)
    # steep rock: lit upper edges of ledges, grassy shelves, the rim, a powder in the gullies
    ledge = ss(6, 20, up + 3 * noise((2, 5), 82)) * .62; shelf = g(grass, .8) * (.42 + .48 * ss(-8, 6, fine)) * ss(-1.4, .4, noise((3, 7), 88)); brow = ss(9, 2, rim + 2 * noise((1.5, 6), 83)) * .95; gul = ss(.7, 1.9, noise((40, 6), 84)) * ss(100, 70, g(lu, 2)) * .34; a = np.maximum.reduce([ledge, shelf, brow, gul]) * (.86 + .14 * ss(-1, 1, noise((2, 3), 85)))
    # gentle ground: cover that thins on stones and dwarf pine
    big = np.clip(g(lu, 3) - g(lu, 16), -18, 18); dw = r['zone']['dwarf']; wind = noise((5, 18), 86); rock = ss(6, 17, g(lu, .8) - g(lu, 7)) * (1 - grass) * ss(-.9, .9, noise((4, 9), 89) + .4); rock = g(rock, 1.0); peek = ss(1.5, 2.8, noise((1.6, 5.0), 87) + .7 * wind) * grass; cover = .97 - .34 * peek - .55 * rock; pine = .34 + .50 * ss(-3, 10, g(fine, .7)); cover = cover * (1 - dw) + pine * dw
    shade = .92 + .009 * big + .02 * wind + .004 * np.clip(g(fine, 1.2), -10, 10); A = merge((zero, one), a * wall * m, .90 + .006 * np.clip(big, -10, 10)); A = merge(A, cover * (1 - wall) * m, shade)
    # station
    st = r['arch'][..., 3] / 255.; A = A[0] * (1 - st), A[1]; P = lambda *q: [tuple(float(v) for v in R.at(*t)) for t in q]
    for n, (q, t) in enumerate(((P((160, 826), (510, 603), (640, 511), (745, 454), (912, 338)), 1.5), (P((918, 340), (1100, 436)), 1.5), (P((468, 214), (716, 185)), 1.5))): s = cap(q, t, 880 + n, .5); A = merge(A, s[0] * .95, s[1])
    return A


def front(r):
    c = r['near'][..., :3].astype(float); near = r['near'][..., 3] / 255.; lu = c @ L; stone = stones(r); moss = np.clip(poly([(0, 850), (60, 838), (240, 820), (560, 850), (640, 941), (0, 941)], 7) * near, 0, 1); pine = near * (1 - np.maximum(stone, moss))
    a, s = clumps(np.dstack([c, pine * 255]), -.25, 1.05, 3.4); f = ss(-.9, 1.2, noise((8, 14), 91)); A = merge((zero, one), a * (.62 + .26 * f), s); drift = ss(.75, 2.0, noise((6, 11), 92)) * ss(-2, 8, g(lu, 2) - g(lu, 14)) * pine; A = merge(A, drift * .55, .92 * one)
    form = np.clip(g(lu, 3) - g(lu, 14), -14, 14); tuft = ss(1.5, 3.4, .8 * noise((2.2, 1.6), 93) + .05 * (lu - g(lu, 2)) + .8 * noise((6, 12), 94)); A = merge(A, moss * (1 - g(ndi.minimum_filter(stone, 11), 2)) * (.96 - .5 * tuft), .93 + .008 * form + .02 * noise((5, 14), 95))
    top = np.zeros((H, W)); n1, n2 = 5 * noise((4, 9), 96) - .5 * form, 6 * noise((4, 12), 97)                                     # snow from the crown of each boulder and drift at its foot
    for i, p in enumerate(BOULDERS):
        k = poly(p, .6) > .5; d = g(np.where(k, Y - np.where(k, Y, 1e4).min(0)[None], 0), (0, 2)); db = g(np.where(k, np.where(k, Y, 0).max(0)[None] - Y, 0), (0, 4)) if i < 3 else 99; top = np.maximum(top, np.maximum(ss(34, 8, d + n1), ss(24, 7, db + n2)) * k)
    A = merge(A, g(top, .7) * ss(.1, .5, stone) * .95, .93 + .006 * form + .02 * noise((5, 14), 98)); A = merge(A, stone * (1 - top) * ss(4, 18, g(lu, 1) - g(lu, 6)) * .30, .88 * one)
    return A[0] * near * (1 - trunk(r)[..., 3] / 255.), A[1]


TYPES = {'stone': ((90, 160, 220), .55), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .50)}


def wet(r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.; z = r['zone']; near = r['near'][..., 3] / 255.; dry = R.station()[1]
    for k, q in [('stone', al), ('wood', r['arch'][..., 3] / 255.), ('grass', np.clip(z['meadow'] + z['dwarf'], 0, 1) * (1 - near)), ('grass', near), ('stone', stones(r))]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * (1 - np.minimum(4 * dry, 1)); a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-karkonosze')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True); r = R.build(); m = r['base'][..., 3]; sb, sf = paint(far(r)), paint(front(r)); sf[m == 0] = 0
    save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(r); save(w, o / 'wetness_mask.png'); S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.maximum_filter(m, (11, 5)); gw = R.station()[1]
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (gw > .5)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

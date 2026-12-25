#!/usr/bin/env python3
"""Zulawy SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py). No water in view, so there is no water_mask.

Back: fields, hedges, yard, mound, roofs of the farm, cap and ledges of the mill, top of the passage. Front: near meadow with stalks standing out of the snow. Snow keeps behind the bare trees.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import repair_zulawy_base_v2 as R
from export_town_surface import cap, merge, paint
from export_zulawy_light import build as light
from export_zulawy_plants import bare, save, zones
from repair_zulawy_base_v2 import H, L, W, X, Y, g, line, noise, poly, ss

one, zero = np.ones((H, W)), np.zeros((H, W))
HOUSE_ROOF, BARN_ROOF = [(131, 571), (371, 565), (453, 655), (219, 681)], [(416, 567), (598, 560), (664, 629), (470, 640)]
LEDGES = [([(998, 529), (1031, 529)], 3), ([(908, 441), (939, 440)], 3), ([(1073, 357), (1098, 360)], 3), ([(1000, 572), (1031, 572)], 2.5), ([(911, 482), (936, 481)], 2.5), ([(1081, 398), (1100, 398)], 2.5), ([(277, 722), (305, 720)], 2.5), ([(374, 712), (402, 710)], 2.5), ([(843, 257), (912, 268)], 3.5), ([(1108, 292), (1133, 295)], 3), ([(1003, 215), (1012, 215)], 3), ([(1281, 742), (1342, 777)], 5), ([(1080, 787), (1098, 786)], 4), ([(52, 648), (130, 572)], 3.0), ([(396, 583), (412, 566)], 2.5)]


def build(z, r):
    mn = r['occ']['main']; tf = z['free'] * (1 - mn); lf, lb = z['F'] @ L, z['B'] @ L; ar = r['arch'][..., 3] / 255.; A = (zero, one)
    furrow = np.clip(g(lf, (.6, 2)) - g(lf, (5, 9)), -12, 12); per = ss(700, 540, Y); b = .93 - .30 * ss(.6, 2.0, noise((1.0, 22), 90) - .05 * furrow) * (.5 + .5 * per) - .10 * np.clip(-furrow / 9, 0, 1); A = merge(A, (z['stub'] + z['green']) * b * tf, .885 + .0035 * furrow + .012 * noise((3, 60), 91)); A = merge(A, z['horizon'] * .42 * tf, .86 * one)
    wl = np.clip(g(lf, .6) - g(lf, 3), -14, 14); A = merge(A, z['wood'] * np.clip(.20 + .04 * wl, .04, .75) * tf, .84 * one)
    d = r['near_y']; e = Y - d; tur = r['near'][..., 3] / 255. * (1 - ar); fine = np.clip(g(lb, 1.1) - g(lb, 4), -14, 14); form = noise((6, 26), 92) * .5 + noise((16, 60), 93) * .5; tuft = ss(.9, 2.2, noise((2.4, 4), 94) * .8 + noise((9, 22), 95) * .7 - .05 * np.clip(fine, -9, 9)); slope = np.clip(np.exp(-((X - 940) / 330) ** 2) * ss(655, 700, Y) * ss(835, 780, Y) + .5 * ss(1240, 1330, X) * ss(660, 700, Y) * ss(840, 790, Y), 0, 1); blades = ss(11, 14, fine) * .16
    contact = np.clip(g(ar, 4) * 1.4, 0, 1); a = tur * (.95 - (.30 + .34 * slope) * tuft) * (1 - blades) * (1 - z['weed'] * .80) * (1 - .30 * contact); A = merge(A, a, .905 + .026 * form + .0035 * fine - .05 * slope - .06 * tuft - .05 * contact)
    la = r['arch'][..., :3].astype(float) @ L; tile = np.clip(g(la, .5) - g(la, (3, 5)), -16, 16)
    for p, sd, ax in ((HOUSE_ROOF, 41, .0), (BARN_ROOF, 42, .0)): m = poly(p) * ar; m = np.minimum(m, g(m, .8)); bare_ = ss(1.1, 2.3, noise((5, 11), sd) + .5 * noise((1.4, 3), sd + 3) + .9 * ss(.75, .15, g(m, 3))); A = merge(A, m * (.95 - .62 * bare_) * (1 - .05 * np.clip(-tile / 8, 0, 1)), .90 + .0035 * tile - .04 * bare_ + .008 * noise((4, 18), sd + 5))
    dome = poly(R.CAP) * ar * (Y < 296); face = np.exp(-((X - 1000) / 95) ** 2) * ss(300, 236, Y - .10 * np.abs(X - 1005)); k = np.clip(ss(-.4, 1.5, noise((3.4, 6), 51) + .06 * tile + 2.6 * face - .55), 0, 1); A = merge(A, dome * k * .93 * (1 - poly([(1072, 240), (1140, 240), (1140, 310), (1072, 310)])), .88 + .004 * tile)
    row = poly(R.MILL) * ar * (Y > 316) * (Y < 612); sh = ss(3.5, 9, np.clip(g(la, .6) - g(la, (3, .8)), -20, 20)) * ss(.7, 1.9, noise((2, 7), 52) + .5 * ss(500, 612, Y)); A = merge(A, row * sh * .62 * (1 - ss(.02, .1, g(z['glass'], 1))), .88 * one)
    A = merge(A, cap([(R.CX - 71 * np.cos(q), R.CY - 71 * np.sin(q)) for q in np.linspace(.55, np.pi - .55, 24)], 5.5, 61)[0], .93 * one)
    for i, (p, t) in enumerate(LEDGES): q, s = cap(p, t, 70 + i); A = merge(A, q * .96 * (1 - np.minimum(z['glass'] * 2, 1)), s)
    fr = np.minimum(ndi.maximum_filter(r['occ']['front'], (5, 3)), 1 - ar); near = ss(845, 935, Y); f2 = g(lb, .7) - g(lb, 5); stalk = np.maximum(ss(13, 28, f2), ss(16, 34, -f2)) * (.10 + .42 * near); tf2 = ss(.8, 2.2, noise((3, 7), 96) * .8 + noise((10, 26), 97) * .7); a = fr * (.96 - .30 * tf2) * (1 - stalk) * (1 - z['weed'] * .82); return A, (a, .905 + .026 * noise((7, 40), 98) + .003 * np.clip(f2, -9, 9) - .05 * tf2)


TYPES = {'grass': ((60, 170, 60), .40), 'soil': ((120, 80, 40), .60), 'wood': ((140, 100, 60), .50), 'brick': ((200, 80, 50), .55), 'roof_tile': ((170, 60, 90), .60)}


def wet(z, r):
    o, a = np.zeros((H, W, 3)), np.zeros((H, W)); al = r['base'][..., 3] / 255.; ar = r['arch'][..., 3] / 255.; bk = poly([(800, 613), (1200, 613), (1200, 700), (800, 700)]); hr, br = poly(HOUSE_ROOF), poly(BARN_ROOF)
    for k, q in [('wood', z['wood'] + z['horizon']), ('grass', z['green']), ('soil', z['stub']), ('grass', z['turf']), ('wood', r['mill'] * (1 - bk)), ('brick', r['mill'] * bk), ('wood', r['barn']), ('brick', r['house']), ('brick', r['portal']), ('roof_tile', ar * np.maximum(hr, br))]: q = np.clip(q, 0, 1); c, w = TYPES[k]; o[q > .5] = c; a = a * (1 - q) + w * q
    a *= al * (1 - z['glass']); a[a < .01] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['wood'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-zulawy')); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out; o.mkdir(parents=True, exist_ok=True)
    r = R.build(); tb = bare(r)[0]; z = zones(r, tb); z['glass'] = light()[0]; b, f = build(z, r); m = r['base']; sb, sf = paint(b), paint(f); up = g((m[..., 3] > 0) * 1., 0) * 1.
    lim = np.zeros((H, W), bool); lim[:-5] = m[5:, :, 3] > 100; lim |= m[..., 3] > 0; sb[~lim] = 0; sf[m[..., 3] == 0] = 0; save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(z, r); save(w, o / 'wetness_mask.png')
    S = np.maximum(sb[..., 3], sf[..., 3]); rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (z['glass'] > .5)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & ~lim).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

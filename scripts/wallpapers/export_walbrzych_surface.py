#!/usr/bin/env python3
"""Walbrzych, Ksiaz Castle SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, ground_winter, snow_cover_front. snow_cover_back: roofs, helmets, ledges, terraces and the far hills; snow_cover_front: boughs of the bare wood, spruces, crag.
There is no water and no paving in view, so wetness has no reflecting class.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_walbrzych_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import X, Y, clumps, merge, noise, paint, poly, rim
from export_walbrzych_plants import evergreen, spires

g = ndi.gaussian_filter; one = np.ones((H, W)); F = lambda *p: [R.at(*q) for q in p]
# string courses, sills and parapets in master coordinates, depth in px
LEDGES = [(F((408, 417.5), (809, 417.5)), 1.4), (F((878, 408.5), (1306, 408.5)), 1.5), (F((568, 557.5), (884, 555.5)), 2.6), (F((500, 556), (568, 556)), 1.8), (F((1310, 566), (1462, 566)), 2.0), (F((890, 283.5), (1032, 283.5)), 1.3), (F((812, 411), (876, 411)), 1.2), (F((965, 370), (1286, 373)), 1.1)]
LEDGES += [(F((x - 9, y), (x + 9, y)), 1.3) for x in (910.4, 943.8, 993.8, 1028.8, 1080, 1111.5, 1143.5, 1191.2, 1224.6, 1266.5) for y in (470, 520.5)]


def zones(rd, own, c, al):
    main, front, back = (own == 2) * al, (own == 3) * al, (own == 1) * al; d = g(c[..., 0] - c[..., 2], .7); tile = ss(42, 60, d) * ss(24, 40, g(c[..., 0] - c[..., 1], .7)) * (Y < 385.5) * main; tile = np.where((X > 872) & (Y > 380), 0, tile); tile = ndi.grey_closing(tile, (3, 3)) * main; grey = main * poly([(476, 326), (548, 318), (560, 330), (520, 350), (476, 350)])
    copper = ss(5, 14, g(c[..., 1] - c[..., 0], .8)) * main * (Y < 298); ev = evergreen(c, own); return dict(main=main, front=front, back=back, tile=np.maximum(tile, grey), copper=copper, ev=ev, tall=spires(c, ev, own), pink=main * (X > 872) * (Y > 384) * (Y < 545) * ss(30, 50, d))


def twigs(lu):
    """Snow on the light upper edges of bare boughs."""
    hat = g(lu - ndi.grey_opening(lu, (5, 5)), .5); up = np.clip(lu - np.roll(lu, 2, 0), 0, 40); return np.clip(.10 + .46 * ss(5, 26, hat) + .30 * ss(4, 24, up), 0, .72)


def back(rd, z, c):
    lu = c @ L; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); val = .93 + .005 * np.clip(hp, -20, 10) + .02 * wind; A = np.zeros((H, W)), one; glass = rd('windows_mask')[..., 3] / 255.
    A = merge(A, z['tile'] * np.clip(.96 - .16 * ss(1.0, 2.2, wind) - .30 * ss(-5, -20, hp), 0, 1), val - .07 * ss(0, 1, (X > 1190) * (Y < 384)))
    streak = noise((H, W), (8, 1.8), 9803); A = merge(A, z['copper'] * np.clip(.62 - .34 * ss(.1, 1.4, streak), 0, 1), val); m = z['main']; r = ndi.grey_opening(rim(np.maximum(m, z['front']), 2, 1), (1, 2)) * (Y < 515); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * m * .92, .97 * one); lip = ndi.grey_dilation(m, (5, 1))
    for n, (p, t) in enumerate(LEDGES): a, s = ledge([(float(x), float(y)) for x, y in p], t, .5, 9800 + n); A = merge(A, a * lip * .95, s)
    ivy = np.dstack([c, evergreen(c, np.where(m > .5, 2, 0), -9) * m * (1 - z['pink']) * (X > 404) * (1 - (X > 612) * (X < 866) * (Y > 528)) * 255]); a, s = clumps(ivy, -.25, .85, 2.4); A = merge(A, a * .8 * (Y > 440), s)
    bush = g(poly([(424, 470), (548, 470), (548, 560), (424, 560)]), 3) * m * ss(118, 92, g(lu, 1.5)) * ss(-14, -4, g(c[..., 0] - c[..., 2], 1.5) - 26); A = merge(A, twigs(lu) * bush, .95 * one)
    up = ss(-1, 9, hp); air = ss(545, 440, Y); A = merge(A, z['back'] * (twigs(lu) * (1 - air) + (.24 + .36 * up) * air) * (1 - .3 * z['ev']), .92 + .02 * wind); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - (z['front'] > .5)), A[1]


def front(rd, z, c):
    lu = c @ L; f = z['front']; drift = noise((H, W), (9, 16), 9905); depth = ss(540, 900, Y); wood = f * (1 - z['ev']); A = np.zeros((H, W)), one
    up = np.clip(lu - np.roll(lu, 2, 0), 0, 40); twig = twigs(lu) * (1 - .12 * ss(.6, 1.8, drift)); A = merge(A, wood * twig, .95 * one); floor = ss(74, 52, g(lu, 2.2)) * ss(-.6, .9, noise((H, W), (3, 5), 9907)); A = merge(A, wood * floor * .22 * (1 - .5 * depth), .82 * one)
    a, s = clumps(np.dstack([c, np.maximum(z['tall'], z['ev'] * f) * f * 255]), -.35, .85, 3.); A = merge(A, a * .92, s); crag = f * (X > 1250) * (X < 1330) * (Y > 575) * (Y < 655) * ss(74, 100, g(lu, 2.5)); A = merge(A, crag * np.clip(ss(2, 20, up) + .15, 0, 1) * .9, .95 * one); return A[0] * f, A[1]


TYPES = {'stone': ((90, 160, 220), .55), 'plaster': ((220, 205, 150), .50), 'roof_tile': ((190, 70, 50), .75), 'metal': ((90, 90, 110), .70), 'grass': ((60, 170, 60), .40), 'wood': ((140, 100, 60), .55)}


def wet(rd, z, al):
    dry = rd('windows_mask')[..., 3] / 255.; o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('wood', z['back']), ('stone', z['main']), ('plaster', z['pink']), ('roof_tile', z['tile']), ('metal', z['copper']), ('wood', z['front']), ('grass', z['ev'] * (z['main'] + z['front'])), ('stone', z['front'] * (X > 1250) * (X < 1330) * (Y > 575) * (Y < 655) * (1 - z['ev']))]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['stone'][0]; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/walbrzych-ksiaz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    m, own, _ = R.build(); c = m[..., :3].astype(float); al = m[..., 3] / 255.; z = zones(rd, own, c, al); sb, sf = paint(back(rd, z, c)), paint(front(rd, z, c)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, z, al); save(w, o / 'wetness_mask.png'); gw = rd('windows_mask')[..., 3]; up = ndi.maximum_filter(m[..., 3], (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (gw > 127)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (m[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

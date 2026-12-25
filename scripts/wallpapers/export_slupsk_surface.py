#!/usr/bin/env python3
"""Slupsk New Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
Snow lies on tiled roofs, gable steps, pinnacles, ledges, sills, portal, candelabra, boughs, turf and paving. Walls, panes and lamp glass stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_slupsk_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(735., 1.6, 1500.); g = ndi.gaussian_filter; one = np.ones((H, W)); C = 1092
LEDGES = [([(837, 416), (919, 416)], 2.6), ([(808, 436), (840, 436)], 1.6), ([(916, 436), (948, 436)], 1.6), ([(849, 639), (907, 639)], 2.), ([(556, 669), (806, 669)], 2.8), ([(832, 559), (925, 559)], 2.), ([(828, 211), (928, 211)], 2.), ([(876, 652), (829, 721)], 2.), ([(880, 652), (927, 721)], 2.), ([(553, 489), (806, 489)], 2.), ([(824, 803), (932, 803)], 1.8)]
LEDGES += [([(487 + q - 17, 594), (487 + q + 17, 594)], 2.6) for q in (-42, 0, 42)] + [([(C + a, 575), (C + b, 575)], 3.) for a, b in ((-127, -87), (-81, -47), (-37, 37), (47, 81), (87, 127))]
LEDGES += [([(c + q * 11.5 - 9, u - 1), (c + q * 11.5 + 9, u - 1)], 1.6) for c in (599, 683, 767) for u in (588, 666) for q in (-1, 1)] + [([(487 + q - 14, 666), (487 + q + 14, 666)], 1.6) for q in (-34, 34)] + [([(487 + q - 18, 756), (487 + q + 18, 756)], 1.7) for q in (-34, 34)]
LEDGES += [([(C + q - 21, 667), (C + q + 21, 667)], 1.8) for q in (-90, 0, 90)] + [([(C + q - 26, 762), (C + q + 26, 762)], 1.8) for q in (-90, 0, 90)]


def back(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind; q = np.clip(.95 - .20 * ss(.9, 2.2, wind) - .20 * ss(-6, -20, hp), 0, 1)
    dorm = np.clip(ndi.uniform_filter((lu < 72) * 1., 3), 0, 1) * (Y > 455) * (Y < 490); A = merge(A, np.clip(ex['tile'], 0, 1) * om * q * (1 - .8 * dorm), val); r, gg, b = (g(base[..., i], 2) for i in range(3)); top = np.where(ob > .5, Y, 9999).min(0)[None]
    roofs = ob * (Y < np.interp(X, [0, 121, 122, 279, 280, 420, 1243, 1244, 1539, 1540, 1671], [656, 656, 650, 650, 658, 658, 658, 547, 547, 656, 656])) * (r - b > 12) * (r - gg > 6); roofs = g(ndi.binary_closing(roofs > .5, iterations=2) * 1., .5) * ob; A = merge(A, roofs * q, val)
    roofline = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 600); A = merge(A, np.clip(1.25 * g(roofline, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(1.3 * g(rim(ob, 2), .5), 0, 1) * ob * (Y < 670) * .92, .95 * one); lip = ndi.grey_dilation(om, (5, 1))
    for n, (p, t) in enumerate(LEDGES): a, s = ledge(p, t, .6, 9800 + n); A = merge(A, a * lip * .95, s)
    clock = np.hypot(X - 878, Y - 383) < 26; return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - np.minimum(4 * rd('lamps_mask')[..., 3] / 255., 1)) * (1 - of) * (1 - clock), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; hp = lu - g(lu, (1.6, 5)); depth = ss(815, 900, Y); rel = G.relief(9850, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one; lp = np.clip(ex['lamp'], 0, 1)
    st = of * (1 - np.clip(1.2 * lp, 0, 1)); turf = ex['bed']; walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(-10, 902), (400, 892), (860, 898), (1300, 894), (1690, 904)], .5, .85), ([(878, 812), (872, 850), (840, 900), (800, 945)], .5, .85), ([(560, 822), (760, 824), (1000, 823), (1240, 822)], .3, .6))]) * (1 - turf)
    prints = ss(-.2, 1., G.field(.55, 9853) + .5 * G.field(1.2, 9854)); thin = ss(.7, 2.0, G.field(4., 9855) + .7 * G.field(1.4, 9856)); joint = ss(-3, -13, hp) * depth * (1 - turf); cover = .97 - walk * (.18 + .42 * prints) - thin * (.16 + .26 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) * (1 - turf) - .03 * thin)
    kerb = np.clip(ex['kerb'] - g(ex['bed'], .4), 0, 1); edge = ss(.3, .8, np.roll(kerb, -1, 0) - np.roll(kerb, 2, 0)) * 0 + np.clip(np.roll(ex['kerb'], 2, 0) - ex['kerb'], 0, 1); A = A[0] * (1 - .55 * edge), A[1]
    tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255.), A[1]); A = merge(A, boughs(tw, 9851)[0] * .85, .95 * one); n = 0
    for x, f, h in R.LAMPS:
        for gx, gy in R.globes(x, f, h): n += 1; a, s = ledge([(gx - 5, gy - 7), (gx, gy - 11.5), (gx + 5, gy - 7)], 2.2, .5, 9860 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
        for w, y in ((7, f - 14), (4.4, f - 50)): n += 1; a, s = ledge([(x - w, y), (x + w, y)], 1.8, .5, 9860 + n); A = merge(A, a * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'brick': ((170, 90, 60), .60), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'stone': ((150, 150, 150), .65), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; o, a = np.zeros((H, W, 3)), np.zeros((H, W)); panel = om * ((base[..., :3] @ L) > 150) * (X > 560) * (X < 806) * (Y > 524) * (Y < 669)
    for k, m in [('plaster', ob), ('roof_tile', ob * (Y < np.interp(X, [0, 121, 122, 279, 280, 420, 1243, 1244, 1539, 1540, 1671], [656, 656, 650, 650, 658, 658, 658, 547, 547, 656, 656]))), ('brick', om), ('roof_tile', ex['tile'] * om), ('plaster', np.maximum(ex['stone'] * om, panel)), ('metal', ex['metal'] * om), ('stone', om * (Y > 803) * (ex['stone'] > .5)), ('paving', of), ('stone', ex['kerb'] * of), ('grass', ex['bed'] * of), ('metal', ex['lamp'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/slupsk-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))

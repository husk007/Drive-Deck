#!/usr/bin/env python3
"""Szczecin Waly Chrobrego LIGHT: glazing of the museum, globes and lantern bands of the two light towers, floodlit museum front and tower,
lit pavilions, fountain niche lit from its basin, two niche figures, light on terraces, stairs and square, soft glow. Registered to BASE V2.

The city guide names what is lit at night (front, windows, balcony with the large window, tower, fountain, street lamps shaped like lighthouses);
strengths, colours and beam positions are the project's own.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_szczecin_base_v2 as R

L = np.array([.299, .587, .114]); H, W = R.H, R.W
Y, X = np.mgrid[0:H, 0:W] + .5
AX = R.AX
ARCH = [(774, 487), (774, 455), (776, 441), (782, 428), (795, 415), (807, 408), (822, 403), (837, 402), (852, 403), (867, 408), (878, 415), (890, 428), (898, 441), (900, 455), (900, 487)]
# museum glazing: id, x0, y0, x1, y1, evening level (0 = dark)
WIN = [('lantern_1', 808, 181, 820.5, 200.5, .60), ('lantern_2', 828.5, 181, 844.5, 200.5, .60), ('lantern_3', 852, 181, 865.5, 200.5, .60),
       ('tower_1', 756.5, 286, 781.5, 345.5, .72), ('tower_2', 790.5, 286, 815.5, 345.5, .78), ('tower_3', 824, 286, 849.5, 333, .78), ('tower_4', 858, 286, 883.5, 345.5, .78), ('tower_5', 892, 286, 917.5, 345.5, .72),
       ('door_1', 780, 514, 809.5, 531, .92), ('door_2', 821.5, 514, 851.5, 531, .92), ('door_3', 863, 514, 896, 531, .92),
       ('end_left', 398.5, 509, 426, 556, .74), ('left_1', 519, 513, 547, 556, 0), ('left_2', 573.5, 513, 602, 552, .76), ('left_3', 628.5, 513, 656, 542, .70), ('left_4', 682.5, 513, 709, 536, 0),
       ('right_1', 966, 513, 992, 537, .74), ('right_2', 1018, 513, 1046, 542, 0), ('right_3', 1072.5, 513, 1101, 549, .70), ('right_4', 1127, 513, 1155, 557, .78), ('end_right', 1245, 509, 1272, 557, 0)]
GLOBES = [(cx + dx, y, 4.0) for cx in R.TOWERS for dx, y in ((-41.4, 256.4), (-33, 260.6), (-12, 259.4), (12, 259.4), (33, 260.6), (41.4, 256.4))]
NICHES = (557.5, 2 * AX - 557.5)
BASIN = [(652.5, 824), (652.5, 797)] + R.BACK + [(2 * AX - x, y) for x, y in R.BACK[::-1]] + [(2 * AX - 652.5, 797), (2 * AX - 652.5, 824)]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rise(foot, d, lo, hi): return lo + (hi - lo) * np.exp(-np.clip(foot - Y, 0, None) / d)


def windows(c, back):
    """Glass is the blue part of the measured frames; stone and wooden bars are warm, so they stay out. The shadow beside each bar belongs to the glass, lead bars only thin the mask."""
    cool = ndi.gaussian_filter(c[..., 2] - c[..., 0], .5); lu = c @ L; dark = ss(66, 46, lu) * ss(-34, -18, cool); glass = np.maximum(ss(-16, -2, cool), dark) * back * (.72 + .28 * ss(34, 72, ndi.gaussian_filter(lu, .6))); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, a, level, (x0, y0, x1, y1) in [('great_arch', R.polys([ARCH]), .95, (774, 402, 900, 487))] + [(n, R.polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]), v, (x0, y0, x1, y1)) for n, x0, y0, x1, y1, v in WIN]:
        t = np.clip((Y - y0) / (y1 - y0), 0, 1); own = a * glass * (.84 + .16 * np.exp(-((t - .3) / .35) ** 2)); m = np.maximum(m, own); lit = np.maximum(lit, own * level); per[n] = dict(level=level, bbox_xyxy=[int(x0) - 1, int(y0) - 1, int(x1) + 2, int(y1) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def lamps(c, main):
    g = [np.clip(r + .5 - np.hypot(X - x, Y - y), 0, 1) * main for x, y, r in GLOBES]; band = np.zeros((H, W)); cool = c[..., 2] - c[..., 0]
    for cx in R.TOWERS: band = np.maximum(band, (abs(X - cx) < 26.5) * (Y > 188) * (Y < 207) * ss(-12, 2, ndi.gaussian_filter(cool, .4)) * main)
    return g, band


def pavilion(c, main):
    """Dark halls behind the columns: shade inside the measured openings, not the shadows between the balusters."""
    lu = ndi.gaussian_filter(c @ L, .5); zone = R.polys([[(-1, 503), (25, 505), (25, 552), (-1, 550)], [(66, 497), (69, 488), (76, 480), (85, 477), (92, 478), (100, 484), (104, 493), (106, 504), (106, 556), (68, 555)], [(38, 500), (45, 500), (45, 554), (38, 554)], [(118, 495), (124, 495), (124, 558), (118, 558)],
                      [(158, 500), (330, 505), (335, 520), (335, 586), (300, 580), (262, 572), (158, 565)], [(1337, 520), (1342, 508), (1512, 501), (1512, 564), (1410, 572), (1370, 582), (1337, 586)], [(1562, 505), (1566, 494), (1572, 484), (1582, 479), (1592, 479), (1599, 490), (1601, 503), (1601, 558), (1562, 559)], [(1546, 495), (1552, 495), (1552, 560), (1546, 560)], [(1624, 497), (1630, 497), (1630, 556), (1624, 556)], [(1641, 508), (1673, 506), (1673, 553), (1641, 555)]])
    return ndi.grey_dilation(zone, (5, 5)) * ss(104, 66, lu) * main


def museum(c, back):
    lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.6); stone = ss(8, 24, rb); wing = (X < 704) | (X > 970); tower = (Y < 346) & (X > 715) & (X < 958) & (Y < 318 + .60 * np.abs(X - 836.5))
    ph = np.where(X < AX, X - 559.5, X - 1057.5); e = rise(592, 80, .26, .74) * np.where(wing, 1 + .10 * np.cos(2 * np.pi * ph / 54.8) * ss(430, 560, Y), 1); e = np.where(~wing, rise(532, 85, .36, .72), e)
    ped = 318 + np.abs(X - 836.5) * .60; e = np.where((~wing) & (Y < 400) & (Y > ped), .44 + .16 * np.exp(-np.clip(402 - Y, 0, None) / 30), e); e = np.where(tower & (Y > 268), rise(346, 40, .32, .66), e)
    roof = np.where(tower, np.where(Y > 203, .12 + .26 * np.exp(-np.clip(266 - Y, 0, None) / 34), .18 + .22 * np.exp(-np.clip(203 - Y, 0, None) / 16)), .08 + .12 * np.exp(-np.clip(418 - Y, 0, None) / 12)); e = np.where(Y < 268, roof, np.where(Y > 432, e, e * stone + roof * (1 - stone)))
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.1, axis=0, order=1); return np.clip(e * np.clip(1 + .022 * v, .76, 1.18), 0, .92) * back


def towers(main):
    e = np.zeros((H, W))
    for cx in R.TOWERS:
        u = np.clip((X - cx) / 35, -1, 1); on = (abs(X - cx) < 46) & (Y < 520); rnd = .50 + .50 * np.sqrt(1 - u ** 2)
        v = np.where(Y > 249, .30 + .52 * np.exp(-np.clip(Y - 262, 0, None) / 46) + .34 * np.exp(-np.clip(512 - Y, 0, None) / 52), np.where(Y > 205, .26 + .34 * np.exp(-np.clip(249 - Y, 0, None) / 13), .10 + .40 * np.exp(-np.clip(188 - Y, 0, None) / 7) * (Y > 170))); e = np.where(on, np.maximum(e, v * rnd), e)
    return e * main


def terrace(c, main, hall, niche):
    """Weak even light on masonry, pools under the light towers, warm spill from the halls, uplights in the two figure niches."""
    e = .17 + 0 * X
    for cx in R.TOWERS: e = e + .30 / (1 + ((X - cx) / 105) ** 2 + ((Y - 560) / 100) ** 2) ** 1.2 + .16 / (1 + ((X - cx) / 260) ** 2 + ((Y - 760) / 130) ** 2) ** 1.2
    side = (X < 345) | (X > 1327); e = np.where(side, e + (.20 + .16 * ss(455, 500, Y)) * ss(590, 520, Y), e); g = ndi.gaussian_filter; roofc = g(ndi.grey_closing(ss(14, 2, g(c[..., 0] - c[..., 2], 1.6)) * side * (Y < 482), (9, 21)), 1.); e = e * (1 - .72 * roofc)
    e = e + .55 * np.clip(g(hall, 9), 0, 1) * (Y < 600) + .62 * np.clip(g(niche, 20), 0, .5) * (Y > 625); spot = 0
    for cx in NICHES: inside = R.polys([[(cx - 14.6, 746), (cx - 14.6, 691), (cx - 11, 681), (cx, 676.4), (cx + 11, 681), (cx + 14.6, 691), (cx + 14.6, 746)]]); spot = np.maximum(spot, inside * rise(746, 44, .46, .76)); e = e + .20 * np.exp(-((X - cx) / 26) ** 2 - ((Y - 700) / 46) ** 2)
    return np.clip(e, 0, .8) * main, spot * main


def fountain(c, main, water):
    """Lamps under the water line: brightest low on the back wall, a clearer patch in the middle, water catches the wall."""
    n = R.polys([BASIN]) * main * (1 - water); beams = .86 + .14 * np.cos(2 * np.pi * (X - AX) / 62.); e = np.clip(rise(824, 66, .34, .94) * beams * (1 - .22 * ((X - AX) / 188) ** 2), 0, .94); rim = main * (Y > 828) * (Y < 868) * (X > 588) * (X < 1092) * .24; return n, n * e, rim


def square(front):
    p = .34 * np.exp(-((X - AX) / (250 + 1.2 * (Y - 860))) ** 2) * np.exp(-np.clip(Y - 866, 0, None) / 30)
    for cx in R.TOWERS: p = p + .24 / (1 + ((X - cx) / 190) ** 2 + ((Y - 884) / 34) ** 2) ** 1.2
    return (1 - np.exp(-1.2 * (p + .07))) * front


def build(base, pl):
    c = base[..., :3]; back, main, front = (pl[k] for k in ('back', 'main', 'front')); w, lit, per = windows(c, back); globes, band = lamps(c, main); gl = np.maximum.reduce(globes); l = np.maximum(gl, band * .9); water = R.water_cover() * main
    hall = pavilion(c, main); niche, nf, rim = fountain(c, main, water); tr, spot = terrace(c, main, hall, niche); tw = towers(main); tr = np.where((Y < 520) & (tw > 0), 0, tr); m = museum(c, back); near = np.clip(ndi.gaussian_filter(lit, 5) * .5, 0, .4) * back
    depth = np.clip((Y - 478) / 90, 0, 1); hallc = c * [2.1, 1.62, 1.05] + (np.array([66, 43, 20]) * (1 - .5 * depth)[..., None]); warm = [1.24, 1.06, .78]
    unlit = (w * (lit < .02) * .62)
    parts = [(unlit, (c @ L)[..., None] * [.40, .42, .47]), (m * (1 - w * (lit < .02)), c * warm + [5, 2, 0]), (near, c * [1.3, 1.02, .66] + [8, 4, 0]), (tw, c * [1.36, 1.14, .82] + [6, 3, 0]), (nf, c * [1.30, 1.17, .92] + [6, 5, 2]), (np.maximum(spot, 0), c * [1.42, 1.22, .90] + [8, 5, 0]), (hall * .80, hallc), (rim, c * [1.25, 1.1, .85]), (tr, c * [1.24, 1.02, .70] + [6, 3, 0]), (square(front), c * [1.22, 1.02, .74] + [6, 3, 0])]
    tot, acc = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: acc += col * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = acc / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94)
    # the thin sheet of water repeats the lit wall and shines above its own lamps
    i = np.clip(np.round(2 * R.WATER_Y - Y - .5).astype(int), 0, H - 1); xs = np.clip((X + 1.2 * np.sin(X * .33 + Y * 2.1)).astype(int), 0, W - 1); ref = rgb[i, xs] * [.90, .98, 1.]; rip = 1 + .12 * np.sin(X * .21 + 3 * np.sin(Y * 1.7)); rgb = rgb * (1 - water[..., None]) + ref * rip[..., None] * water[..., None]; a = a * (1 - water) + .74 * water
    a = a * (1 - l) * (1 - .92 * w * (lit > .02)) * base[..., 3] / 255.; a[a < .012] = 0; g = ndi.gaussian_filter
    lp = 1.0 * g(gl, 2.4) + 1.9 * g(gl, 6.5) + 4.6 * g(gl, 19) + .5 * g(band, 4) + .7 * g(band, 14); wn = .12 * g(lit, 3) + .06 * g(lit, 13); fl = .045 * g(m, 10) + .05 * g(m, 40); nw = .09 * g(nf + spot, 9) + .08 * g(nf, 34) + .10 * g(hall, 8)
    ga = 1 - (1 - .74 * (1 - np.exp(-lp / .74))) * (1 - wn) * (1 - fl) * (1 - nw); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fl + nw, 1e-6)[..., None]
    return w, l, globes, band, per, np.dstack([rgb.clip(0, 255), a * 255]), np.dstack([(lp[..., None] * [255, 210, 142] + wn[..., None] * [255, 206, 140] + fl[..., None] * [255, 226, 180] + nw[..., None] * [255, 216, 156]) / s, ga * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    w, l, gs, band, per, sf, gl = build(rd('base_reference'), {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    lm = {f'{"left" if i < 6 else "right"}_globe_{i % 6 + 1}': dict(center_xy=[x, y], mask_pixels=int((z > .5).sum())) for i, ((x, y, _), z) in enumerate(zip(GLOBES, gs))} | {f'{n}_lantern_band': dict(center_xy=[cx, 197.5], mask_pixels=int(((band > .5) & (abs(X - cx) < 40)).sum())) for n, cx in zip(('left', 'right'), R.TOWERS)}
    print(json.dumps({'windows': per, 'lamps': lm, 'surface_alpha_max': int(sf[..., 3].max())}))

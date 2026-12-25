#!/usr/bin/env python3
"""Radom town hall LIGHT: panes without bars, glass of three street lamps, warm floodlight on the hall and tower, lit clock, pools of light on the square, soft glow. Registered to BASE V2.

The arrangement is the project's own: no openable night photo of the hall was found.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_radom_base_v2 as R

FOOT = np.interp(X, *R.FOOT)
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arch(x, hw, top, foot, ry): return [(x - hw, foot)] + [(x - hw * np.cos(t), top + ry * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 30)] + [(x + hw, foot)]


# outline, group; the frame mask of BASE takes the joinery out
WIN = [(arch(x, hw - 2.2, top + 2.2, foot - 2.6, ry - 2), 'upper' if top < 520 else 'lower' if hw > 20 else 'wing') for x, hw, top, foot, ry in R.FRAMES]
WIN += [(arch(1060.5, 26.5, 664, 688.5, 24.5), 'door')] + [(box(x - 3.4, 407, x + 4.2, 436), 'slit') for x in R.SLITS] + [(box(14, 547, 40, 611), 'tenement'), (box(13, 689, 40, 756), 'tenement'), (box(1658, 588, 1672, 641), 'tenement'), (box(1658, 708, 1672, 764), 'tenement')]
LEVEL = dict(upper=(.55, .60), lower=(.40, .54), wing=(.5, .55), door=(1, .86), slit=(0, 0), tenement=(.6, .50))
level = lambda i, g: 0 if ((i * 7919 + 29) % 101) / 101 >= LEVEL[g][0] else round(LEVEL[g][1] + .20 * ((i * 7919 + 5) % 97) / 97, 2)


def windows(c, frames, front):
    warm = ndi.gaussian_filter(c[..., 0] / np.maximum(c[..., 1], 1), .3); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for i, (p, k) in enumerate(WIN):
        a = area(p) * (1 - front); a = a * (ss(1.40, 1.20, warm) if k in ('door', 'tenement') else 1 if k == 'slit' else 1 - np.clip(1.5 * frames, 0, 1)); v = level(i, k); m = np.maximum(m, a); lit = np.maximum(lit, a * v); x, y = [q[0] for q in p], [q[1] for q in p]; per[f'{k}_{i + 1}'] = dict(level=v, bbox_xyxy=[max(int(min(x)) - 1, 0), int(min(y)) - 1, min(int(max(x)) + 2, W), int(max(y)) + 2], mask_pixels=int((a > .5).sum()))
    return m, lit, per


def build(base, pl, frames):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; w, lit, per = windows(c, frames, pl['front']); lm = [area(R.glass(i)) * pl['front'] * ss(120, 165, lu) for i in range(3)]; l = np.maximum.reduce(lm)
    main, front = pl['main'], pl['front']; h = np.clip(FOOT - Y, 0, None); hall = main * (X > 88); tower = hall * (((X > 392) & (X < 552) & (Y < 392)) | ((X >= 552) & (X < 577) & (Y < 351)))
    beams = np.maximum.reduce([np.exp(-((X - x) / (17 + .11 * h)) ** 2) for x in (98, 196, 296, 400, 550, 677, 776, 893, 1010, 1110, 1222, 1333, 1424, 1513, 1612)])                           # uplights between the windows
    e = hall * (1 - (tower > 0)) * (.24 + .30 * np.exp(-(h / 210) ** 1.5) + .34 * beams * np.exp(-(h / 240) ** 1.3) + .16 * np.exp(-((h - 432) / 40) ** 2))
    side = np.where(X < 552, 1, .45); e = e + tower * side * (.44 + .20 * np.exp(-((Y - 350) / 90) ** 2) + .16 * np.exp(-((Y - 165) / 60) ** 2)); clock = area(box(449.5, 280, 499.5, 328)) * main; e = np.maximum(e, .84 * clock); lamps = [(x, f - R.LAMP_H + 23) for x, f in R.LAMPS]
    wall = sum(.34 * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / 78 ** 2) for x, y in lamps) * main; e = 1 - (1 - e) * (1 - wall); e = e + main * (X <= 88) * (.12 + .16 * np.exp(-(h / 90) ** 1.5)); v = ndi.gaussian_filter1d(g(lu, .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .02 * v, .78, 1.18), 0, .90)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); wl = warm([1.16, 1.0, .70], [10, 6, 0]); wl[..., 1] = np.minimum(wl[..., 1], .87 * wl[..., 0]); ck = warm([1.06, 1.0, .84], [8, 6, 2]); wl = wl * (1 - clock[..., None]) + ck * clock[..., None]
    d = np.clip(Y - FOOT, 0, None); post = front * ((lu < 100) & (Y < 838)) * np.maximum.reduce([(abs(X - x) < 12) * 1. for x, _ in lamps]); pool = sum(np.exp(-(((X - x) / 118) ** 2 + ((Y - y) / 34) ** 2)) for x, y in R.LAMPS); gr = front * (1 - post) * (1 - np.exp(-(.62 * pool + .30 * np.exp(-d / 40) + .07))) + post * .30 * ss(840, 700, Y) * (1 - ss(0, 1, l))
    parts = [(f, wl), (pl['back'] * .16, warm([1.1, 1.0, .74], [6, 4, 2])), (gr, warm([1.26, 1.05, .70], [12, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); lg = sum(.50 * np.exp(-np.hypot(X - x, Y - y) / 11) + .17 * np.exp(-np.hypot(X - x, Y - y) / 42) for x, y in lamps); fh = .05 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 210, 150] + lg[..., None] * [255, 214, 150]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/radom-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; fr = R.build()[2]['frames'].astype(float); w, l, lm, per, sf, gl = build(rd('base_reference'), pl, fr); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'lamp_{i + 1}': dict(center_xy=[R.LAMPS[i][0], R.LAMPS[i][1] - R.LAMP_H + 23], mask_pixels=int((m > .5).sum())) for i, m in enumerate(lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))

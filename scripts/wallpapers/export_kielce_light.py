#!/usr/bin/env python3
"""Kielce palace LIGHT: panes without bars inside measured window outlines, warm floodlight on the facade and both front towers, lit loggia and arcades, light on the paving, soft glow. Registered to BASE V2.

The arrangement is the project's own (no openable night photo of the courtyard was found). No lamp stands in the frame, so there is no lamps_mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_kielce_base_v2 as R

D = R.DY
arch = lambda x0, x1, top, foot: [(x, y + D) for x, y in R.opening(x0, x1, top, foot)]
LOGGIA = [(a[0], a[1], a[2], 818) for a in R.ARCHES]
WING_L = [(-60, 1, 684, 834), (28, 91, 689.5, 829), (132, 187, 695, 824)]
WING_R = [(1405.5, 1428.5, 681, 834), (1438.5, 1470.5, 666, 840), (1484, 1524, 645, 850), (1543, 1599, 621, 862), (1623.5, 1690, 583, 878)]
ARCHES = [arch(*a) for a in LOGGIA + WING_L + WING_R]
# glass with its bars: x0, y0, x1, y1 on the untouched master; group
WIN = [(cx - (11.8 if k[0] in 'Ll' else 12.8), (599, 728, 588, 727)['LlRr'.index(k[0])], cx + (11.8 if k[0] in 'Ll' else 12.8), (650, 778, 644.5, 778.5)['LlRr'.index(k[0])], 'main') for k, cx in R.NEW]
WIN += [(686, 567, 734, 643, 'hall'), (791, 564.5, 842.5, 641.5, 'hall'), (900, 561.5, 950, 640, 'hall'), (713.5, 733, 739, 781, 'loggia'), (920, 733, 949, 780, 'loggia'),
        (262.5, 590, 288, 637.5, 'tower'), (347.5, 595, 362, 641.5, 'tower'), (262.5, 724, 288, 772, 'tower'), (348.5, 725, 362.5, 773.5, 'tower'), (264, 465, 287.5, 500, 'tower'), (346, 472, 357.5, 508, 'tower'),
        (1326, 568, 1357, 622, 'tower'), (1251, 575, 1264.5, 629.5, 'tower'), (1326, 721, 1357, 776.5, 'tower'), (1251, 723, 1264.5, 777.5, 'tower'), (1327, 417, 1355.5, 458.5, 'tower'), (1253.5, 428, 1266, 471, 'tower'), (1415, 421, 1422, 464, 'tower'),
        (38.5, 731.5, 62.5, 790, 'wing'), (143.5, 737, 165, 790, 'wing'), (641, 454, 667, 493, 'dormer'), (803.5, 448, 832.5, 489, 'dormer'), (968, 442, 997.5, 483, 'dormer')]
LEVEL = dict(main=(.44, .56), hall=(1, .80), loggia=(1, .74), tower=(.45, .55), wing=(1, .62), dormer=(0, 0))
level = lambda i, g: 0 if ((i * 7919 + 13) % 101) / 101 >= LEVEL[g][0] else round(LEVEL[g][1] + .20 * ((i * 7919 + 5) % 97) / 97, 2)


def windows(c):
    """Bars and frames are orange wood; glass is neutral, bluish or near black. Thin muntins stay as weaker lines."""
    g = ndi.gaussian_filter(c[..., 0] - c[..., 2], .35); lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for i, (x0, y0, x1, y1, k) in enumerate(WIN):
        a = area([(x0, y0 + D), (x1, y0 + D), (x1, y1 + D), (x0, y1 + D)]) * (ss(28, 14, g) if k in ('loggia', 'wing') else ss(44, 24, g)) * (1 - .45 * ss(-6, -20, lu - ndi.median_filter(lu, 9))); v = level(i, k); m = np.maximum(m, a); lit = np.maximum(lit, a * v); per[f'{k}_{i + 1}'] = dict(level=v, bbox_xyxy=[int(x0) - 1, int(y0) + D - 1, int(x1) + 2, int(y1) + D + 2], mask_pixels=int((a > .5).sum()))
    return m, lit, per


def build(base, pl):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; w, lit, per = windows(c); foot = np.interp(X, R.FOOT[0], np.array(R.FOOT[1]) + D); main = pl['main']; inner = np.maximum.reduce([area(p) for p in ARCHES]) * main
    copper = g(ss(3, 12, c[..., 1] - c[..., 0]), .6) * main; h = np.clip(foot - Y, 0, None); y = Y - D
    lt, rt = (X > 192) & (X < 390), (X > 1220) & (X < 1452); tower = main * (lt & (y > 150) | rt & (y > 0) & ((X < 1392) | (y < 655 - .85 * (X - 1392)))); centre = main * (X >= 390) * (X <= 1220); wing = main * (1 - np.clip(tower + centre, 0, 1))
    beam = lambda n, x0, x1: 1 + .13 * np.cos((X - x0) / (x1 - x0) * n * 2 * np.pi) * ss(260, 40, h)
    e = centre * (.20 + .42 * np.exp(-(h / 170) ** 1.5)) * beam(7, 390, 1220)
    side = np.where(lt, np.interp(X, [199, 222, 223, 325, 326, 388], [.62, .70, 1, 1, .74, .60]), np.interp(X, [1222, 1286, 1287, 1402, 1403, 1450], [.62, .76, 1, 1, .72, .58])); e = e + tower * (.34 + .38 * np.exp(-(h / 190) ** 1.6) + .16 * np.exp(-(h - 330) ** 2 / 90 ** 2)) * side
    e = e + wing * (.26 + .26 * np.exp(-(h / 110) ** 1.4)); lant = tower * (y < np.where(lt, 372, 299)); e = np.where(lant > 0, .56, e); e = e * (1 - copper * np.where(lant > 0, .15, np.where(tower > 0, .45, .80)))
    e *= 1 - .92 * inner; v = ndi.gaussian_filter1d(g(lu, .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .02 * v, .78, 1.18), 0, .92); far = pl['back'] * .26
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b)
    mid = np.maximum.reduce([np.exp(-((X - (a[0] + a[1]) / 2) / (.44 * (a[1] - a[0]) + 3)) ** 2 - ((Y - D - a[2] - 26) / 56) ** 2) for a in LOGGIA + WING_L + WING_R]); inn = inner * (.44 + .42 * mid) * np.where((X > 635) & (X < 1000), 1.0, .86) * (1 - .55 * ss(60, 34, g(lu, 1))); ir = c * (1.30 * (np.maximum(lu, 4) / 110)[..., None] ** -.30) * [1.18, .95, .60] + [14, 8, 2]; ir[..., 1] = np.minimum(ir[..., 1], .82 * ir[..., 0]); ir[..., 2] = np.minimum(ir[..., 2], .58 * ir[..., 0])
    d = np.clip(Y - foot, 0, None); mouth = sum(np.exp(-((X - (a[0] + a[1]) / 2 + (.55 * d if a[0] > 1390 else -.35 * d if a[1] < 200 else 0)) / (.5 * (a[1] - a[0]) + 5 + .5 * d)) ** 2) for a in LOGGIA + WING_L + WING_R); front = pl['front']; gr = front * (1 - np.exp(-(.60 * mouth * np.exp(-d / 26) + .46 * np.exp(-d / 46) + .10)))
    wl = warm([1.20, 1.02, .68], [10, 6, 0]); wl[..., 1] = np.minimum(wl[..., 1], .88 * wl[..., 0]); cu = warm([1.12, 1.06, .78], [8, 6, 2]); wl = wl * (1 - copper[..., None]) + cu * copper[..., None]
    parts = [(inn, ir), (f, wl), (far, cu), (gr, warm([1.30, 1.06, .70], [12, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .85 * w) * al; a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .13 * g(inn, 9) + .06 * g(inn, 26); fh = .05 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 210, 150]) / s, ga * 255])
    return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/kielce-palac-biskupow')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl)
    for n, v in dict(windows_mask=np.dstack([np.full((H, W, 3), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))

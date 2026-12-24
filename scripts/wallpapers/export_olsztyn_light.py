#!/usr/bin/env python3
"""Olsztyn castle LIGHT: selected panes, warm floodlight rising along the castle, the round tower and the river wall, dim roofs, spill on the grass at the foot, broken reflection in the Lyna, soft glow; registered to BASE V2.

There is no lamp in the frame, so lamps_mask.png is waived. The part of light_on_surfaces inside water_mask is a reflection and can be split off with that mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_olsztyn_base_v2 as R

box = lambda x0, y0, x1, y1, s=0: [(x0, y0 + s), (x1, y0), (x1, y1), (x0, y1 + s)]
arch = lambda x0, y0, x1, y1, rise: [(x0, y1), (x0, y0 + rise)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + rise * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 16)] + [(x1, y1)]
# measured on 3.2-4x crops: name, evening level, pane outline
WIN = [('front_1', 0, box(392.8, 330.6, 409.8, 361.2)), ('front_2', .95, box(482.4, 338, 498.2, 368.6)), ('front_3', .9, box(392.4, 409, 411.4, 440.4)), ('front_4', .97, box(434.3, 501, 454, 535.2)),
       ('chapel', .86, [(544.3, 543), (544.3, 463), (549, 452), (554, 446), (559.5, 440.5), (565, 446), (570, 452), (574.6, 463), (574.6, 543)]),
       ('gable_1', 0, arch(473.8, 151, 482.2, 172.6, 4)), ('gable_2', 0, arch(438, 200, 443.2, 218.4, 2.5)), ('gable_3', 0, arch(511.2, 207.4, 518.8, 227, 4)), ('gable_4', .8, arch(435.4, 253, 443.8, 277.2, 4)), ('gable_5', .8, arch(510, 260.4, 518.2, 285.2, 4)),
       ('wing_1', 0, arch(694.2, 523.2, 699.4, 540.8, 2.5)), ('wing_2', .9, arch(763.3, 526.4, 771.4, 546, 4)), ('wing_3', .92, arch(901, 534.2, 909, 554, 4)), ('wing_4', 0, arch(967.1, 537.3, 974.6, 557, 4)), ('wing_5', .9, arch(1094.3, 544.2, 1101.8, 564, 4)), ('wing_6', .8, arch(1149.3, 547, 1156.5, 567, 4)),
       ('tower_1', .85, arch(1164.2, 334.3, 1171, 347.6, 3.5)), ('tower_2', .88, arch(1231.7, 331, 1239.7, 345.2, 4)), ('tower_3', 0, arch(1275, 337.2, 1280.2, 352, 2.5)),
       ('side_1', .8, box(268, 344, 275.6, 382, 4)), ('side_2', 0, box(267, 416, 273.6, 448, 3)), ('side_3', .76, box(201.2, 382, 208, 413, 3)), ('side_4', .7, arch(152.4, 404, 160.6, 439, 9)), ('side_5', 0, box(199, 468, 204.4, 497, 2.5))]
EDGE = 299.                                                                 # corner between the long side wall and the west front
ROOFS = [[(60, 440), (233, 200), (372, 119), (455, 59), (419, 120), (380, 177.5), (319, 262), (306, 288), (300, 298), (76, 436)], [(656, 410), (664, 398), (1123, 440), (1138, 446), (1192, 535), (900, 519), (656, 505)], [(1112, 336), (1140, 316), (1200, 164), (1206, 164), (1268, 312), (1300, 334), (1294, 339), (1250, 320), (1205, 315.5), (1160, 319), (1120, 340)], [(643, 364), (666, 398), (664, 408), (643, 380)]]
WALLTOP = [(655, 554), (770, 556), (850, 568), (1000, 576), (1300, 590), (1596, 606)]


def windows(lu, red):
    m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, p in WIN:
        a = area(p); q = lu[a > .8]; lim = np.clip(np.percentile(q, 42) + 24, 74, 118); d = ndi.gaussian_filter(a * (ss(30, 16, red) if n[:5] in ('front', 'chape') else ss(lim + 16, lim - 8, lu)), .3) * a; lab, _ = ndi.label(d > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; d = d * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 4)), np.ones((3, 3))); m = np.maximum(m, d); lit = np.maximum(lit, d * level); ys, xs = np.nonzero(a > 0)
        per[n] = dict(level=level, bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], mask_pixels=int((d > .5).sum()))
    return m, lit, per


def build(base, pl, z):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = (c @ L)[..., None]; g = ndi.gaussian_filter; main = pl['main']; w, lit, per = windows(lu[..., 0], c[..., 0] - c[..., 2]); w, lit = w * main, lit * main; roof = np.maximum.reduce([area(p) for p in ROOFS]) * main
    foot = np.interp(X, [p[0] for p in R.FOOT], [p[1] for p in R.FOOT]); top = np.interp(X, [p[0] for p in WALLTOP], [p[1] for p in WALLTOP]); wall = (X > 655) & (Y > top) & (main > 0); h = np.clip(foot - Y, 0, None)
    beam = lambda xs, a, b: np.maximum.reduce([np.exp(-((X - x) / (a + b * h)) ** 2) for x in xs])
    front = .20 + .28 * np.exp(-h / 130) + .22 * beam((345, 465, 600), 26, .16) * np.exp(-h / 330) + .10 * ss(330, 60, Y) ; side = .13 + .18 * np.exp(-h / 110) + .16 * beam((110, 180, 250), 16, .16) * np.exp(-h / 240)
    e = np.where(X < EDGE, side, front); behind = (X > 655) & ~wall; e = np.where(behind,   .22 + .24 * np.exp(-np.clip(top - Y, 0, None) / 26), e)
    tw = (X > 1121) & (X < 1298) & ~wall & (Y > 312); u = (X - 1208) / 87.; shade = np.sqrt(np.clip(1 - .62 * np.clip(u + .18, -1, 1) ** 2, .1, 1)); e = np.where(tw & (X > np.interp(Y, [440, 535], [1123, 1192])), (.24 + .40 * np.exp(-np.clip(586 - Y, 0, None) / 210)) * shade + .06, e)
    e = np.where(wall, .16 + .34 * np.exp(-h / 38) + .24 * beam((705, 800, 895, 990, 1085, 1180, 1275, 1370, 1465, 1555), 20, .30) * np.exp(-h / 110), e); e = e * ss(1610, 1500, X) + .10 * ss(1500, 1610, X); e = np.where(roof > .5, .07, e); e = g(e, .8)
    v = g(lu[..., 0], (.7, .7)); f = np.clip(e * np.clip(1 + .006 * (v - g(v, 9)), .8, 1.16), 0, .9) * main; warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); pale = ss(150, 185, lu[..., 0])[..., None]
    fl = warm([1.26, 1.04, .72], [14, 6, 0]) * (1 - pale) + warm([1.10, .94, .68], [4, 2, 0]) * pale
    solid = pl['front'] * (1 - z['bars']); water = z['river'] | z['upstream']; d = np.clip(Y - foot, 0, None); gr = .42 * np.exp(-d / 11) * ss(60, 140, X) * ss(1600, 1480, X) * solid * (Y > foot - 1) * (Y < 724) + .16 * np.exp(-np.clip(d - 4, 0, None) / 30) * ss(90, 260, X) * ss(560, 470, X) * solid * (Y < 790) * (~water)
    parts = [(f, fl), (gr, warm([1.24, 1.03, .70], [9, 5, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    frame = np.clip(1.9 * g(ndi.grey_dilation(lit, (3, 3)), .8), 0, 1) * ss(60, 30, lu[..., 0]); a = np.minimum(tot, .95) * (1 - .4 * frame) * (1 - .85 * w) * al
    # lit castle mirrored below the weir: compressed, broken by the ripples of the master, darker under the bridge abutments
    pre = rgb * (1 - w)[..., None] + lit[..., None] * np.array([255., 205, 135]); wob = 13 * g(np.random.default_rng(9750).standard_normal((H, W)), (.8, 8)) * 1.5; my = 712 - 2.35 * (Y - 806) + 9 * wob; mir = np.dstack([ndi.map_coordinates(g(pre[..., i] * main, (3.2, 1.4)), [my, X - .5 + wob], order=1) for i in range(3)]); lw = lu[..., 0]; rip = np.clip(1 + (g(lw, .5) - g(lw, (5, 14))) / 34, .45, 1.45); s = mir.max(2) / 255. * rip
    river = z['river']; bank = ss(0, 26, ndi.distance_transform_edt(np.pad(river, 1, mode='edge'))[1:-1, 1:-1]); ra = np.clip(1.05 * s, 0, .58) * bank * river; rc = mir / np.maximum(mir.max(2, keepdims=True), 1e-3) * 205
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; rgb = np.where(river[..., None], rc, rgb); a = np.where(river, ra, a); a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); fh = .05 * g(f, 14) + .07 * g(f, 46); ga = 1 - (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 200, 136]) / s, ga * 255]); return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/olsztyn-zamek')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    (o / 'lighting.json').write_text(json.dumps({'sources': {'windows': [dict(id=k, **v) for k, v in per.items()]}})); print(json.dumps({'windows': {k: v['mask_pixels'] for k, v in per.items()}, 'surface_alpha_max': int(sf[..., 3].max())}))

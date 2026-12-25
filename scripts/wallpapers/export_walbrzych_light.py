#!/usr/bin/env python3
"""Walbrzych, Ksiaz Castle LIGHT: castle windows, warm floodlight rising from the terraces along walls and towers, faint light on the nearest trees, soft glow. Registered to BASE V2.

No lamp housing can be seen from this distance, so there is no lamps_mask. Levels are a suggested evening state; the floodlight is conventional.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_walbrzych_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def wing():
    """Pink wing: regular grid measured on the master."""
    o = []; xs = (910.4, 943.8, 993.8, 1028.8, 1080, 1111.5, 1143.5, 1191.2, 1224.6, 1266.5); lev = ((.8, 0, .74, .86, 0, .9, .78, 0, .7, .6), (.9, .82, 0, .88, .92, .9, .84, .8, 0, .7), (0, .9, .86, 0, .94, .92, 0, .88, .82, .72))
    for j, (y0, y1) in enumerate(((427.5, 448), (473.5, 499), (528, 554.5))): o += [(f'pink_{3 - j}_{i + 1}', box(*R.at(x - 7.4, y0), *R.at(x + 7.4, y1)), lev[j][i]) for i, x in enumerate(xs)]
    o += [(f'dormer_{i + 1}', box(*R.at(x - 5, 390), *R.at(x + 5, 402)), v) for i, (x, v) in enumerate(zip((927.7, 1011.9, 1111.5, 1205.8, 1265.8), (0, .7, .84, 0, .66)))]
    return o + [(f'cellar_{i + 1}', box(*R.at(x - 5, 581), *R.at(x + 5, 597)), v) for i, (x, v) in enumerate(zip((1192.7, 1225.8, 1266.2), (.7, 0, .66)))]


C1 = [('round_1', 86, 532, 103, 568, .7), ('round_2', 131, 530, 155, 570, .84), ('round_3', 196, 528, 213, 568, 0), ('round_4', 84, 672, 104, 718, 0), ('round_5', 195, 673, 216, 716, .8), ('round_6', 82, 786, 100, 830, .6), ('stone_1', 277, 634, 298, 670, .8), ('stone_2', 376, 634, 397, 670, 0), ('stone_3', 276, 722, 296, 756, 0), ('stone_4', 373, 720, 396, 766, .84),
      ('loggia_1', 494, 766, 518, 822, .78), ('loggia_2', 533, 766, 560, 822, .78), ('stone_5', 508, 664, 542, 714, .9), ('stone_6', 632, 668, 662, 714, .82), ('stone_7', 750, 668, 780, 714, 0), ('stone_8', 868, 632, 896, 670, .8), ('stone_9', 992, 632, 1018, 670, 0), ('stone_10', 866, 722, 902, 770, .88), ('stone_11', 990, 722, 1020, 756, .8), ('stone_12', 673, 792, 706, 834, 0), ('stone_13', 871, 814, 895, 838, .7), ('gable_1', 1150, 494, 1176, 526, .74), ('gable_2', 1150, 572, 1176, 610, 0), ('gable_3', 1150, 672, 1176, 716, .86)]
TOWER = [('tower_1', box(948.4, 290, 955.4, 306.5), .7), ('tower_2', box(956.4, 290, 962.8, 306.5), .7)]


def build(base, pl):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, p, v in wing() + [(n, box(360 + a / 2.4, 160 + b / 2.4, 360 + d / 2.4, 160 + e / 2.4), v) for n, a, b, d, e, v in C1] + TOWER:
        k = ss(136, 100, lu) * ss(44, 30, c[..., 0] - c[..., 2]); a = area(p) * main * k; x, y = zip(*p)
        if (a > .5).sum() < 4: print('puste', n); continue
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[int(np.floor(min(x))), int(np.floor(min(y))), int(np.ceil(max(x))), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    hp = np.clip(1 + .015 * (lu - g(lu, 1.8)), .6, 1.3); rise = np.clip(512 - Y, 0, None); beams = .5 + .5 * np.cos((X - 40) / 9.2)
    red = ss(40, 62, g(c[..., 0] - c[..., 2], .9)) * (Y < 386); copper = ss(4, 14, g(c[..., 1] - c[..., 0], .8)) * (Y < 300); green = ss(-4, 5, g(c[..., 1] - c[..., 0], 1.2)) * (Y > 440)
    e = .24 + .40 * np.exp(-rise / 70.) + .10 * beams * np.exp(-rise / 120.); arch = Y > 508; e = np.where(arch, .50 - .22 * ss(545, 610, Y), e); e = e * (1 - .62 * red); mt = (X > 884) & (X < 1010); e = np.where(mt & (Y < 345), (.40 + .14 * ss(200, 250, Y) * ss(262, 240, Y) + .16 * ss(290, 345, Y)) * (1 - .45 * red), e); rt = (X < 476) & (Y < 505); e = np.where(rt, (.26 + .34 * ss(360, 500, Y)) * (1 - .45 * red), e); e = np.where(copper > .3, .34, e)
    e = np.clip(.80 * g(e, .8) * hp, 0, .72) * main * (1 - .45 * green); crest = np.where(pl['main'] > .5, Y, 0).max(0)[None]; near = front * np.exp(-np.clip(Y - np.maximum(crest, 505), 0, None) / 26.) * ss(360, 420, X) * ss(1410, 1360, X) * .42 * hp; far = back * .02
    warm = lambda q, b: (lambda z: z * np.minimum(1, 246 / np.maximum(z[..., :1], 1)))(c * q + b); parts = [(e, warm([1.22, 1.03, .74], [12, 7, 1])), (np.clip(near, 0, .6), warm([1.24, 1.02, .70], [8, 5, 0])), (far, warm([1, .95, .8], [2, 1, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * al; a[a < .012] = 0
    wn = .11 * g(lit, 2.2) + .07 * g(lit, 12); fh = .05 * g(e, 9) + .08 * g(e, 36); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 206, 148]) / s, ga * 255]); return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/walbrzych-ksiaz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit')

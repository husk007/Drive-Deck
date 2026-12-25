#!/usr/bin/env python3
"""Tarnow Town Hall LIGHT: windows of the town hall and houses, three wall lanterns, floodlight on the town hall, light in the arcades, lamp light on walls and paving, soft glow. Registered to BASE V2.
The layout of the floodlight is our own: no licensed night photo of this side was used.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tarnow_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

T = R.T; box = lambda q: [(q[0] / 2, q[1] / 2), (q[2] / 2, q[1] / 2), (q[2] / 2, q[3] / 2), (q[0] / 2, q[3] / 2)]


def through(pair):
    M = cv2.getPerspectiveTransform(*(np.float32(p) for p in pair)); return lambda q: [tuple(float(v) for v in p) for p in cv2.perspectiveTransform(np.float32([[(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]]), M)[0]]


ML, MR = through(R.LEFT), through(R.RIGHT)
LEVELS = {'hall_front': (.78, 0, .72, .76, 0, 0), 'hall_side': (.8, 0, 0, .74), 'tower': (.62, .7), 'orange_upper': (0, .66, .74, 0, 0), 'orange_middle': (.72, .72, 0, 0, .68), 'orange_ground': (.8, 0, .78), 'restaurant': (0, .7, .74, 0), 'yellow': (0, .7, .76), 'white_upper': (.7, 0, 0, .74, 0, .66), 'white_middle': (0, .76, .72, 0, .7, 0), 'white_shop': (.8, .84, .84, 0)}
WINDOWS = [(f'{k}_{n + 1}', box(q), LEVELS[k][n], 'main' if k in ('hall_front', 'hall_side', 'tower') else 'back') for k, v in T.PANES.items() for n, q in enumerate(v)] + [('restaurant_arch', [(x / 2, y / 2) for x, y in T.ARCH], .8, 'back')]
WINDOWS += [(f'grey_first_{n + 1}', ML(q), v, 'back') for n, (q, v) in enumerate((((10, 672.5, 27, 715), .7), ((46, 676, 61, 717.5), 0), ((77.5, 680, 92, 721), .74)))] + [(f'arcade_first_{n + 1}', ML(q), v, 'back') for n, (q, v) in enumerate((((130, 686, 144, 724), 0), ((174, 691, 187, 727.5), .72), ((219.5, 695.5, 232, 732), .68), ((259, 700, 271, 735.5), 0)))]
WINDOWS += [(f'pink_{k}_{n + 1}', MR(q), v, 'back') for n, (k, q, v) in enumerate((('first', (1390, 723, 1406.7, 751.7), .74), ('first', (1443.3, 721.7, 1460.8, 750.8), 0), ('first', (1495, 720, 1512.5, 750), .7), ('ground', (1495.8, 782.5, 1513, 814), .66)))]
ARCADES = [ML(q) for q in ((1, 772, 38, 832), (62, 772, 98, 832), (119, 773, 152, 832), (169, 774, 197, 832), (214, 776, 240, 832), (254, 778, 278, 832))]
POOLS = {'corner': (985, 863, 1.0), 'right': (1174, 842, .72), 'left': (503, 829, .62)}


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, p, v, o in WINDOWS:
        a = area(p) * pl[o] * ss(128, 100, lu) * (.12 + .88 * ss(27, 44, lu)); x, y = zip(*p)
        if (a > .5).sum() < 5: print('puste', n); continue
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), max(int(np.floor(min(y))), 0), min(int(np.ceil(max(x))), W), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    lm = {n: area(p) * main * ss(66, 96, lu) for n, p in R.GLASS.items()}; l = np.maximum.reduce(list(lm.values())); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3); iron = ex['lamp'] * main * (1 - l)
    r = np.clip(R.foot - Y, 0, None); tow = (X > 700) & (X < 812) & (Y > 450); drum = (X > 690) & (X < 862) & (Y < np.interp(X, [690, 778, 818, 862], [450, 440, 455, 380])); cor = np.interp(X, [518, 698, 811, 975, 1160], [631, 602, 580, 548, 606]); attic = (Y < cor - 2) & ~tow & ~drum
    e = .56 * np.exp(-(r / 330.) ** 2) + .18 * np.exp(-r / 34.); e = np.where(X > 975, e * .84, e); e = np.where(attic, .20 + .40 * np.exp(-np.clip(cor - Y, 0, None) / 46.), e); e = np.where(tow, .50 * np.exp(-(r / 420.) ** 2) + .14 * np.exp(-r / 40.), e)
    e = np.where(drum, .50 * np.exp(-np.clip(452 - Y, 0, None) / 330.) * (.62 + .38 * np.cos((X - 790) / 78.).clip(0, 1)), e); e = np.where(drum & (Y < 218) & (Y > 172), .40, e); e = np.where(drum & (Y <= 172), .07, e); clock = area([(713, 540), (760, 530), (760, 596), (715, 602)]) * main; e = np.maximum(e, clock * .66)
    d = {n: np.hypot(X - x, (Y - y) * .85) for n, (x, y) in R.HEADS.items()}; e = np.maximum(e, np.clip(sum(.52 * np.exp(-(q / 44.) ** 1.3) for q in d.values()), 0, .7)) * main * (1 - .75 * iron); arc = np.maximum.reduce([area(p) for p in ARCADES]) * back * ss(175, 120, lu)
    bk = back * (.07 + .34 * np.exp(-(d['left'] / 80.) ** 1.3) + .34 * np.exp(-(d['right'] / 95.) ** 1.3) + .12 * np.exp(-np.clip(838 - Y, 0, None) / 40.)); bk = np.maximum(bk, arc * .52); e = np.clip(e * hp, 0, .84); warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b)
    pool = sum(s * np.exp(-(((X - x) / (125 * s)) ** 2 + ((Y - y) / (24. * s)) ** 2)) for x, y, s in POOLS.values()); sm = lambda v, q: ndi.gaussian_filter1d(v[0] * 1., q, mode='nearest')[None]; arcs = .55 * np.exp(-np.clip(Y - 818, 0, None) / 9.) * sm(X < 285, 12); spill = sm(np.where((X > 535) & (X < 1140), .56, .10), 16) * np.exp(-np.clip(Y - sm(R.foot, 14), 0, None) / 19.); gr = front * (1 - np.exp(-(.85 * pool + spill + arcs + .07))) * hp
    parts = [(e, warm([1.12, 1.01, .82], [9, 6, 2])), (np.clip(bk * hp, 0, .7), warm([1.14, .97, .70], [8, 4, 0])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .74], [10, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.46 * np.exp(-np.hypot((X - x) / 1.3, (Y - y) / 1.3) / 5.) + .11 * np.exp(-np.hypot(X - x, Y - y) / 26.) for x, y in R.HEADS.values()); ha = e * (main > 0); fh = .05 * g(ha, 9) + .06 * g(ha, 36) + .06 * g(clock, 6)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 222, 182] + lg[..., None] * [255, 218, 160]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/tarnow-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in R.HEADS[n]], mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', rep['lamps'])

#!/usr/bin/env python3
"""Koszalin Cathedral LIGHT: windows of the cathedral and houses, three park lanterns, floodlight on the cathedral and the monument, lamp light on walls, lawn and paving, soft glow. Registered to BASE V2.

The cathedral is floodlit in warm light on an openly licensed evening photo (small preview, looked at only). Exact positions of the projectors and lanterns are our own.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_koszalin_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def lancet(x0, x1, top, s, foot): c = (x0 + x1) / 2; w = (x1 - x0) / 2; return [(x0, foot), (x0, s), (x0 + .35 * w, top + (s - top) * .35), (c, top), (x1 - .35 * w, top + (s - top) * .35), (x1, s), (x1, foot)]


CHURCH = [('choir_1', lancet(282, 314, 394, 440, 668), .72), ('choir_2', lancet(394, 448, 383, 428, 663), .82), ('choir_3', lancet(545, 586, 401, 438, 668), .78), ('choir_4', lancet(668, 699, 432, 462, 677), .70), ('choir_5', lancet(776, 793, 455, 478, 538), .66),
          ('chapel_1', lancet(756, 781, 662, 688, 738), .74), ('chapel_2', lancet(872, 895, 663, 688, 737), 0), ('aisle_1', lancet(1000, 1015, 675, 696, 743), .70), ('aisle_2', lancet(1036, 1051, 678, 698, 743), .70), ('aisle_3', lancet(1190, 1202, 690, 706, 747), .66), ('aisle_4', lancet(1229, 1240, 694, 708, 748), 0)]
HOUSES = []
for name, a, n, k, lev in (('orange', 1408, 25., 3, ((.74, 0), (0, .66), (.7, 0))), ('cream', 1483, 32.1667, 3, ((0, .74), (.7, 0), (0, .68)))):
    for i in range(k): x = a + i * n + (n - 25) / 2; HOUSES += [(f'{name}_first_{i + 1}', box(x + 2, 694, x + 14.4, 715.5), lev[i][0]), (f'{name}_ground_{i + 1}', box(x + 2, 732.5, x + 14.4, 754), lev[i][1])]
HOUSES += [('cream_first_4', box(1580.5, 692, 1593.5, 713), .72), ('pink_first_1', box(1613, 686, 1626, 708.5), 0), ('pink_first_2', box(1643, 683.5, 1657, 707), .74), ('pink_ground_1', box(1613, 728.5, 1626, 751.5), .7), ('pink_ground_2', box(1643, 727.5, 1657, 751.5), 0)]
CENTRES = [(x, f - h + 27 * h / 214.) for x, f, h in R.LAMPS]


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, p, v, o in [(*q, main) for q in CHURCH] + [(*q, back) for q in HOUSES]:
        rb = c[..., 0] - c[..., 2]; k = ss(34, 18, rb) * ss(128, 104, lu) if o is main else ss(140, 112, lu); a = area(p) * o * k; x, y = zip(*p)
        if (a > .5).sum() < 5: print('puste', n); continue
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), max(int(np.floor(min(y))), 0), min(int(np.ceil(max(x))), W), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    lm = {f'lamp_{i + 1}': area(R.glass(i)) * front * ss(110, 160, lu) for i in range(len(R.LAMPS))}; l = np.maximum.reduce(list(lm.values())); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3)
    foot = np.interp(X, [186, 440, 730, 940, 1060, 1420], [810, 806, 800, 795, 785, 778]); rise = np.clip(foot - Y, 0, None); copper = ss(-4, 6, g(c[..., 1] - c[..., 0], 1.2)) * main; tower = main * ((X > 1112) & (Y < np.interp(X, [1112, 1187, 1281, 1282], [392, 424, 541, 800])) | (X > 1281)); slate = tower * (Y < np.interp(X, [1112, 1312, 1406], [302, 254, 302])); lantern = tower * (Y < 186)
    e = main * (.50 * np.exp(-rise / 260.) + .16 * np.exp(-rise / 50.) + .06) * (1 + .10 * np.cos(X / 38.)); e = e * (1 - .55 * copper); e = np.where(tower > 0, main * (.44 * np.exp(-np.clip(778 - Y, 0, None) / 330.) + .16 * np.exp(-((Y - 330) / 70.) ** 2) + .10), e); e = np.where(slate > 0, .15, e); e = np.where(lantern > 0, .34, e); e = np.maximum(e, ex['gable'] * main * (1 - copper) * .26)
    d = [np.hypot(X - x, (Y - y) * .85) for x, y in CENTRES]; k = [h / 214. for _, _, h in R.LAMPS]; e = np.maximum(e, main * sum(.46 * np.exp(-(q / (110. * z)) ** 1.4) for q, z in zip(d, k))); e = np.clip(e * hp, 0, .84); e = e * (1 - .45 * ex['gable'] * ss(120, 160, lu)); spruce = back * (X < 200)
    bk = back * (.09 + .24 * np.exp(-np.clip(772 - Y, 0, None) / 30.) * (X > 1400) + .40 * np.exp(-(d[2] / 90.) ** 1.3)) * (1 - spruce) + spruce * (.05 + .22 * np.exp(-np.hypot((X - 190) / 90., (Y - 800) / 130.) ** 1.4)); warm = lambda q, b: (lambda z: z * np.minimum(1, 246 / np.maximum(z[..., :1], 1)))(c * q + b)
    pool = sum(np.exp(-(((X - x) / (150 * z)) ** 2 + ((Y - f - 4) / (26. * z)) ** 2)) for (x, f, _), z in zip(R.LAMPS, k)); fig = ex['monument'] * front; ground = front * (1 - np.clip(fig * (Y < 812), 0, 1)) * (1 - np.clip(ex['lamp'], 0, 1)); spill = .50 * np.exp(-np.clip(Y - foot, 0, None) / 24.) * ss(200, 320, X) * ss(1440, 1380, X); gr = ground * (1 - np.exp(-(.95 * pool + spill + .06))) * hp
    mo = fig * (Y < 812) * (.40 + .26 * np.exp(-np.clip(806 - Y, 0, None) / 120.) - .10 * ss(1118, 1160, X)) * hp; iron = ex['lamp'] * front * (1 - l) * (.05 + .5 * np.exp(-np.minimum.reduce(d) / 24.))
    parts = [(e, warm([1.16, .98, .66], [10, 5, 0])), (np.clip(bk * hp, 0, .7), warm([1.14, .98, .70], [8, 4, 0])), (np.clip(mo, 0, .78), warm([1.22, 1.06, .78], [12, 8, 2])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .72], [10, 6, 0])), (np.clip(iron, 0, .7), warm([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.40 * np.exp(-np.hypot(X - x, Y - y) / (2 + 7 * z)) + .11 * np.exp(-np.hypot(X - x, Y - y) / (8 + 30 * z)) for (x, y), z in zip(CENTRES, k)); fh = .05 * g(e, 9) + .05 * g(e, 36)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 204, 142] + lg[..., None] * [255, 218, 160]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/koszalin-katedra')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in CENTRES[i]], foot_xy=list(R.LAMPS[i][:2]), mask_pixels=int((m > .5).sum())) for i, (n, m) in enumerate(lm.items())}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', rep['lamps'])

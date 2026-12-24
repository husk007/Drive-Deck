#!/usr/bin/env python3
"""Bielsko-Biala town hall LIGHT: panes, nine lanterns on three posts, floodlight on the hall and tower, lit clock and gallery, pools of light on the square, soft glow. Registered to BASE V2.

The arrangement is the project's own: no openable night photo of the hall was found.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_bielsko_base_v2 as R

FOOT = np.interp(X, [0, 60, 61, 325, 344, 836, 850, 1160, 1172, 1575, 1671], [878.5, 878.5, 877.5, 885, 885, 878, 870, 866, 868, 864, 864])
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
f1 = lambda p, x: float(np.interp(x, *zip(*p)))


def arch(x, hw, top, foot, ry): return [(x - hw, foot)] + [(x - hw * np.cos(t), top + ry * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x + hw, foot)]


WIN = []
for key, q in R.FACETS.items():                                                      # two storeys of every facet, after the same measures as the repair
    for a, b in q['win']:
        if b < 80: continue
        x = (a + b) / 2; t, s, e, wt = (f1(q[k], x) for k in ('top', 'start', 'sill', 'wt')); d = t + .345 * (e - t); r = (d - t) / 52; far = key == 'side'
        WIN += [(box(a, t + .085 * (d - t) + 2 * r, b, d - 5.5 * (.7 if far else 1) - r), 'second'), (box(a, d + (wt - s) / (e - s) * (e - d) - 1, b, e - 1), 'first')]
WIN += [(arch(x, 16, y0, y1, 16), 'hall') for x, y0, y1 in ((843.5, 588, 660), (911.5, 593, 667), (977, 597, 668), (1040.5, 602, 670), (1117, 607, 671))] + [([(x + rx * np.cos(t), y + ry * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 28)], 'round') for x, y, rx, ry in ((843, 548, 8.2, 12.5), (912.5, 554, 8.5, 12.8), (979.5, 558.5, 8.2, 12.6), (1043, 564, 8, 12.4), (1118, 569, 6, 12))]
WIN += [(arch(x, hw, y0, y1, hw), 'ground') for x, hw, y0, y1 in ((532, 18, 735, 813), (627, 17, 736, 813), (739, 16, 738, 814), (844, 13.5, 734, 811), (1120, 10, 736, 813), (1223, 11, 755, 816), (1279.5, 10, 757, 816), (1385, 9, 757, 816), (366, 4.5, 743, 818), (410.5, 5, 738, 816), (300.5, 3.5, 757, 822), (267.5, 3.2, 763, 824), (237.5, 2.8, 768, 826), (209.5, 2.5, 772, 828), (175.5, 2.2, 779, 831), (154, 2, 783, 832))]
WIN += [(arch(x, 19, y0, 762, 20), 'door') for x, y0 in ((911, 739), (985, 740), (1056, 742))] + [(box(887, 780, 922, 822), 'door'), (box(964, 780, 1004, 822), 'door'), (box(1037, 780, 1075, 822), 'door')] + [(box(571, 429, 593, 470), 'dormer'), (box(395, 445, 405, 480), 'dormer'), (box(726, 452, 742, 474), 'dormer'), (box(1212, 510, 1224, 528), 'dormer')]
WIN += [(box(R.AX + s * 33.5 - 5.5, R.YT(R.AX + s * 33.5) - 46, R.AX + s * 33.5 + 5.5, R.YT(R.AX + s * 33.5) - 22), 'attic') for s in (-1, 1)] + [(arch(1298.5, 6.5, 470, 516, 9), 'tower'), (arch(1377.5, 7, 466, 513, 9), 'tower')]
WIN += [(box(1616 + (x - 1601) * .74, 869 + (y - 846) * .74, 1616 + (x + 11 - 1601) * .74, 869 + (y + 26 - 846) * .74), 'house') for x, y in ((1616, 690), (1656, 685), (1616, 743), (1656, 739))]
LEVEL = dict(second=(.42, .50), first=(.55, .58), hall=(1, .74), round=(1, .50), ground=(.45, .55), door=(1, .80), dormer=(.5, .45), attic=(1, .5), tower=(1, .5), house=(.6, .5))
level = lambda i, k: 0 if ((i * 7919 + 29) % 101) / 101 >= LEVEL[k][0] else round(LEVEL[k][1] + .18 * ((i * 7919 + 5) % 97) / 97, 2)
CLOCKS = [(1296.5, 424, 16.5, 22), (1380, 418, 17, 21.5)]


def windows(c, front):
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for i, (p, k) in enumerate(WIN):
        a = area(p) * (1 - front) * (ss(168, 136, lu) if k != 'door' else ss(118, 88, lu)); v = level(i, k); m = np.maximum(m, a); lit = np.maximum(lit, a * v); x, y = [q[0] for q in p], [q[1] for q in p]
        per[f'{k}_{i + 1}'] = dict(level=v, bbox_xyxy=[max(int(min(x)) - 1, 0), int(min(y)) - 1, min(int(max(x)) + 2, W), int(max(y)) + 2], mask_pixels=int((a > .5).sum()))
    return m, lit, per


def build(base, pl):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; w, lit, per = windows(c, pl['front']); lm = [[area(p) * pl['front'] * ss(120, 160, lu) for p in R.glass(i)] for i in range(3)]; l = np.maximum.reduce([q for v in lm for q in v]); main, front = pl['main'], pl['front']
    h = np.clip(FOOT - Y, 0, None); slate = ss(6, -4, c[..., 0] - c[..., 2]) * ss(135, 105, lu) * (Y < 560) * main; slate = np.maximum(g(slate, 1.2), slate) * (1 - ss(.2, .6, w)); tower = main * (X > 1238) * (Y < np.interp(X, [1240, 1310, 1340, 1450], [500, 548, 541, 556])); hall = main * (1 - (tower > 0))
    xs = (68, 97, 132, 165, 188, 222, 252, 283, 328, 389, 444, 482, 580, 685, 786, 881, 951, 1025, 1100, 1165, 1195, 1251, 1311, 1340, 1418, 1436); beams = np.maximum.reduce([np.exp(-((X - x) / ((9 if x < 440 else 16) + (.05 if x < 440 else .10) * h)) ** 2) for x in xs])
    e = hall * (.20 + .28 * np.exp(-(h / 200) ** 1.5) + .34 * beams * np.exp(-(h / 250) ** 1.3)) * np.where(X < 446, .72, 1); mid = hall * (X > 782) * (X < 1166) * (Y < 700); e = e + mid * (.16 + .12 * np.exp(-((Y - 690) / 90) ** 2)); attic = hall * (X > 776) * (X < 1166) * (Y < R.YT(X) + 4); e = np.where(attic > 0, np.maximum(e, .60 * attic), e); port = hall * np.exp(-(((X - 985) / 95) ** 2 + ((Y - 770) / 60) ** 2)); e = e + .22 * port; e = e * (1 - .80 * slate)
    gal = tower * ss(312, 320, Y) * ss(360, 352, Y); helm = tower * (Y < 300); t = tower * (.46 + .22 * np.exp(-((Y - 540) / 70) ** 2) + .16 * np.exp(-((Y - 380) / 50) ** 2)) * np.where(X < 1331, .82, 1); t = np.where(helm > 0, t * .72, t); t = np.maximum(t, .74 * gal); clock = np.maximum.reduce([area([(x + a * np.cos(q), y + b * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 40)]) for x, y, a, b in CLOCKS]) * main; e = np.maximum(e + t, .86 * clock)
    lamps = [q for i in range(3) for q in [(x, y + 19) for x, y in R.lanterns(*R.LAMPS[i])]]; wall = sum(.13 * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / 62 ** 2) for x, y in lamps) * main; e = 1 - (1 - np.clip(e, 0, 1)) * (1 - wall); v = ndi.gaussian_filter1d(g(lu, .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .02 * v, .78, 1.18), 0, .90)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); wl = warm([1.12, 1.0, .74], [10, 6, 0]); wl[..., 1] = np.minimum(wl[..., 1], .88 * wl[..., 0]); hl = warm([.98, 1.06, .84], [8, 10, 4]); ck = warm([1.04, 1.0, .86], [6, 5, 2]); hm = ((helm > 0) * 1.)[..., None]; wl = wl * (1 - hm) + hl * hm; wl = wl * (1 - clock[..., None]) + ck * clock[..., None]
    d = np.clip(Y - 884, 0, None); post = front * np.maximum.reduce([(abs(X - x) < 24) * (Y < y + 1) * 1. for x, y in R.LAMPS]) * ss(118, 98, lu); post = np.where(Y < 868, front, post); pool = sum(np.exp(-(((X - x) / 125) ** 2 + ((Y - y) / 30) ** 2)) for x, y in R.LAMPS) + .7 * np.exp(-(((X - 990) / 150) ** 2 + ((Y - 880) / 34) ** 2)); gr = front * (1 - post) * (1 - np.exp(-(.62 * pool + .28 * np.exp(-d / 40) + .07))) + post * .28 * (1 - ss(0, 1, l))
    parts = [(f, wl), (pl['back'] * .15, warm([1.1, 1.0, .74], [6, 4, 2])), (gr, warm([1.22, 1.06, .74], [12, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); lg = sum(.30 * np.exp(-np.hypot(X - x, Y - y) / 9) + .075 * np.exp(-np.hypot(X - x, Y - y) / 40) for x, y in lamps); fh = .05 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 210, 150] + lg[..., None] * [255, 214, 150]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/bielsko-biala-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'post_{i + 1}_lantern_{j + 1}': dict(center_xy=[round(R.lanterns(*R.LAMPS[i])[j][0], 1), R.lanterns(*R.LAMPS[i])[j][1] + 19], mask_pixels=int((m > .5).sum())) for i, v in enumerate(lm) for j, m in enumerate(v)}, 'surface_alpha_max': int(sf[..., 3].max())}))

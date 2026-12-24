#!/usr/bin/env python3
"""Plock, Tumskie Hill LIGHT: windows of the castle wing and houses, open belfries left dark, warm floodlight rising along towers and walls, seven street lamps with pools on road, verge and slope, broken reflections in the Vistula, soft glow; registered to BASE V2.

Levels are a suggested evening state. The part of light_on_surfaces inside water_mask is a reflection and can be split off with that mask. No night photo was opened in this run: the floodlight is conventional.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_plock_base_v2 as R
import repair_plock_hill as P

LEVELS = dict(castle_1=.9, castle_2=0, castle_3=.78, castle_4=.86, castle_5=0, castle_6=.92, castle_7=.8, castle_8=.7, house_1=.8, house_2=.9, house_3=0, house_4=.74, annex_1=.8, annex_2=0, noble_1=.86, noble_2=.7, clock_r1=.6)
F = P.F


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, p in ex['wins'].items():
        a = area(p) * main * ss(96, 66, lu); x, y = zip(*p); v = LEVELS.get(n, 0)
        if (a > .5).sum() < 3: continue                                             # behind another wall
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[int(np.floor(min(x))), int(np.floor(min(y))), int(np.ceil(max(x))), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    lm = {n: area(p) * front * ss(118, 150, lu) for n, p in ex['heads'].items()}; l = np.maximum.reduce(list(lm.values())); hp = np.clip(1 + .014 * (lu - g(lu, 1.8)), .6, 1.3); px, py = (X - P.OX) / P.S, (Y - P.OY) / P.S; r = np.clip(R.crest[None] - Y, 0, None)
    # copper and tiles are darker than the walls; floods stand on the terrace and on the roofs
    copper = ss(2, 14, g(c[..., 1] - c[..., 0], 1.)); tile = ss(66, 84, g(c[..., 0] - c[..., 2], 1.2)) * ((py < 634) & (px > 700)); beam = lambda xs, a, b: np.maximum.reduce([np.exp(-((px - x) / (a + b * r)) ** 2) for x in xs])
    walls = .15 + .24 * np.exp(-r / 60) + .30 * beam((655, 755, 830, 905, 995, 1070, 1145, 1205, 1260, 1330), 13, .18) * np.exp(-r / 230); clock = (px < 780) & (py < 640); e = np.where(clock, .34 + .20 * np.exp(-r / 160), walls)
    tw = (py < 582) & (px > 935) & (px < 1160); e = np.where(tw, .40 + .22 * ss(500, 580, py), e); noble = (px > 1218) & (py < 645); e = np.where(noble, .30 + .20 * ss(560, 645, py), e); e = e * (1 - .62 * tile) * (1 - .38 * copper); dome = (px < 941) & (px > 880) & (py < 622) & ~clock; e = np.where(dome, .24, e); e = np.clip(g(e, .7) * hp, 0, .84) * main
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); pale = ss(165, 195, lu)[..., None]; fl = warm([1.24, 1.05, .78], [15, 8, 2]) * (1 - pale) + warm([1.10, .98, .76], [3, 2, 0]) * pale
    heads = {n: np.mean(p, 0) for n, p in ex['heads'].items()}; pool, haze = np.zeros((H, W)), np.zeros((H, W))
    for (x, y, h), (n, (hx, hy)) in zip(R.LAMPS, heads.items()): k = h / 46.; pool = pool + np.exp(-(((X - hx - 2 * k) / (34 * k)) ** 2 + ((Y - y - 3 * k + .16 * (X - hx)) / (10.5 * k)) ** 2)); haze = haze + .30 * np.exp(-np.hypot(X - hx, (Y - y) * 1.3) / (30 * k))
    iron = ex['iron'] * (1 - l); land = front * (1 - ex['iron']) * ~ex['pier']; spill = .30 * np.exp(-np.clip(Y - R.crest[None], 0, None) / 13.) * (X > 80) * (X < 838); gr = land * (1 - np.exp(-(.95 * pool + .5 * haze + spill))) * hp; pier = front * ex['pier'] * .10 * np.exp(-np.clip(X - 1090, 0, None) / 70.)
    parts = [(e, fl), (np.clip(gr, 0, .8), warm([1.20, 1.02, .74], [10, 6, 0])), (pier, warm([1.18, 1.0, .72], [8, 5, 0])), (iron * front * .22, warm([1.3, 1.1, .8], [8, 6, 2]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al
    # columns of lamp light on the ripples below the embankment
    rip = np.clip(.5 + (g(lu, .5) - g(lu, (3, 12))) / 9., 0, 1.5); wob = 2.2 * g(np.random.default_rng(5).standard_normal((H, W)), (1.2, 6)) * 4; ref = np.zeros((H, W)); water = ex['water'] * back
    for (x, y, h), (n, (hx, hy)) in zip(R.LAMPS, heads.items()):
        k = h / 46.; top = np.interp(hx, [700, 800, 878, 980, 1060, 1130, 1186], [948, 908, 872, 828, 793, 742, 690])
        if hx > 860: v = np.clip(Y - top, 0, None); ref = ref + np.exp(-((X - hx + wob) / (2.2 * k + .035 * v)) ** 2) * ss(0, 5, v) * np.exp(-v / (40 * k)) * .55
    ref = np.clip(ref * rip, 0, .55) * water; rgb = np.where((ref > 0)[..., None], np.array([236., 186, 112]), rgb); a = np.where(water > 0, ref, a); a[a < .012] = 0
    wn = .10 * g(lit, 2.4) + .06 * g(lit, 12); lg = sum(.40 * np.exp(-np.hypot((X - x) / 1.3, (Y - y) / 1.2) / (2.6 + h / 30.)) + .09 * np.exp(-np.hypot(X - x, Y - y) / (.36 * h)) for (x, y), (_, _, h) in zip(heads.values(), R.LAMPS)); fh = .05 * g(e, 9) + .07 * g(e, 36)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 206, 150] + lg[..., None] * [255, 214, 152]) / s, ga * 255]); return w, l, lm, per, heads, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/plock-wzgorze-tumskie')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, heads, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in heads[n]], mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', sum(v['mask_pixels'] == 0 for v in per.values()), 'empty', rep['lamps'])

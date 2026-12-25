#!/usr/bin/env python3
"""Czestochowa, Jasna Gora LIGHT: window panes, warm floodlight on the Lubomirski Gate and walls, cooler light on the tower and its openings, light from the courtyard through the arch, soft glow. Registered to BASE V2.

The arrangement is the project's own: no openable night photo of this view was found. No lamps stand in the frame, so there is no lamps_mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_czestochowa_base_v2 as R

FOOT = np.interp(X, *R.FOOT); D = R.DY
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# outline, group, level; 'open' are dark openings of the tower lit from inside
WIN = [(box(837.5, 664.5, 858, 699), 'monastery', .72), (box(965.5, 670.5, 983.2, 708.7), 'monastery', 0), (box(1027.5, 673, 1043.8, 710.5), 'monastery', .64), (box(1093, 680, 1109, 713.7), 'monastery', .70), (box(1067.5, 677, 1071, 712), 'monastery', 0),
       (box(839.5, 594, 850.7, 611.5), 'dormer', 0), (box(918.5, 600, 928.3, 617.5), 'dormer', .60), (box(760, 587, 769.5, 605), 'dormer', 0), (box(1487, 670, 1496, 682), 'dormer', 0),
       (box(1265, 717, 1279.5, 730), 'fence', 0), (box(1399, 746.5, 1414, 772), 'fence', .62), (box(1507, 743, 1518, 771), 'fence', .55),
       (box(458, 760.5, 463.2, 781), 'court', .75), (box(475.8, 762, 479.4, 782), 'court', .75), (box(573, 759, 580.8, 784.5), 'court', .70), (box(396.4, 754, 399.6, 777), 'court', .6),
       (box(1171, 351, 1188, 383), 'open', .80), (box(1127, 356, 1139, 385), 'open', .80), (box(1155, 387, 1208, 402), 'open', .70), (box(1154, 426, 1216, 459), 'open', .85), (box(1108, 428, 1149, 465), 'open', .85), (box(1181, 588, 1193, 608), 'tower', 0), (box(1127, 594, 1133, 612), 'tower', 0)]


def windows(c, back):
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for i, (p, k, v) in enumerate(WIN):
        a = area(p) * back; warm = ndi.gaussian_filter(c[..., 0] / np.maximum(c[..., 1], 1), .3); a = a * (ss(172, 142, lu) if k == "monastery" else ss(112, 78, lu)) * (1 if k == 'open' else ss(1.62, 1.38, warm)); m = np.maximum(m, a); lit = np.maximum(lit, a * v); x, y = [q[0] for q in p], [q[1] for q in p]
        per[f'{k}_{i + 1}'] = dict(level=v, bbox_xyxy=[max(int(min(x)) - 1, 0), int(min(y)) - 1, min(int(max(x)) + 2, W), int(max(y)) + 2], mask_pixels=int((a > .5).sum()))
    return m, lit, per


def build(base, pl):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; w, lit, per = windows(c, pl['back']); _, own, z = R.build(); gate, bars, hole, tw = (z[k].astype(float) for k in ('gate', 'bars', 'hole', 'tower')); main, front, back = pl['main'], pl['front'], pl['back']; tw = tw * back; h = np.clip(FOOT - Y, 0, None); wall = main * (1 - gate) * (1 - bars)
    beams = np.maximum.reduce([np.exp(-((X - x) / (20 + .12 * h)) ** 2) for x in (248, 306, 376, 628, 700, 752)]); st = gate * (Y < 455) * ((Y < 335) | (abs(X - 314) < 34) | (abs(X - 696) < 34)); e = gate * (.24 + .24 * np.exp(-(h / 220) ** 1.5) + .30 * beams * np.exp(-(h / 260) ** 1.4) + .30 * np.exp(-(((X - 503) / 130) ** 2 + ((Y - 440) / 75) ** 2))); e = np.maximum(e, st * .74)
    e = e + wall * (.18 + .34 * np.exp(-(h / 80) ** 1.4) * np.maximum.reduce([np.exp(-((X - x) / 62) ** 2) for x in (46, 211, 779, 920, 1050, 1172, 1330, 1480, 1620)]))
    soff = gate * ndi.maximum_filter(hole, (31, 27)) * (Y < 700); e = np.maximum(e, .62 * g(soff, 4) * gate); right = ss(1148, 1156, X); t = tw * (.50 + .20 * np.exp(-((Y - 610) / 90) ** 2) + .20 * np.exp(-((Y - 420) / 60) ** 2) - .12 * (1 - right)) * np.where(Y < 335, .85 * ss(60, 210, Y) + .15, 1)
    court = back * hole * (.30 + .30 * np.exp(-((X - 488) / 70) ** 2) * ss(620, 720, Y)); mon = back * (1 - hole) * (1 - tw) * (.13 + .20 * np.exp(-np.clip(760 - Y, 0, None) / 70)) * (Y < 815); v = ndi.gaussian_filter1d(g(lu, .7), 1.2, axis=0, order=1); mod = np.clip(1 + .02 * v, .78, 1.18); f = np.clip(e * mod, 0, .90) * al; t = np.clip(t * mod, 0, .88) * al
    tone = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); wl = tone([1.18, 1.0, .72], [10, 6, 0]); wl[..., 1] = np.minimum(wl[..., 1], .88 * wl[..., 0]); tl = tone([1.08, 1.0, .82], [10, 8, 4]); d = np.clip(Y - FOOT, 0, None)
    spill = np.exp(-(((X - 495) / (95 + 1.6 * d)) ** 2)) * np.exp(-d / 60); gr = front * (1 - np.exp(-(.55 * spill + .24 * np.exp(-d / 26) + .06))); parts = [(f, wl), (t, tl), (np.clip(court * mod, 0, .8), wl), (np.clip(mon * mod, 0, .6), tl), (gr, tone([1.24, 1.05, .72], [12, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .85 * w) * al; a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11); fh = .05 * g(f, 14) + .05 * g(f + t, 42); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh); ga = np.clip(ga - .010, 0, None); s = np.maximum(wn + fh, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 210, 150]) / s, ga * 255]); return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/czestochowa-jasna-gora')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))

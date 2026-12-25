#!/usr/bin/env python3
"""Slupsk New Town Hall LIGHT: windows of the town hall and houses, clock face, two candelabra with three globes, two lanterns at the portal, floodlight on the town hall, lamp light on walls, turf and paving, soft glow. Registered to BASE V2.

Which windows are lit, the floodlight and the places of the candelabra are our own; lamps with globes and lanterns beside the portal are seen on the reference photo.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_slupsk_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

GLOBES = [g for q in R.LAMPS for g in R.globes(*q)]; PORTAL = [(846, 757.5), (910, 757.5)]; CLOCK = (878, 383)
DARK = ('cellar', 'left_ground_2', 'centre_first_2', 'centre_first_5', 'centre_second_1', 'centre_second_4', 'right_first_2', 'right_ground_1', 'left_second_2', 'left_first_1', 'tower_2', 'shop_1', 'hall_top')


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; rng = np.random.default_rng(77); w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    def add(n, a, v, bb): nonlocal w, lit; w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[int(q) for q in bb], mask_pixels=int((a > .5).sum()))
    for n, p in ex['windows']: x, y = zip(*p); a = area(p) * main * np.clip(ex['glass'] * 1.15, 0, 1); a[a < .15] = 0; add(n, a, 0 if any(d in n for d in DARK) else round(float(rng.choice([.66, .72, .78, .84])), 2), (np.floor(min(x)), np.floor(min(y)), np.ceil(max(x)), np.ceil(max(y))))
    hm = R.houses('windows')[1] * back; hm[hm < .2] = 0; lab, k = ndi.label(ndi.binary_closing(hm > .3, np.ones((5, 4))))
    for i, b in enumerate(ndi.find_objects(lab)):
        a = hm * (ndi.binary_dilation(lab == i + 1)); q = (b[1].start - 1, b[0].start - 1, b[1].stop + 1, b[0].stop + 1); q = (max(q[0], 0), max(q[1], 0), min(q[2], W), min(q[3], H))
        if (a > .5).sum() >= 12: add(f'house_{i + 1}', a, round(float(rng.choice([.6, .68, .76])), 2) if rng.random() < .42 else 0, q)
    tot = np.maximum.reduce([hm * 0, w]); w = tot; l = np.clip(ex['bulb'], 0, 1) * np.maximum(front, main); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3); rise = np.clip(812 - Y, 0, None); tw = main * (X > 806) * (X < 985) * (Y < 440); roof = main * np.clip(ex['tile'], 0, 1); copper = main * ss(2, 14, c[..., 1] - c[..., 0]); blind = np.clip(ex['stone'], 0, 1) * main; panel = main * (lu > 165) * (X > 560) * (X < 806) * (Y > 524) * (Y < 669)
    e = main * (.50 * np.exp(-rise / 250.) + .14 * np.exp(-rise / 40.) + .07) * (1 + .12 * np.cos((X - 826) / 21.)); e = np.where(tw > 0, main * (.20 + .30 * np.exp(-((Y - 330) / 90.) ** 2) + .14 * np.exp(-((Y - 200) / 40.) ** 2)), e); e = e * (1 - .55 * roof); e = np.where((X > 949) & (X < 985) & (tw > 0) & (Y < 400), e * .5, e); e = np.maximum(e, copper * (Y < 184) * .34); e = np.maximum(e, main * (Y < 588) * (X > 950) * .24 * np.exp(-np.clip(588 - Y, 0, None) / 200.)); e = e * (1 - .34 * blind * ss(120, 160, lu)) * (1 - .10 * panel)
    clock = np.clip(1.5 - np.hypot(X - CLOCK[0], Y - CLOCK[1]) / 25.5 * 1., 0, 1) * (np.hypot(X - CLOCK[0], Y - CLOCK[1]) < 25); e = np.maximum(e, clock * .62)
    d = [np.hypot(X - x, (Y - y) * .85) for x, y in GLOBES]; dp = [np.hypot(X - x, Y - y) for x, y in PORTAL]; e = np.maximum(e, main * np.clip(sum(.11 * np.exp(-(q / 95.) ** 1.4) for q in d) + sum(.50 * np.exp(-(q / 34.) ** 1.3) for q in dp) + .30 * np.exp(-rise / 250.), 0, .8)); e = np.clip(e * hp, 0, .84)
    bk = back * (.10 + .26 * np.exp(-np.clip(806 - Y, 0, None) / 45.)); warm = lambda q, b: (lambda z: z * np.minimum(1, 246 / np.maximum(z[..., :1], 1)))(c * q + b)
    pool = sum(np.exp(-(((X - x) / 165) ** 2 + ((Y - f - 2) / 26.) ** 2)) for x, f, _ in R.LAMPS); spill = .46 * np.exp(-np.clip(Y - 812, 0, None) / 26.) * ss(360, 470, X) * ss(1290, 1190, X); lampm = np.clip(ex['lamp'], 0, 1); gr = front * (1 - lampm) * (1 - np.exp(-(.95 * pool + spill + .07 + .10 * np.exp(-((X - 836) / 520.) ** 2)))) * hp; iron = lampm * front * (1 - l) * (.05 + .55 * np.exp(-np.minimum.reduce(d) / 22.))
    parts = [(e, warm([1.18, .98, .68], [10, 5, 0])), (np.clip(bk * hp, 0, .7), warm([1.14, .98, .70], [8, 4, 0])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .72], [10, 6, 0])), (np.clip(iron, 0, .7), warm([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.30 * np.exp(-q / 8.) + .07 * np.exp(-q / 30.) for q in d) + sum(.22 * np.exp(-q / 5.) + .05 * np.exp(-q / 18.) for q in dp); fh = .05 * g(e, 9) + .05 * g(e, 36)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 204, 142] + lg[..., None] * [255, 220, 164]) / s, ga * 255]); return w, l, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/slupsk-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    lamps = {f'candelabrum_{i // 3 + 1}_globe_{i % 3 + 1}': dict(center_xy=[round(float(q), 1) for q in g], foot_xy=list(R.LAMPS[i // 3][:2])) for i, g in enumerate(GLOBES)} | {f'portal_{i + 1}': dict(center_xy=list(g)) for i, g in enumerate(PORTAL)}
    for v in lamps.values(): v['mask_pixels'] = int(((l > .5) & (np.hypot(X - v['center_xy'][0], Y - v['center_xy'][1]) < 10)).sum())
    if a.report: a.report.write_text(json.dumps({'windows': per, 'lamps': lamps, 'surface_alpha_max': int(sf[..., 3].max())}))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', lamps)

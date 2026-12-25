#!/usr/bin/env python3
"""Legnica Herring Houses LIGHT: windows, two lanterns of the street lamp, warm arcades, soft light from the pavement up the eight fronts, lamp light on the grey neighbour and the paving, soft glow. Registered to BASE V2.

The arrangement is the project's own; it was not compared with a night photograph (Wikimedia answered 429).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_legnica_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

bx = lambda f, q: [R.F(p) for p in R.box(f, *q)]
LEVEL = {(1, 1): .74, (1, 2): .68, (2, 0): .7, (2, 3): .78, (3, 1): .66, (3, 2): .76, (4, 0): .72, (4, 3): .7, (5, 2): .78, (5, 3): .74, (5, 1): .62, (6, 0): .7, (6, 3): .76, (7, 1): .68, (7, 2): .74, (8, 0): .62, (8, 2): .72, (8, 3): .78}
ATTIC = {2: .6, 4: .66, 8: .58}; LUN = {6: .62}
WIN = []
for _h in R.HOUSES:
    _i, _f = _h['id'], _h['f']; WIN += [(f'house{_i}_{("upper", "lower")[n // 2]}_{n % 2 + 1}', bx(_f, g), LEVEL.get((_i, n), 0), 2) for n, (_, g) in enumerate(_h['win'])]
    if 'attic' in _h: WIN.append((f'house{_i}_attic', bx(_f, _h['attic'][1]), ATTIC.get(_i, 0), 2))
    if 'lunette' in _h: _x, _y, _a, _b = _h['lunette']; WIN.append((f'house{_i}_lunette', [R.F(_f(*q)) for q in R.arc(_x, _y, _a, _b)], LUN.get(_i, 0), 2))
WIN += [(f'neighbour_{n + 1}', bx(R.D, q), (0, .66, 0, .72, .6, 0, 0, .74, .7, .5)[n], 2) for n, q in enumerate(R.NEIGH)]
WIN += [(f'{n}_{k + 1}', bx(f, q) if not a else [R.F(f(*t)) for t in R.arc((q[0] + q[2]) / 2, q[1] + ((q[2] - q[0]) / 2), (q[2] - q[0]) / 2, (q[2] - q[0]) / 2)] + [R.F(f(q[2], q[3])), R.F(f(q[0], q[3]))], {'theatre_arch': .5, 'tower_right': 0, 'pink': (0, .66, 0, .7)[max(k - 13, 0) % 4]}.get(n, 0), 1) for k, (n, f, q, a) in enumerate(R.BACKWIN)]
HEADS = {k: R.F(R.LAMP[k]) for k in ('left', 'right')}; ARCH = [(R.F(h['f']((h['arch'][0] + h['arch'][1]) / 2, h['arch'][2])), (h['arch'][1] - h['arch'][0]) / 8 * R.Q) for h in R.HOUSES]


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, p, v, o in WIN:
        a = area(p) * pl['main' if o == 2 else 'back'] * ss(.15, .75, ex['glass']); x, y = zip(*p)
        if (a > .5).sum() < 5: continue                                            # hidden or outside the frame
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), max(int(np.floor(min(y))), 0), min(int(np.ceil(max(x))), W), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    bulb = ss(.3, .9, ex['bulb']) * pl['front']; lm = {n: bulb * (np.hypot(X - x, Y - y) < 22) for n, (x, y) in HEADS.items()}; l = np.maximum(*lm.values()); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3); h = ex['house']; row = (h >= 1) & (h <= 8); vault = ex['vault']
    r = np.clip(R.FOOT - Y, 0, None); wob = 1 + .10 * np.cos((X - 340) / 161. * 2 * np.pi); e = np.where(row, (.56 * np.exp(-(r / 330.) ** 2) + .18 * np.exp(-r / 46.)) * wob, 0) * pl['main'] * (1 - .8 * ex['tile']) * (1 - vault)
    va = np.zeros((H, W)); spill = np.zeros((H, W))
    for (x, y), d in ARCH: q = np.hypot((X - x) / (d * .62), (Y - y - 26) / 78.); va = np.maximum(va, .26 + .58 * np.exp(-q ** 1.6)) * 1.; spill = spill + np.exp(-((X - x) / (d * .55 + .5 * np.clip(Y - R.FOOT, 0, None))) ** 2) * .46 * np.exp(-np.clip(Y - R.FOOT, 0, None) / 24.)
    va = va * vault * pl['main']; d = {n: np.hypot(X - x, (Y - y) * .9) for n, (x, y) in HEADS.items()}; near = lambda k: sum(.52 * np.exp(-(q / k) ** 1.3) for q in d.values()); nb = pl['main'] * ((h == 9) | (h == 0)) * (.05 + near(125.) + .12 * np.exp(-r / 60.)) + near(100.) * row * (1 - vault)
    bk = pl['back'] * (.045 + .12 * np.exp(-np.clip(430 - Y, 0, None) / 120.) * (Y < 520)); fx, fy = R.F(R.LAMP['foot']); pool = 1.0 * np.exp(-(((X - fx - 20) / 190.) ** 2 + ((Y - fy) / 40.) ** 2)); st = ex['street'] * pl['front']; gr = st * (1 - np.exp(-(1.05 * pool + spill + .16 * np.exp(-np.clip(Y - R.FOOT, 0, None) / 60.) + .05))) * hp
    iron = ex['iron'] * pl['front'] * (1 - l) * (.05 + .5 * np.exp(-np.minimum(*d.values()) / 24.)) * hp; k = lambda a, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * a + b)
    parts = [(np.clip(e * hp, 0, .8), k([1.12, 1.01, .82], [9, 6, 2])), (np.clip(va * hp, 0, .92), k([1.95, 1.50, .98], [20, 11, 2])), (np.clip(nb * hp, 0, .7), k([1.14, .99, .72], [9, 5, 0])), (np.clip(bk * hp, 0, .5), k([1.05, .97, .82], [6, 4, 2])), (np.clip(gr, 0, .8), k([1.16, 1.0, .74], [10, 6, 0])), (np.clip(iron, 0, .7), k([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.46 * np.exp(-np.hypot((X - x) / 1.5, (Y - y) / 1.4) / 6.) + .13 * np.exp(-np.hypot(X - x, Y - y) / 30.) for x, y in HEADS.values()); fh = .05 * g(e, 9) + .05 * g(e, 36) + .10 * g(va, 9); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]
    return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 218, 172] + lg[..., None] * [255, 218, 160]) / s, ga * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/legnica-kramy-sledziowe')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255]); b = [v['bbox_xyxy'] for v in per.values()]
    print('overlap', [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in HEADS[n]], mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', rep['lamps'])

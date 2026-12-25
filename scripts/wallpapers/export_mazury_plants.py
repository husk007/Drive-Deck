#!/usr/bin/env python3
"""Mazury SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. The project's own master, no outside pixels.

ground_<season>: reeds of both banks, young reeds along the waterline and the reed islands with their short broken reflection, each with its own alpha.
crowns_<season>_back: broadleaved trees and pines of the two headlands and of the far shore, seen as a wood; no single trunk can be made out from here.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_mazury_base_v2 as R
from repair_mazury_base_v2 import BEDS, H, L, SPOTS, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(r):
    c = r['far'][..., :3].astype(float); lu = c @ L; back = r['occ']['back'] * (1 - r['occ']['main']); e = g(c[..., 1] - (c[..., 0] + c[..., 2]) / 2, (.8, 1.2)); haze = ss(26, 6, e); leafy = back * ss(56, 82, g(lu, (.6, .8))) * ss(6, 13, e); far = back * ss(9, 5, e) * .8
    p = over(np.dstack([np.zeros((H, W, 3)), np.zeros((H, W))]), r['beds'].astype(float)); p = over(p, np.dstack([r['blade'], r['reed']]).astype(float)); f = p[..., :3]
    return dict(c=c, lu=lu, back=back, leafy=leafy, pine=back * (1 - leafy), haze=haze, reed=p[..., 3], blade=f, green=ss(4, 20, f[..., 1] - (f[..., 0] + f[..., 2]) / 2), beds=r['beds'][..., 3].astype(float))


def tint(c, col, keep, gain): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1) * 255])


def layers(z):
    u, t = ss(-1, 1.2, noise((2, 7), 71)), ss(-1, 1, noise((14, 3), 72)); k = 1 - .55 * z['haze']; out = {}
    leaf = dict(spring=(mix((132, 166, 74), (150, 172, 92), u), .30, 1.18), summer=(mix((92, 126, 58), (100, 132, 70), u), .55, 1.0), autumn=(mix((186, 138, 58), (170, 108, 54), u), .22, 1.10), winter=(mix((118, 104, 88), (104, 98, 90), u), .16, .92)); pine = dict(spring=((84, 108, 62), .55, 1.02), summer=((76, 100, 58), .7, 1.0), autumn=((82, 98, 60), .5, .98), winter=((76, 90, 72), .5, .94))
    reed = dict(spring=(mix((138, 164, 74), (168, 162, 92), t), .30, 1.14), summer=(mix((98, 128, 60), (118, 136, 66), t), .72, 1.0), autumn=(mix((190, 152, 80), (164, 132, 66), t), .22, 1.22), winter=(mix((186, 162, 118), (160, 138, 102), t), .16, 1.28)); dry = dict(spring=(.55, 1.04), summer=(1., 1.), autumn=(.65, 1.02), winter=(.35, 1.04))
    for s in SEASONS:
        a, b = (tint(z['c'], *q) for q in (leaf[s], pine[s])); b = blend([(z['leafy'] * k * .92, a), (z['pine'] * k * .75, b)]); col, keep, gain = reed[s]; w = z['green'][..., None]; f = tint(z['blade'], col, keep, gain) * w + tint(z['blade'], (178, 150, 106), *dry[s]) * (1 - w); out[s] = (b, np.dstack([f, z['reed'] * 255]))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-mazury')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); n = {s: [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'ground_{s}.png')] for s, (b, f) in layers(z).items()}; an = []; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m)); big = (z['reed'] > .3) & (Y > 530)
    for i, side, m in (('reeds_left', 'trzcinowisko na lewym brzegu', big & (X < 372)), ('reeds_right', 'trzcinowisko na prawym brzegu', big & (X > 1205))): an.append(dict(id=i, kind=side, plane='front', bbox_xyxy=bx(m), pixels=int(m.sum())))
    for i, (k, x, y, s, _) in enumerate(SPOTS, 1): an.append(dict(id=f'young_reed_{i}', kind='młoda trzcina przy linii wody', plane='front', foot_xy=[x, y], scale=s))
    for i, (x0, x1, y, d) in enumerate(BEDS, 1): an.append(dict(id=f'reed_island_{i}', kind='trzcinowisko na wodzie', plane='main', waterline_y=y, x_range=[max(x0, 0), min(x1, W)]))
    for q, kind in (('leafy', 'drzewa liściaste na dalekich brzegach'), ('pine', 'sosny na dalekich brzegach')): m = z[q] > .3; an.append(dict(id=q, kind=kind, plane='back', bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=len(an)), ensure_ascii=False))

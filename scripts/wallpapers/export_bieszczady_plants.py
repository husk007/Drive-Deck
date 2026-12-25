#!/usr/bin/env python3
"""Bieszczady, Polonina Carynska SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. CC BY-SA 4.0 (photo by Pudelek), forest grain and turf are the project's own.

crowns_<season>_back: beech forest and mountain meadows beyond the valley (between BASE back and the far fog).
ground_<season>: grasses, bilberry and green turf of the spur and of the near ridge, and the bed of broad-leaved herbs exactly where the photo shows it (none in winter).
Colour changes, light and dark stay. No tree or shrub stands on the ridge, so there is no front crown layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bieszczady_base_v2 as R
from repair_bieszczady_base_v2 import H, L, W, X, Y, g, noise, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(r):
    c = r['base'][..., :3].astype(float); lu = c @ L; near = r['occ']['main'].astype(float); front = r['occ']['front'].astype(float); fc = r['far'][..., :3].astype(float); fl = fc @ L; back = r['occ']['back'].astype(float); up = Y - r['crest']
    clear = 1 - ss(.15, .75, r['depth']); yel = g((fc[..., 0] + fc[..., 1]) / 2 - fc[..., 2], 2); past = back * ss(13, 18, yel) * ss(345, 300, Y) * ss(300, 420, X) * ss(900, 800, X) * clear; wood = np.clip(r['wood'] * ss(1.0, .5, r['depth']), 0, 1) * (1 - past) * back; mid = back * clear * (1 - wood) * (1 - past)
    rg, wm = c[..., 0] - c[..., 1], (c[..., 0] + c[..., 1]) / 2 - c[..., 2]; stone = np.zeros((H, W))
    for x0, y0, x1, y1 in ((1610, 690, 1672, 770), (768, 670, 822, 712), (1210, 572, 1470, 660), (640, 850, 712, 900)): k = np.zeros((H, W)); k[y0:y1, x0:x1] = 1; stone = np.maximum(stone, g(k, 3) * ss(16, 7, g(wm, 1.5)))
    stone = g(ndi.grey_opening(stone, (5, 7)), .8) * near; t = near * (1 - stone); green = t * ss(1.5, -5, g(rg, 1.2)); red = t * (1 - green) * ss(12, 24, g(rg, 1.6)); gold = t * (1 - green) * (1 - red) * ss(70, 104, g(lu, .8)); moss = t * (1 - green) * (1 - red) * (1 - gold)
    return dict(c=c, lu=lu, fc=fc, fl=fl, near=near, front=front, back=back, up=up, wood=wood, pasture=past, mid=mid, stone=stone, green=green, red=red, gold=gold, moss=moss, turf=near, herb=r['herb'].astype(float), photo=r['photo'].astype(float), depth=r['depth'])


def tint(c, col, keep=.3, gain=1.):
    l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts):
    w = sum(p[0] for p in parts); o = sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None]; return np.dstack([o, np.clip(w, 0, 1) * 255])


def layers(z):
    u, v, t = ss(-1, 1.2, noise((10, 26), 71)), ss(-1.1, 1.1, noise((3, 4), 72)), ss(-1, 1, noise((3, 5), 73)); s3 = ss(-.8, .8, noise((9, 16), 74)); C = lambda *q: np.broadcast_to(np.array(q, float), (H, W, 3)); out = {}
    leaf = dict(spring=(mix((112, 146, 78), (134, 156, 90), t), 1.12), summer=(mix((86, 112, 76), (96, 118, 76), t), 1.0), autumn=(mix(mix((176, 124, 70), (156, 100, 62), t), (160, 142, 82), ss(-1.6, 1.8, noise((5, 8), 78) + .7 * noise((26, 60), 79) + 1.2 * ss(330, 560, Y) - .9)), 1.10), winter=(mix((120, 108, 104), (108, 100, 100), t), 1.04))
    past = dict(spring=(C(136, 144, 84), 1.06), summer=(C(118, 138, 74), 1.02), autumn=(C(178, 142, 84), 1.08), winter=(C(152, 136, 108), 1.0)); mid = dict(spring=(C(112, 134, 98), 1.04), summer=(C(96, 122, 92), 1.0), autumn=(C(148, 120, 84), 1.04), winter=(C(122, 118, 114), 1.0))
    green = dict(spring=(mix((116, 146, 68), (104, 138, 62), u), 1.14), summer=(mix((88, 128, 58), (100, 134, 62), u), 1.06), autumn=(mix((150, 134, 66), (126, 118, 60), u), 1.06), winter=(mix((128, 118, 88), (114, 108, 84), u), 1.0))
    red = dict(spring=(mix((124, 138, 72), (136, 116, 74), u), 1.10), summer=(mix((88, 118, 60), (106, 118, 62), u), 1.04), autumn=(mix((168, 104, 58), (150, 84, 54), v), 1.14), winter=(C(116, 94, 82), 1.0))
    gold = dict(spring=(mix((158, 152, 98), (134, 150, 78), v), 1.0), summer=(mix((128, 146, 74), (156, 152, 90), v), 1.0), autumn=(mix((198, 156, 88), (188, 138, 72), v), 1.05), winter=(mix((178, 158, 122), (160, 142, 112), v), 1.0))
    moss = dict(spring=(mix((120, 138, 70), (110, 136, 66), u), 1.12), summer=(mix((90, 120, 58), (102, 126, 62), u), 1.06), autumn=(mix((142, 118, 66), (152, 100, 58), s3), 1.04), winter=(mix((118, 110, 84), (104, 100, 80), u), .98))
    herb = dict(spring=(mix((122, 156, 62), (104, 146, 58), t), .12, 1.02), summer=(mix((86, 132, 50), (100, 138, 54), t), .42, 1.0), autumn=(mix((178, 142, 58), (142, 96, 50), ss(-.6, .9, noise((5, 7), 76))), .22, 1.02))
    k = .92 * (1 - .55 * ss(0, .6, z['depth']))
    for s in SEASONS:
        b = blend([(z['wood'] * k, tint(z['fc'], leaf[s][0], .10 if s == 'autumn' else .26, leaf[s][1])), (z['pasture'] * k, tint(z['fc'], past[s][0], .25, past[s][1])), (z['mid'] * k * .8, tint(z['fc'], mid[s][0], .3, mid[s][1]))]); b[..., 3] *= 1 - ss(.0, .02, z['near'] - .98)
        f = blend([(z[n] * .94, tint(z['c'], d[s][0], .22, d[s][1])) for n, d in (('green', green), ('red', red), ('gold', gold), ('moss', moss))])
        if s in herb:
            q = tint(z['photo'], herb[s][0], herb[s][1], herb[s][2]); e = np.clip(z['herb'], 0, 1); a0 = f[..., 3] / 255; a = e + a0 * (1 - e); f = np.dstack([(q * e[..., None] + f[..., :3] * (a0 * (1 - e))[..., None]) / np.maximum(a, 1e-4)[..., None], a * 255])
        out[s] = (b, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-bieszczady')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); n = {s: [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'ground_{s}.png')] for s, (b, f) in layers(z).items()}; an = []
    for k, kind, pl in (('wood', 'las bukowy na stoku za doliną', 'back'), ('pasture', 'łąki na grzbiecie za doliną', 'back'), ('mid', 'dalsze zalesione stoki', 'back'), ('green', 'zielona darń', 'main+front'), ('red', 'borówczysko', 'main+front'), ('gold', 'wysokie trawy', 'main+front'), ('moss', 'niska darń', 'main+front'), ('herb', 'szerokolistne byliny (bez zimy)', 'front')):
        m = z[k] > min(.5, .5 * z[k].max()); ys, xs = np.nonzero(m); an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=an), ensure_ascii=False))

#!/usr/bin/env python3
"""Mazowsze TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. Everything comes from the project's own master.

trunks_front: six pollard willows: boles and heads of the master, the thick withies of the first tree, and all withies drawn along the direction of the wood seen in the master.
trunks_back: two bare field willows by the track.
crowns_<season>_front: leaves of the six willows (none in winter); crowns_<season>_back: far tree line, far fields, leaves of the field willows.
ground_<season>: field, verge, herbs and dry stalks, the grass strip of the track; white flowers in spring and summer.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from scipy import ndimage as ndi
import repair_mazowsze_base_v2 as R
from export_pomorskie_plants import blend, hues, mix, save, tint
from repair_mazowsze_base_v2 import H, L, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')


def trunks(r): t = over(np.dstack([r['wood_c'], r['wood']]).astype(np.float32), np.dstack([r['bole_c'], r['bole']]).astype(np.float32)); t[..., 3] *= 255; b = r['far_w'].copy(); b[..., 3] *= 255; return t, b


def zones(r):
    B = r['base'][..., :3].astype(float); al = r['base'][..., 3] / 255.; s = g(B, (.8, .8, 0)); ex, rb, lu = s[..., 1] - s[..., 0], s[..., 0] - s[..., 2], g(B @ L, .8); wood_ = ss(627, 620, Y - 9 * ss(700, 600, X)) * np.maximum(ss(140, 126, g(B @ L, 1.2)), ss(700, 660, X)); soil = g(R.poly(R.TRACK), 3) * ss(-1, -7, g(ex, 1.2)); soil = np.clip(g(soil, .8) * 1.25, 0, 1) * (Y > 636)
    z = dict(B=B, al=al, wood=wood_ * al, soil=soil); v = al * (1 - wood_) * (1 - soil); z['far'] = v * ss(652, 636, Y) * ss(-9, 6, X * 0 + 1); v = v - z['far']; z['straw'] = v * ss(7, -4, g(ex, .8)) * ss(28, 40, rb); z['herb'] = (v - z['straw']) * ss(74, 58, lu); z['grass'] = (v - z['straw'] - z['herb']).clip(0); z['veg'] = v; return z


def fuller(leaf, col, bole):
    """Summer: the same leaves once more, shifted, behind the first ones."""
    o = np.zeros((H, W, 4), np.float32); src = np.dstack([col * leaf[..., None], leaf]).astype(np.float32)
    for dx, dy, sh in ((6, 58, .62), (-9, 44, .66), (15, 31, .70), (17, -6, .72), (-14, 17, .78), (9, 15, .84), (-11, -5, .90), (6, -4, .95)):
        s = np.clip((640 - Y) / 420, .12, 1).astype(np.float32); s = s * np.interp(X, [0, 600, 900, 1230], [1, .8, .5, .3]).astype(np.float32) / np.maximum(s, .5) * 1.0; v = cv2.remap(src, X - dx * s, Y - dy * s, cv2.INTER_LINEAR); a = v[..., 3] * (1 - bole); o = over(o, np.dstack([v[..., :3] / np.maximum(v[..., 3:], .02) * sh, a]))
    return over(o, np.dstack([col, leaf]).astype(np.float32))


def layers(z, r):
    out = {}; u, t = ss(-1, 1.2, noise((3, 5), 71)), ss(-1, 1, noise((7, 22), 72)); q = ss(-1.2, 1.2, noise((12, 16), 73)); B = z['B']; lf, lc = r['leaf'], r['leaf_c'];
    wood = dict(spring=(mix((108, 136, 84), (124, 144, 92), u), .5, 1.06), summer=(mix((80, 106, 78), (92, 116, 82), u), .8, .98), autumn=(mix((152, 122, 76), (116, 116, 84), np.clip(q * .7 + u * .3, 0, 1)), .3, 1.06), winter=(mix((116, 109, 103), (102, 100, 98), u), .2, .92))
    far = dict(spring=((134, 160, 82), .5, 1.0), summer=((166, 164, 104), .7, 1.0), autumn=((152, 136, 94), .35, .92), winter=((140, 130, 104), .3, .90))
    grass = dict(spring=(mix((104, 146, 56), (124, 154, 68), t), .55, 1.04), summer=(mix((104, 132, 56), (124, 138, 64), t), .62, .98), autumn=(mix((154, 132, 74), (128, 122, 64), t), .16, .96), winter=(mix((140, 122, 90), (124, 110, 80), t), .10, .92)); straw = dict(spring=((158, 150, 100), .8, 1.0), summer=((176, 158, 100), .7, 1.0), autumn=((172, 144, 92), .5, .98), winter=((158, 140, 108), .35, .96))
    herb = dict(spring=((82, 124, 46), .6, 1.1), summer=((72, 100, 44), .7, 1.0), autumn=((126, 98, 56), .15, 1.15), winter=((110, 90, 68), .1, 1.15)); worn = np.maximum(ss(-1.3, .1, noise((1.5, 1.9), 83) + .7 * noise((9, 12), 84)), .12); lw = lc
    full = fuller(lf, lc, np.clip(g(r['bole'], 1.5) * 1.3, 0, 1) * ss(0, 1, .9)); leaf = dict(spring=(lf, tint(lc, mix((136, 160, 66), (156, 172, 78), q), .8, 1.03)), summer=(full[..., 3], tint(full[..., :3].astype(float), mix((90, 116, 46), (112, 130, 58), q), .38, .92)), autumn=(lf * worn, tint(lc, hues((138, 140, 58), (196, 168, 62), (188, 138, 54), np.clip(.7 * q + .3 * u, 0, 1)), .15, 1.12)))
    fa = r['far_t']
    for s in SEASONS:
        b = blend([(z['wood'] * .94, tint(B, *wood[s])), (z['far'] * .92, tint(B, *far[s]))])
        c = None
        if s in leaf:
            a, k = leaf[s]; c = np.dstack([k, a * 255]); fl = tint(r['far_c'].astype(float), {'spring': (128, 146, 82), 'summer': (92, 114, 70), 'autumn': (170, 144, 76)}[s], .35, 1.05); o = over(np.dstack([b[..., :3], b[..., 3] / 255.]), np.dstack([fl, fa * (.75 if s == 'spring' else 1. if s == 'summer' else .7)])); o[..., 3] *= 255; b = o
        f = blend([(z['straw'] * .95, tint(B, *straw[s])), (z['grass'] * .95, tint(B, *grass[s])), (z['herb'] * .95, tint(B, *herb[s])), (z['far'] * .92, tint(B, *far[s]))])
        if s in ('spring', 'summer'): o = over(np.dstack([f[..., :3], f[..., 3] / 255.]), np.dstack([r['raw'], r['flower'] * (1 if s == 'spring' else .6)])); o[..., 3] *= 255; f = o
        f[..., 3] *= r['occ']['main'] > .02; b[..., 3] *= 1 - ndi.binary_erosion(r['occ']['main'] > .98, iterations=4); out[s] = (b, c, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-mazowsze')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); z = zones(r); tf, tb = trunks(r); n = {'trunks': [save(tb, a.out / 'trunks_back.png'), save(tf, a.out / 'trunks_front.png')]}; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m))
    for s, (b, c, f) in layers(z, r).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(c, a.out / f'crowns_{s}_front.png') if c is not None else None, save(f, a.out / f'ground_{s}.png')]
    an = [dict(id=f'willow_{i + 1}', kind='głowiasta wierzba', layer='trunks_front.png', plane='main', head_xy=list(R.HEADS[i]), foot_xy=[int(np.mean([q[0] for q in p if q[1] > max(k[1] for k in p) - 14])), int(max(q[1] for q in p))], bole_bbox_xyxy=bx(R.poly(p) > .5)) for i, p in enumerate(R.BOLES)] + [dict(id=f'field_willow_{i + 1}', kind='głowiasta wierzba w polu', layer='trunks_back.png', plane='back', head_xy=[f[0], f[2] + 24], foot_xy=[f[0], f[3]]) for i, f in enumerate(R.FAR)]
    for k, kind, pl in (('wood', 'dalekie zadrzewienia', 'back'), ('far', 'dalekie pola', 'back + main'), ('grass', 'murawa pobocza, pola i pasa między koleinami', 'main + front'), ('straw', 'suche trawy i badyle', 'main + front'), ('herb', 'zielsko przy pniach', 'main + front')): m = z[k] > .4; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=len(an)), ensure_ascii=False))

#!/usr/bin/env python3
"""Baltyk TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. The project's own master, no outside pixels.

trunks_back: pine trunks and bare boughs seen at the edge of the forest, pixel for pixel. crowns_<season>_back: needles of the same pines and the undergrowth between the trunks.
ground_<season>: marram grass of the dunes with its own alpha, standing exactly where the master shows it; pines stay evergreen, the grass turns from green to straw.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_baltyk_base_v2 as R
from repair_baltyk_base_v2 import H, L, W, X, Y, g, noise, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(r):
    c = r['far'][..., :3].astype(float); lu = c @ L; back = r['occ']['back'].astype(float) * (1 - r['occ']['main']); up = r['up']; tall = np.maximum(r['top'] - np.argmax(back > .5, 0), 1)[None]; h = -up / tall      # 0 at the foot, 1 at the crowns
    rg = g(c[..., 0] - c[..., 1], (1.2, .5)); bark = back * ss(6, 15, rg) * ss(44, 66, g(lu, (1.5, .4))) * ss(.80, .68, h) * ss(1150, 1230, X); lab, _ = ndi.label(bark > .3, np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; bark = bark * ndi.binary_dilation(n[lab] > 14)
    low = back * (1 - bark) * ss(.30, .16, h) * ss(-6, 0, g(c[..., 1] - c[..., 0], 1)) * ss(1150, 1260, X) * ss(26, 40, lu); needle = back * (1 - bark) * (1 - low) * ss(.12, .34, h) * ss(840, 1000, X) * ss(22, 38, lu)
    fringe = r['occ']['main'] * (1 - r['grass']) * ss(5, 0, up) * ss(24, 40, g(r['near'][..., 0] * 1. - r['near'][..., 2], .8)) * ss(1000, 1100, X)
    return dict(c=c, lu=lu, back=back, bark=bark, low=low, needle=needle, grass=r['grass'].astype(float), blade=r['blade'].astype(float), fringe=fringe, near=r['near'][..., :3].astype(float))


def tint(c, col, keep, gain): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1) * 255])


def layers(z):
    u, t = ss(-1, 1.2, noise((5, 9), 71)), ss(-1, 1, noise((1.2, .8), 72)); out = {}
    needle = dict(spring=((88, 116, 56), 1.10), summer=((76, 104, 54), 1.0), autumn=((84, 98, 54), .98), winter=((76, 90, 66), .90)); low = dict(spring=((124, 160, 66), 1.34), summer=((88, 128, 56), 1.10), autumn=((178, 128, 56), 1.24), winter=((112, 96, 76), .92))
    grass = dict(spring=(mix((122, 142, 78), (154, 150, 98), t), .34, 1.06), summer=(mix((104, 122, 74), (134, 138, 86), t), .50, 1.0), autumn=(mix((174, 150, 100), (150, 126, 82), u), .34, 1.05), winter=(mix((174, 152, 112), (150, 132, 100), u), .20, 1.06)); lb = z['blade'] @ L
    for s in SEASONS:
        b = blend([(z['needle'] * .8, tint(z['c'], needle[s][0], .45, needle[s][1])), (z['low'] * .92, tint(z['c'], low[s][0], .25, low[s][1]))]); col, keep, gain = grass[s]; f = tint(z['blade'], col, keep, gain); e = tint(z['near'], col, keep, gain); f = blend([(z['grass'], f), (z['fringe'] * .85, e)]); out[s] = (b, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-baltyk')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); t = save(np.dstack([z['c'], z['bark'] * 255]), a.out / 'trunks_back.png'); n = {s: [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'ground_{s}.png')] for s, (b, f) in layers(z).items()}; an = []; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m))
    lab, k = ndi.label(ndi.binary_closing(z['bark'] > .4, np.ones((9, 1))))
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab[sl] == i; hh = sl[0].stop - sl[0].start
        if hh >= 24 and hh > 2 * (sl[1].stop - sl[1].start): xs = np.nonzero(m[-3:].any(0))[0]; an.append(dict(id=f'pine_{len(an) + 1}', kind='sosna', plane='back', trunk_foot_xy=[int(sl[1].start + xs.mean()), int(sl[0].stop - 1)], trunk_top_xy=[int(sl[1].start + np.nonzero(m[:3].any(0))[0].mean()), int(sl[0].start)]))
    lab, k = ndi.label(ndi.binary_dilation((z['grass'] > .35) & (Y > 575), np.ones((9, 25))))
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = (lab == i) & (z['grass'] > .35)
        if m.sum() > 150: an.append(dict(id=f'marram_{len(an) + 1}', kind='kępa trawy wydmowej', plane='main+front', bbox_xyxy=bx(m), pixels=int(m.sum())))
    for q, kind in (('needle', 'korony sosen'), ('low', 'podszyt na skraju lasu'), ('grass', 'trawa wydmowa razem'), ('fringe', 'trawa na tle lasu')): m = z[q] > .3; an.append(dict(id=q, kind=kind, plane='back' if q in ('needle', 'low') else 'main', bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, trunks=t, zones=an), ensure_ascii=False))

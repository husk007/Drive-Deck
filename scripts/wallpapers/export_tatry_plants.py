#!/usr/bin/env python3
"""Tatry, Morskie Oko TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2.

Everything grows where it stands in the photo of Erik Cross (CC BY 3.0): mountain grass and dwarf pine of the massif, rowans and willow shrubs of the near bank,
dwarf pine and grass between the boulders. No tree is added. The colour of the plants changes, their own light and dark stays.
crowns_<season>_back: grass and scrub of the massif (between BASE back and the far fog); crowns_<season>_front: broadleaf shrubs of the bank;
ground_<season>: dwarf pine and grass of the bank. trunks_front: fallen dry tree and bare stems on the shore. Spruces of the right slope stay evergreen in BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tatry_base_v2 as R
from repair_tatry_base_v2 import H, L, W, X, Y, g, noise, poly, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')
SHRUBS = [('willow_shore_1', [(1095, 672), (1140, 660), (1192, 684), (1190, 712), (1120, 726), (1086, 712)]), ('rowan_1', [(1212, 640), (1262, 628), (1330, 636), (1330, 716), (1290, 732), (1236, 716), (1208, 700)]), ('rowan_2', [(1296, 604), (1370, 600), (1372, 650), (1330, 664), (1292, 644)]),
          ('willow_right', [(1552, 712), (1600, 682), (1672, 664), (1680, 742), (1600, 752), (1560, 756)]), ('willow_slope', [(1552, 540), (1680, 500), (1680, 590), (1600, 604), (1545, 580)]), ('dwarf_willow_left', [(1040, 612), (1180, 590), (1190, 620), (1110, 640), (1040, 640)])]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(m, own, ex):
    """Soft masks: grass and scrub of the massif, pines, shrubs and grass of the bank, dry stems."""
    c = m[..., :3].astype(float); al = m[..., 3] / 255.; lu = c @ L; s = g(c, (.9, .9, 0)); r, gg, b = s[..., 0], s[..., 1], s[..., 2]; green = gg - np.maximum(r, b); warm = (r + gg) / 2 - b; back = (own == 1) * al; front = (own == 3) * al
    grass = back * ss(9, 22, warm) * ss(-6, 1, green) * (.55 + .45 * ss(300, 420, Y)); scrub = back * ss(0, 6, green) * (1 - ss(9, 20, warm)) * (Y > 330); bark = ss(6, 14, r - gg) * front * ss(60, 90, g(lu, .7)) * poly([(1380, 690), (1440, 700), (1500, 716), (1580, 730), (1566, 766), (1440, 762), (1386, 752)], 1.); bark = np.maximum(bark, .9 * ss(4, 12, r - gg) * front * poly([(1480, 684), (1530, 684), (1530, 708), (1480, 708)], 1) * ss(50, 80, lu))
    veg = front * ss(3, 12, warm) * ss(-7, 0, green) * (1 - bark) * (1 - ss(150, 185, g(lu, 1))); rock = ss(100, 128, g(lu, 2)) * ss(26, 14, g(warm, 1.5)); veg = veg * (1 - rock); area = np.zeros((H, W)); per = {}
    light = ss(16, 34, g(warm, 1.6)) * ss(62, 84, g(lu, 2.2))
    for n, p in SHRUBS: q = poly(p, 5.); per[n] = q; area = np.maximum(area, q)
    shrub = veg * area * light; return dict(c=c, al=al, lu=lu, grass=grass, scrub=scrub, veg=veg, shrub=shrub, pine=veg * (1 - shrub), bark=bark, front=front, back=back, per=per, warm=warm)


def tint(z, col, keep=.35, gain=1.):
    """New hue with the light and dark of the photo."""
    l = z['lu'][..., None]; col = np.asarray(col, float); t = col / (col @ L)[..., None] * l * gain if col.ndim == 3 else col / (col @ L) * l * gain; return (z['c'] * keep + t * (1 - keep)).clip(0, 238)


def mixcol(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def over(dst, src): a, b = src[..., 3:] / 255., dst[..., 3:] / 255.; o = a + b * (1 - a); return np.dstack([(src[..., :3] * a + dst[..., :3] * b * (1 - a)) / np.maximum(o, 1e-6), o * 255])


def layers(z):
    n1, n2 = noise((12, 22), 71), noise((3, 4), 72); u = ss(-1., 1.2, n1); v = ss(-1.2, 1.2, n2); low = ss(330, 620, Y); out = {}
    col = {'spring': (mixcol((150, 134, 84), (112, 138, 70), low * .8 + .2 * u), 1.10, (90, 104, 70), 1.0), 'summer': (mixcol((104, 128, 62), (120, 134, 66), u), 1.02, (70, 96, 56), 1.0), 'autumn': (mixcol((168, 122, 60), (160, 88, 46), u), 1.10, (84, 98, 56), 1.0), 'winter': (mixcol((140, 122, 88), (126, 108, 84), u), 1.0, (78, 90, 74), .94)}
    sh = {'spring': (mixcol((132, 160, 74), (150, 158, 86), v), 1.16), 'summer': (mixcol((92, 124, 52), (108, 132, 58), v), 1.0), 'autumn': (mixcol((206, 142, 44), (186, 84, 40), ss(-.9, .9, noise((9, 12), 73) + .5 * n2)), 1.02), 'winter': (mixcol((112, 96, 80), (96, 80, 66), v), .74)}
    pine = {'spring': ((92, 116, 62), 1.08), 'summer': ((72, 104, 52), 1.0), 'autumn': ((82, 100, 52), .98), 'winter': ((78, 92, 70), .90)}; turf = z['pine'] * ss(26, 44, z['warm']) * (z['lu'] > 60)
    for s in SEASONS:
        gc, gk, sc, sk = col[s]; b = np.dstack([tint(z, sc, .5, sk), z['scrub'] * 215]); b = over(b, np.dstack([tint(z, gc, .34, gk), z['grass'] * 235])); f = np.dstack([tint(z, sh[s][0], .32, sh[s][1]), z['shrub'] * 245])
        p = np.dstack([tint(z, pine[s][0], .55, pine[s][1]), z['pine'] * (1 - z['bark']) * 230]); p = over(p, np.dstack([tint(z, gc, .3, gk), turf * 210])); p[..., 3] *= 1 - f[..., 3] / 255.; out[s] = (b, f, p)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-tatry')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(*R.build()); o = layers(z); save(np.dstack([z['c'], z['bark'] * 255]), a.out / 'trunks_front.png'); n = {}
    for s, (b, f, p) in o.items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'crowns_{s}_front.png'), save(p, a.out / f'ground_{s}.png')]
    an = []
    for k, q in z['per'].items():
        w = q * z['shrub']; w = np.where(w > .3, w, 0)
        if w.sum() > 20: ys, xs = np.nonzero(w); an.append(dict(id=k, kind='krzew liściasty', bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], crown_center_xy=[round(float((X * w).sum() / w.sum()), 1), round(float((Y * w).sum() / w.sum()), 1)], foot_row=int(ys.max()), pixels=int((w > 0).sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, bark=int((z['bark'] > .5).sum()), shrubs=an)))

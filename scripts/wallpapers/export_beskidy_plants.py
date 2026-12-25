#!/usr/bin/env python3
"""Beskidy, Babia Gora SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. Project's own material only.

Nothing is planted: the colour of what already grows in BASE changes, its own light and dark stays.
crowns_<season>_back: mixed forest, meadows, dwarf pine and the open belt of the massif (between the mountains and the far fog).
ground_<season>: tussock grass, bilberry and moss of the ridge. Spruces stay evergreen. No tree or shrub stands on the ridge, so there is no front crown layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_beskidy_base_v2 as R
from repair_beskidy_base_v2 import H, L, W, X, Y, g, noise, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')
STONES = [(880, 636, 968, 662), (1424, 572, 1494, 592), (1504, 714, 1622, 762), (270, 852, 372, 900), (954, 794, 1006, 830)]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(r):
    c = r['base'][..., :3].astype(float); lu = c @ L; near = r['occ']['main'].astype(float); back = r['occ']['back'].astype(float) * (1 - near); s = g(c, (1, 1, 0)); warm = (s[..., 0] + s[..., 1]) / 2 - s[..., 2]; up = Y - r['crest']; b = r['belts']; belt = np.clip(b['open'] + b['pine'] + b['stones'], 0, 1)
    stone = np.zeros((H, W)); wm = (c[..., 0] + c[..., 1]) / 2 - c[..., 2]
    for x0, y0, x1, y1 in STONES: k = np.zeros((H, W)); k[y0:y1, x0:x1] = 1; stone = np.maximum(stone, g(k, 2) * ss(30, 14, g(wm, 1.2)) * ss(70, 92, g(lu, 1.2)))
    stone = g(ndi.grey_closing(ndi.grey_opening(stone, (3, 3)), (5, 5)), .7) * near; rest = back * (1 - belt); far_hill = np.maximum(ss(470, 380, X) * ss(505, 495, Y) * ss(2, -4, s[..., 1] - s[..., 2]), ss(1555, 1570, X) * ss(505, 499, Y - .12 * (X - 1570)))
    meadow = rest * ss(8, 20, g(warm, 1)) * ss(60, 78, g(lu, 1.4)) * (1 - far_hill); lum_b = g(lu, 1.6) - g(lu, 12); leafy = rest * (1 - meadow) * (1 - far_hill) * ss(-2.5, 5, lum_b + 2.2 * noise((3.5, 3.5), 81) + 2.2 * noise((14, 22), 82) + 3 * ss(470, 640, Y) - 1) * ss(-12, 6, warm + 6 * (lum_b > 0))
    gold = near * (1 - stone) * ss(12, 34, wm) * ss(84, 116, g(lu, .8)); red = near * (1 - stone) * ss(4, 12, g(c[..., 0] - c[..., 1], 2)) * (1 - gold) * (1 - ss(100, 125, lu)); moss = near * (1 - stone) * (1 - gold) * (1 - red)
    turfm = near * ss(-14, 2, up); return dict(c=c, lu=lu, near=near, back=back, open=b['open'] * back, pine=b['pine'] * back, stones=b['stones'] * back, meadow=meadow, leafy=leafy, spruce=rest * (1 - meadow) * (1 - leafy) * (1 - far_hill), hill=back * far_hill, stone=stone, gold=gold, red=red, moss=moss, turf=turfm, up=up)


def tint(z, col, keep=.3, gain=1.):
    l = z['lu'][..., None]; col = np.asarray(col, float); return (z['c'] * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mixcol(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(z, parts):
    """Weighted parts (mask, colour) to one straight-alpha layer."""
    w = sum(p[0] for p in parts); o = sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None]; return np.dstack([o, np.clip(w, 0, 1) * 255])


def layers(z):
    u, v, t = ss(-1, 1.2, noise((12, 26), 71)), ss(-1.1, 1.1, noise((3, 4), 72)), ss(-1, 1, noise((4, 4), 73)); low = ss(420, 640, Y); out = {}; C = lambda *q: np.broadcast_to(np.array(q, float), (H, W, 3))
    leaf = dict(spring=(mixcol((112, 146, 74), (138, 158, 88), t), 1.22), summer=(mixcol((72, 112, 62), (88, 122, 66), t), 1.08), autumn=(mixcol((178, 134, 66), (162, 98, 60), ss(-.7, .7, noise((3, 3), 74))) * (1 - .35 * (v[..., None] < .25)) + np.array([20, 40, 10.]) * .5 * (v[..., None] < .25), 1.26), winter=(mixcol((122, 110, 104), (106, 98, 98), t), 1.10))
    mead = dict(spring=(C(124, 146, 72), 1.10), summer=(C(118, 144, 66), 1.04), autumn=(C(168, 146, 80), 1.04), winter=(C(146, 134, 104), .98))
    opn = dict(spring=(mixcol((146, 134, 92), (118, 134, 76), u), 1.04), summer=(mixcol((104, 128, 70), (122, 134, 76), u), 1.02), autumn=(mixcol((172, 136, 74), (156, 104, 62), u), 1.04), winter=(mixcol((146, 130, 102), (130, 118, 98), u), 1.0))
    pin = dict(spring=(C(70, 102, 70), 1.06), summer=(C(62, 98, 66), 1.04), autumn=(C(62, 92, 64), 1.0), winter=(C(66, 86, 74), .94)); spr = dict(spring=.0, summer=.0, autumn=.0, winter=.35)
    gold = dict(spring=(mixcol((166, 156, 104), (142, 156, 82), v), 1.0), summer=(mixcol((128, 148, 72), (158, 158, 92), v), .98), autumn=(mixcol((198, 154, 82), (188, 136, 66), v), 1.05), winter=(mixcol((178, 158, 122), (160, 142, 112), v), 1.0))
    red = dict(spring=(mixcol((126, 142, 74), (134, 112, 74), u), 1.10), summer=(mixcol((84, 118, 58), (102, 122, 62), u), 1.02), autumn=(mixcol((158, 88, 58), (142, 72, 56), v), 1.12), winter=(C(112, 90, 78), .96))
    moss = dict(spring=(mixcol((124, 142, 72), (112, 140, 68), u), 1.12), summer=(mixcol((86, 122, 56), (102, 128, 60), u), 1.04), autumn=(mixcol((128, 120, 62), (158, 96, 54), ss(.0, 1.3, noise((9, 16), 75))), 1.0), winter=(mixcol((112, 108, 80), (100, 100, 78), u), .94))
    for s in SEASONS:
        b = blend(z, [(z['leafy'] * .92, tint(z, leaf[s][0], .22, leaf[s][1])), (z['meadow'] * .92, tint(z, mead[s][0], .25, mead[s][1])), (z['open'] * .92, tint(z, opn[s][0], .25, opn[s][1])), (z['pine'] * .85, tint(z, pin[s][0], .5, pin[s][1])), (z['spruce'] * spr[s], tint(z, C(70, 90, 92), .5, .96))])
        q = z['turf']; f = blend(z, [(z['gold'] * q * .94, tint(z, gold[s][0], .22, gold[s][1])), (z['red'] * q * .94, tint(z, red[s][0], .2, red[s][1])), (z['moss'] * q * .92, tint(z, moss[s][0], .22, moss[s][1]))]); out[s] = (b, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-beskidy')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); n = {s: [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'ground_{s}.png')] for s, (b, f) in layers(z).items()}; an = []
    for k, kind in (('open', 'murawa i borówczyska ponad kosodrzewiną'), ('pine', 'kosodrzewina'), ('leafy', 'drzewa liściaste w lesie mieszanym'), ('spruce', 'świerki'), ('meadow', 'polany'), ('gold', 'kępy traw na grzbiecie'), ('red', 'borówczysko na grzbiecie'), ('moss', 'niska darń na grzbiecie')):
        m = z[k] > .5; ys, xs = np.nonzero(m); an.append(dict(id=k, kind=kind, plane='back' if k in ('open', 'pine', 'leafy', 'spruce', 'meadow') else 'main+front', bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=an), ensure_ascii=False))

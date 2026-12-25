#!/usr/bin/env python3
"""Karkonosze, Sniezne Kotly TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. The project's own pixels only.

trunks_front: the broad-leaved sapling by the viewer (stem and boughs of the master, hidden parts of the boughs drawn on).
crowns_<season>_front: its leaves and the shrub at its foot (none in winter). crowns_<season>_back: grass on the walls and screes beyond the valley floor.
ground_<season>: grass of the valley floor, moss by the boulders, fern and light seedlings (no fern and no seedling leaves in winter).
Dwarf pine and spruce are evergreen and stay in BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import repair_karkonosze_base_v2 as R
from repair_karkonosze_base_v2 import H, L, W, X, Y, g, noise, poly, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')
BOUGHS = [([(1461, 412), (1462, 450), (1466, 495), (1477, 560), (1490, 607), (1495, 645), (1491, 690), (1487, 741)], .9, 6.2), ([(1577, 497), (1567, 520), (1557, 547), (1532, 592), (1496, 646)], .8, 2.6), ([(1545, 605), (1535, 632), (1525, 665), (1495, 691)], .8, 2.8), ([(1575, 627), (1560, 640), (1525, 667)], .7, 1.8), ([(1474, 660), (1477, 675), (1490, 690)], .7, 1.6),
          ([(1425, 607), (1445, 640), (1460, 665), (1485, 710)], .8, 2.4), ([(1522, 687), (1492, 727)], .8, 2.2), ([(1427, 502), (1452, 527), (1474, 552)], .7, 2.0), ([(1492, 562), (1485, 582)], .7, 1.5), ([(1532, 585), (1520, 600), (1496, 645)], .7, 1.8)]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def trunk(r):
    rn = np.random.default_rng(12); twigs = []
    for q, a, b in BOUGHS[:8]:                                                  # thin side twigs, hidden by leaves in the master
        q = np.array(q, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for k, u in enumerate(np.arange(8, s[-1] * (.62 if b > 5 else .9), 13)): u = u + rn.uniform(-3, 3); p = np.array([np.interp(u, s, q[:, i]) for i in (0, 1)]); e = np.array([np.interp(u + 6, s, q[:, i]) for i in (0, 1)]) - p; w = np.arctan2(-e[1], -e[0]) + (1 if k % 2 else -1) * rn.uniform(.6, .95); l = rn.uniform(11, 24); m = p + l * .55 * np.array([np.cos(w), np.sin(w)]); twigs.append(([tuple(m + l * .45 * np.array([np.cos(w), np.sin(w) - .35])), tuple(m), tuple(p)], .5, 1.05))
    n = 6; im = Image.new('L', (300 * n, 380 * n)); d = ImageDraw.Draw(im)
    for q, a, b in BOUGHS + twigs:
        q = np.array(q, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, s[-1], int(s[-1] * 3)); x, y = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1]); x, y = ndi.gaussian_filter1d(x, 12, mode='nearest'), ndi.gaussian_filter1d(y, 12, mode='nearest'); w = a + (b - a) * (t / s[-1])
        for i in range(len(t)): d.ellipse([(x[i] - 1380 - w[i] / 2) * n, (y[i] - 390 - w[i] / 2) * n, (x[i] - 1380 + w[i] / 2) * n, (y[i] - 390 + w[i] / 2) * n], fill=255)
    a = np.zeros((H, W)); q = np.asarray(im.resize((300, 380), Image.BOX)) / 255.; a[390:770, 1380:1672] = q[:, :292]; c = r['c'].astype(float); lu = c @ L; bark = ss(100, 70, lu)[..., None] * ss(30, 16, r['yel'])[..., None]
    side = g(a, 1.2) - np.roll(g(a, 1.2), 1, 1); tone = np.array([82, 68, 60.]) * (1 + 1.1 * side + .10 * noise((2.5, .8), 5))[..., None]; o = c * bark + tone * (1 - bark); return np.dstack([o.clip(20, 200), a * 255])


def leaves(r):
    """Colour and matte of the lifted plants: difference between the master and the ground filled in behind them."""
    c, b = r['c'].astype(float), r['b'].astype(float); d = g(np.abs(c - b).max(2), .5); lf = r['leaf']; a = ss(9, 30, d) * (g(r['hole'] * 1., .6)); lu = c @ L; pale = ss(8, 26, lu - b @ L); o = {}
    twig = np.clip(r['twig'] * ss(100, 78, lu), 0, 1); tree = poly([(1398, 594), (1404, 566), (1422, 545), (1400, 512), (1402, 496), (1430, 488), (1436, 430), (1450, 404), (1470, 402), (1484, 424), (1512, 446), (1512, 498), (1545, 508), (1564, 490), (1592, 492), (1592, 540), (1612, 562), (1618, 600), (1606, 662), (1545, 690), (1500, 742), (1470, 742), (1455, 700), (1410, 662)], 2.5); sap = a * r['sap'] * tree * np.maximum(lf, pale * ss(2, 14, r['yel']) * .9) * (1 - twig); core = ndi.binary_opening(r['shr'] > .5, iterations=2); yel = ss(24, 52, r['yel']) * ss(48, 74, lu); shr = a * r['shr'] * np.maximum(yel, lf) * ss(738, 752, Y + 60 * (X > 1488)); shr = np.maximum(shr, g(ndi.grey_closing(shr, (3, 3)), .4) * .9) * core
    o['crown'] = np.clip(np.maximum(sap, shr), 0, 1); f = r['fern']; e = ss(8, 26, g(np.abs(c - b).max(2), .6)) * f * np.maximum(ss(20, 46, r['yel']) * ss(38, 62, lu), .0); o['fern'] = np.clip(np.maximum(e, g(ndi.grey_closing(e, (3, 3)), .5)), 0, 1); o['seed'] = np.clip(a * r['see'] * np.maximum(lf, .8 * yel), 0, 1)
    col = {k: ((c - (1 - v[..., None]) * b) / np.maximum(v, .5)[..., None]).clip(0, 245) for k, v in o.items()}; return o, col


def tint(c, col, keep=.3, gain=1.): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def over(parts):
    o, A = np.zeros((H, W, 3)), np.zeros((H, W))
    for a, c in parts: n = a + A * (1 - a); o = (c * a[..., None] + o * (A * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None]; A = n
    return np.dstack([o, A * 255])


def layers(r):
    z = r['zone']; c = r['base'][..., :3].astype(float); main = r['occ']['main'].astype(float); m, col = leaves(r); u, v, t = ss(-1, 1.2, noise((7, 22), 71)), ss(-1.1, 1.1, noise((3, 4), 72)), ss(-1, 1, noise((2, 3), 73)); red = ss(.3, 1.4, noise((8, 26), 74)) * ss(.6, 1.3, noise((2, 5), 75) + .6)
    grass = dict(spring=(mix((120, 140, 72), (138, 140, 80), u), .22, 1.10), summer=(mix((98, 126, 60), (116, 130, 64), u), .20, 1.02), autumn=(mix(mix((172, 142, 90), (152, 120, 76), v), (138, 86, 64), red), .24, 1.04), winter=(mix((150, 134, 104), (128, 116, 92), u), .25, 1.0))
    moss = dict(spring=(mix((116, 144, 58), (132, 146, 66), v), .25, 1.12), summer=(mix((96, 128, 48), (112, 128, 54), v), .25, 1.06), autumn=(mix((160, 118, 56), (148, 88, 50), v), .22, 1.06), winter=(mix((116, 106, 78), (100, 94, 74), v), .3, .98))
    leaf = dict(spring=(mix((142, 172, 66), (124, 162, 62), t), .25, 1.08), summer=(mix((112, 144, 54), (98, 134, 54), t), .45, .96), autumn=(mix((214, 164, 48), (206, 126, 44), ss(-.6, 1.4, noise((4, 5), 76))), .12, 1.05)); fern = dict(spring=(mix((130, 164, 60), (116, 154, 56), t), .3, 1.02), summer=(mix((96, 138, 48), (108, 142, 52), t), .4, .94), autumn=(mix((176, 116, 54), (150, 88, 44), t), .12, .98))
    thin = ss(-1.5, -.7, noise((3, 4), 77)); out = {}
    for s in SEASONS:
        q = tint(c, *grass[s]); gm = np.clip(z['meadow'] * .92, 0, 1); parts = [(gm * main * (1 - r['near'][..., 3] / 255.), q), (z['moss'] * .94, tint(c, *moss[s]))]; back = [(gm * (1 - main), q)]; crown = np.zeros((H, W, 4))
        if s in leaf:
            k = m['seed']; parts.append((k * main, tint(col['seed'], *leaf[s]))); back.append((k * (1 - main), tint(col['seed'], *leaf[s]))); parts.append((m['fern'], tint(col['fern'], *fern[s]))); a = m['crown'] * (thin if s != 'summer' else 1); crown = np.dstack([tint(col['crown'], *leaf[s]), a * 255])
        out[s] = (over(back), crown, over(parts))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-karkonosze')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); px = {'trunks_front': save(trunk(r), a.out / 'trunks_front.png')}
    for s, (b, f, u) in layers(r).items():
        px[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'crowns_{s}_front.png') if s != 'winter' else 0, save(u, a.out / f'ground_{s}.png')]
    an = []; m, _ = leaves(r); z = r['zone']
    for k, kind, v in (('grass', 'murawy dna i stoków', z['meadow']), ('moss', 'mchy i trawy przy głazach', z['moss']), ('fern', 'paproć (bez zimy)', m['fern']), ('seedlings', 'jasne siewki (bez zimy)', m['seed']), ('sapling', 'młode drzewo liściaste i krzew u jego podstawy (liście bez zimy)', m['crown'])):
        ys, xs = np.nonzero(v > .5); an.append(dict(id=k, kind=kind, bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], pixels=len(ys)))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=px, zones=an), ensure_ascii=False))

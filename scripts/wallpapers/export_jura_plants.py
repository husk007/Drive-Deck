#!/usr/bin/env python3
"""Jura, Ogrodzieniec TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. CC BY-SA 4.0: view and leaves from the photo by Lukasz Smigasiewicz, bare branches from the photo by PanRedaktor.

trunks_front: bare branches of the one free-standing tree on the meadow, on the place where the photo shows it.
crowns_<season>_back: wood behind the curtain wall and below the village (between BASE back and the far fog).
crowns_<season>_front: leaves of the free-standing tree (none in winter).
ground_<season>: meadow, turf on the limestone, and the tree with shrubs beside the left rock, which stands in BASE main.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_jura_base_v2 as R
from repair_jura_base_v2 import H, L, W, X, Y, g, leafy, noise, poly, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); ASH = R.REPO / 'assets/wallpapers/scenes/wiskitki-kosciol/trunks_front.png'; FOOT = (236, 572)
LEAVES = [(86, 446), (102, 394), (145, 370), (168, 378), (186, 396), (214, 398), (236, 372), (247, 372), (262, 396), (290, 404), (300, 424), (324, 440), (323, 494), (308, 503), (286, 517), (268, 534), (263, 556), (254, 574), (232, 574), (222, 556), (196, 540), (186, 520), (178, 507), (150, 505), (118, 506), (104, 480)]
BIGTREE = [(0, 300), (20, 300), (46, 262), (66, 252), (74, 236), (110, 234), (128, 244), (146, 268), (160, 296), (172, 320), (180, 345), (192, 372), (192, 392), (96, 398), (0, 384)]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def zones(r):
    c = r['base'][..., :3].astype(float); fc = r['far'][..., :3].astype(float); back = r['far'][..., 3] / 255.; main = r['occ']['main'].astype(float); near = r['near'][..., 3] / 255.; lu = c @ L; sat = leafy(c); fs = leafy(fc)
    gy = fc[..., 1] - fc[..., 0]; wood = back * np.maximum((X < 700) * np.maximum(ss(185, 150, g(fc @ L, .6)), ss(.2, .35, g(fs, .8))) * ((X < 507) | (X > 545)), (X > 1500) * ss(486, 494, Y) * ss(95, 60, g(fc @ L, 1.5)) + (X > 1500) * (Y <= 490) * (Y > 436) * ss(-3, 4, g(gy, 1)) * ss(90, 60, fc @ L)); far = back * (X > 1500) * ss(442, 434, Y)
    mea = np.clip(r['meadow'], 0, 1) * main; bare = np.clip(np.maximum(ss(.30, .17, g(sat, 1.3)), ss(112, 138, g(lu, 1.1))), 0, 1); wild = g(ndi.gaussian_filter(lu, 1.2) - g(lu, 9), .8)
    grass = mea * (1 - bare); stone = mea * bare; turf = near * (1 - np.clip(r['meadow'], 0, 1)) * ss(.15, .27, g(sat, 1.2)) * ss(142, 104, g(lu, 1.2)) * (X > 650) * (1 - r['masonry'])
    bt = poly(BIGTREE, 2.) * near * (1 - mea) * ss(.13, .28, g(sat, 1.4)); scrub = near * (1 - mea) * (X < 190) * (Y < 262) * ss(.12, .28, g(sat, 1.2)); bush = np.maximum(bt, scrub)
    # the free-standing tree: leaves against the ground continued behind it
    b, h = r['before'], r['behind']; d = np.abs(b - h).max(2); tz = ss(.30, .62, poly(LEAVES, 2.4) + .16 * noise((1.1, 1.3), 85) * ss(1, .6, poly(LEAVES, 3))); core = ndi.binary_erosion(tz > .5, iterations=9); lm = tz * np.maximum(ss(16, 40, g(d, .6)), core); lm = np.maximum(lm, g(ndi.binary_closing(lm > .5, iterations=2) * 1., .7) * tz); lm = lm * ss(583, 576, Y) * np.where((Y < 430) & (X < 200) & ~core, ss(66, 96, g(b @ L, .7)), 1); return dict(c=c, fc=fc, lu=lu, back=back, main=main, near=near, wood=np.clip(wood, 0, 1), farland=far, grass=grass, stone=stone, turf=turf, bush=bush, wild=wild, crown=np.clip(lm, 0, 1), leaf=b, arch=r['arch'][..., 3] / 255. * (1 - near), front=r['occ']['front'])


def tint(c, col, keep=.3, gain=1.):
    l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts):
    A, C = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, c in parts: n = a + A * (1 - a); C = (c * a[..., None] + C * (A * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None]; A = n
    return np.dstack([C, A * 255])


def branches():
    """Bare multi-stemmed tree: crown of the old ash of the Wiskitki scene without its long trunk, scaled to the crown of the photo."""
    a = Image.open(ASH).crop((440, 316, 814, 752)); v = np.asarray(a).astype(float); v[..., :3] *= v[..., 3:] / 255; w, h = 204, 196; q = np.dstack([np.asarray(Image.fromarray(v[..., i].astype(np.float32)).resize((w, h), Image.LANCZOS)) for i in range(4)]).clip(0, 255); q[..., :3] = q[..., :3] / np.maximum(q[..., 3:], 1) * 255; o = np.zeros((H, W, 4)); x0, y0 = FOOT[0] - round((630 - 440) / 374 * w), FOOT[1] - h; o[y0:y0 + h, x0:x0 + w] = q
    o[..., 3] *= ss(1, -5, Y - (FOOT[1] - 1 + 2 * noise((1, 1.4), 4))); o[..., :3] = o[..., :3].clip(0, 200) * .92; return o


def layers(z):
    u, v, t = ss(-1, 1.2, noise((8, 22), 71)), ss(-1.1, 1.1, noise((2.5, 4), 72)), ss(-1, 1, noise((3, 4), 73)); C = lambda *q: np.broadcast_to(np.array(q, float), (H, W, 3)); out = {}
    wood = dict(spring=(mix((122, 152, 78), (92, 124, 70), t), 1.35), summer=(mix((84, 112, 62), (100, 126, 66), t), 1.15), autumn=(mix((178, 132, 62), (150, 92, 52), t), 1.40), winter=(mix((122, 110, 102), (104, 96, 92), t), 1.20))
    grass = dict(spring=(mix((122, 152, 66), (106, 140, 60), u), 1.10), summer=(mix((104, 134, 56), (122, 142, 64), u), 1.04), autumn=(mix((146, 140, 70), (156, 130, 70), u), 1.02), winter=(mix((146, 134, 102), (130, 122, 94), u), 1.0))
    turf = dict(spring=(C(124, 142, 78), 1.10), summer=(C(112, 130, 68), 1.05), autumn=(C(162, 116, 66), 1.06), winter=(C(130, 116, 96), 1.0)); far = dict(spring=(C(120, 142, 124), 1.1), summer=(C(108, 132, 122), 1.05), autumn=(C(142, 128, 112), 1.08), winter=(C(128, 128, 132), 1.05))
    bush = dict(spring=(mix((130, 158, 76), (104, 136, 66), t), 1.30), summer=(mix((92, 120, 60), (108, 132, 64), t), 1.12), autumn=(mix((190, 138, 58), (160, 104, 50), t), 1.35), winter=(mix((124, 112, 100), (106, 98, 90), t), 1.10))
    lf = dict(spring=(mix((142, 172, 78), (118, 154, 70), t), 1.16), summer=(mix((98, 130, 58), (116, 144, 64), t), .98), autumn=(mix((206, 156, 60), (184, 116, 50), t), 1.12)); ll = z['leaf'] @ L; tone = np.interp(ll, [0, 20, 60, 110, 180, 255], [16, 34, 72, 112, 150, 176]); leaf = z['leaf'] * (tone / np.maximum(ll, 3))[..., None]
    thin = np.clip(ss(-1.0, .5, noise((1.6, 2.0), 81) + .5 * noise((6, 7), 82)), 0, 1); worn = np.clip(ss(-2.5, -1.3, noise((1.1, 1.4), 83) + .5 * noise((6, 7), 84)), 0, 1)
    for s in SEASONS:
        b = blend([(z['farland'] * .6, tint(z['fc'], far[s][0], .4, far[s][1])), (z['wood'] * .94, tint(z['fc'], wood[s][0], .22, wood[s][1]))])
        f = blend([(z['grass'] * .94, tint(z['c'], grass[s][0], .22, grass[s][1])), (z['turf'] * .8, tint(z['c'], turf[s][0], .3, turf[s][1])), (z['bush'] * .94, tint(z['c'], bush[s][0], .2, bush[s][1]))]); k = None
        if s in lf: a = z['crown'] * (thin * .92 if s == 'spring' else .62 + .38 * worn if s == 'autumn' else 1.); k = np.dstack([tint(leaf, lf[s][0], .18, lf[s][1]), a * 255])
        out[s] = (b, k, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-jura')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); br = branches(); n = {'trunks': save(br, a.out / 'trunks_front.png')}; an = []
    for s, (b, k, f) in layers(z).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(k, a.out / f'crowns_{s}_front.png') if k is not None else None, save(f, a.out / f'ground_{s}.png')]
    for k, kind, pl in (('wood', 'las za murem obwodowym i drzewa pod wsią', 'back'), ('farland', 'daleki las na horyzoncie', 'back'), ('grass', 'murawa na wzgórzu i podzamczu', 'main+front'), ('turf', 'murawa naskalna i mchy na wapieniu', 'main'), ('bush', 'rozłożyste drzewo i krzewy przy skale po lewej', 'main'), ('crown', 'wolno stojące drzewo na łące (bez liści zimą)', 'main')):
        m = z[k] > .5; ys, xs = np.nonzero(m); an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=an), ensure_ascii=False))

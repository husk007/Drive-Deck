#!/usr/bin/env python3
"""Kielce SPRING, SUMMER, AUTUMN, WINTER: two lawns, clipped box hedges with cones before the facade, low rose hedges along the lawns. No trees stand in the frame (see qa of kielce-palac-biskupow:TRUNKS).

Layout after the courtyard photo by Marcin Karpinski (looked at only). Box foliage comes from the cones painted in our own Bialystok master, turf from this scene's BASE; blooms are drawn. No photo pixels.
Order: BASE back, main, front, ground_<season>.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bialystok_base_v2 as B
from repair_bialystok_base_v2 import H, W, X, Y, LUM, matte, noise, poly
from export_olsztyn_plants import grass

SEASONS = ('spring', 'summer', 'autumn', 'winter')
CONES = [(543, 855, 58, 49), (1089, 857, 58, 49)]                                            # axis, foot row, width, height
BOX = [(477, 517, 854, 12), (569, 611, 855.5, 12), (1022, 1063, 857.5, 12), (1115, 1157, 858, 12)]                # x0, x1, foot row, height
ROSES = [((-6, 874.5), (232, 871.5), 12, 0), ((1170, 883.5), (1452, 885), 13, 1)]                         # ends of the foot line, height
TINT = dict(spring=(1.02, 1.10, .74), summer=(.94, 1.02, .78), autumn=(1.0, .99, .80), winter=(.96, .94, .86))
ROSE = dict(spring=(1.02, 1.12, .66), summer=(.92, 1.02, .70), autumn=(1.22, .98, .62), winter=(1.10, .94, .80))
BLOOM, PINK = dict(spring=40, summer=620, autumn=150, winter=0), [(226, 128, 146), (236, 168, 176), (208, 92, 116), (240, 200, 200)]


def leaves():
    """Foliage of our own box cones: one whole sprite for the cones, a wrapped tile for the hedges."""
    f, _ = matte(np.array(Image.open(B.SRC).convert('RGB')).astype(np.float32)); c, a = B.cone(f, B.CONE_L); s = np.s_[528:627, 116:190]; t = c[566:618, 134:172]; t = np.concatenate([t, t[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0); return np.dstack([c[s], a[s] * 255]), t


def turf(base, front):
    c = ndi.gaussian_filter(base[..., :3].astype(float), (1.0, 1.0, 0)); m = np.clip((c[..., 1] - c[..., 2] - 30) / 14, 0, 1) * np.clip((c[..., 1] - c[..., 0] + 18) / 10, 0, 1) * front * (Y > 866); lab, _ = ndi.label(m > .4); sz = np.bincount(lab.ravel()); sz[0] = 0; return m * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 3000)), iterations=2)


def over(o, rgb, a):
    b = o[..., 3] / 255; n = a + b * (1 - a); o[..., :3] = (rgb * a[..., None] + o[..., :3] * (b * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None]; o[..., 3] = n * 255; return o


def daisies(o, m):
    """Small daisies and a few dandelions in loose drifts, foreshortened like the lawn."""
    r = np.random.default_rng(9900); ys, xs = np.nonzero((m > .9) & (Y < H - 4) & (X > 4) & (X < W - 5)); p = np.clip(noise(26, 9901)[ys, xs] + .3, .04, 2); g = np.mgrid[-3:4, -3:4].astype(float)
    for i in r.choice(len(ys), 420, replace=False, p=p / p.sum()):
        v, u = ys[i], xs[i]; k = (.50 + .006 * (v - 870)) * r.uniform(.8, 1.2); a = np.clip(k - np.hypot(g[1] + r.uniform(-.4, .4), (g[0] + r.uniform(-.4, .4)) * 1.5) + .45, 0, 1) * .9; w = np.s_[v - 3:v + 4, u - 3:u + 4]; col = np.array([230, 230, 222.]) if r.random() < .75 else np.array([226, 196, 70.]); o[w] = over(o[w].copy(), np.broadcast_to(col * r.uniform(.86, 1.), (7, 7, 3)), a)
    return o


def hedge(o, tile, p, q, h, tint, seed, dens=1., scale=1.):
    """Low clipped hedge standing on the line p-q: lit flat top, darker front, ragged outline, contact shadow."""
    foot = np.interp(X, [p[0], q[0]], [p[1], q[1]]); n = noise(1.0, seed); m = noise(2.6, seed + 1); top = foot - h + .7 * m; e = np.minimum(X - p[0], q[0] - X); a = np.clip(foot - Y + .4 * n + .5, 0, 1) * np.clip(Y - top + .6 * n + .5, 0, 1) * np.clip(e + .7 * n + .4 * m, 0, 1)
    if dens < 1: a = a * np.clip((dens * 2.4 - .8 + noise(.75, seed + 2)) * 1.4, 0, 1)
    sh = np.clip(1 - abs(Y - foot - .6) / 2.6, 0, 1) * np.clip((e + 2) / 3, 0, 1); o = over(o, np.zeros((H, W, 3)) + [22, 24, 20], .42 * sh)
    th, tw = tile.shape[:2]; t = np.dstack([ndi.map_coordinates(tile[..., i], [(Y * scale + seed) % (th - 1), (X * scale + 3 * seed) % (tw - 1)], order=1) for i in range(3)]); l = t @ LUM; t = t * (1 + .15 * (l - l.mean()) / 60)[..., None]; v = (Y - top) / h; lit = np.where(v < .30, 1.10, .92 - .34 * np.clip((v - .34) / .66, 0, 1))
    return over(o, (t * lit[..., None] * np.array(tint)).clip(0, 235), a)


def build(base, front, spr, tile, s):
    m = turf(base, front); o = grass(base[..., :3].astype(float), m, s)
    if s == 'spring': o = daisies(o, m)
    for i, (p, q, h, _) in enumerate(ROSES):
        o = hedge(o, tile, p, q, h, ROSE[s], 9910 + 5 * i, dict(spring=.85, summer=1, autumn=.8, winter=.42)[s]); r = np.random.default_rng(9930 + i); foot = lambda x: np.interp(x, [p[0], q[0]], [p[1], q[1]]); g = np.mgrid[-4:5, -4:5].astype(float)
        for _ in range(BLOOM[s] // 2):
            x = r.uniform(max(p[0], 0) + 5, q[0] - 3); y = foot(x) - h * r.beta(3.2, 1.7) * 1.03; u, v = int(x), int(y); w = np.s_[v - 4:v + 5, u - 4:u + 5]; k = r.uniform(1.0, 1.75); d = np.hypot(g[1] - (x - u), (g[0] - (y - v)) * 1.12)
            if o[w].shape[:2] != (9, 9): continue
            a = np.clip(k - d + .5, 0, 1) * .95; col = np.array(PINK[r.integers(4)], float) * r.uniform(.86, 1.04) * (.80 if s == 'autumn' else 1); z = o[w].copy(); o[w] = over(z, col * (1 - .26 * np.clip(g[0] / k * .7 + .2, -.3, 1))[..., None], a)
    for x0, x1, f, h in BOX: o = hedge(o, tile, (x0, f), (x1, f), h, TINT[s], int(x0))
    for x, f, w, h in CONES:
        q = spr.copy(); q[..., :3] *= q[..., 3:] / 255; im = np.dstack([np.asarray(Image.fromarray(q[..., i].astype(np.float32)).resize((w, h), Image.BOX)) for i in range(4)]); a = im[..., 3] / 255; z = np.zeros((H, W, 3)); al = np.zeros((H, W)); y0, x0 = f - h, x - w // 2; z[y0:f, x0:x0 + w] = im[..., :3] / np.maximum(a, 1e-3)[..., None]; al[y0:f, x0:x0 + w] = a
        sh = np.clip(1 - ((X - x - 2) / (w * .54)) ** 2 - ((Y - f + 1) / 3.4) ** 2, 0, 1); o = over(o, np.zeros((H, W, 3)) + [22, 24, 20], .55 * sh); o = over(o, (z * np.array(TINT[s]) * 1.04).clip(0, 235), al)
    o[o[..., 3] < 3] = 0; return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/kielce-palac-biskupow')); ap.add_argument('--out', type=Path); a = ap.parse_args(); out = a.out or a.scene; out.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA'))
    base, front = rd('base_reference'), rd('occlusion_front')[..., 3] / 255.; spr, tile = leaves(); r = {}
    for s in SEASONS: v = build(base, front, spr, tile, s).round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(out / f'ground_{s}.png', optimize=True); r[s] = dict(pixels=int((v[..., 3] > 0).sum()), bbox=Image.fromarray(v[..., 3]).getbbox())
    print(json.dumps(r))

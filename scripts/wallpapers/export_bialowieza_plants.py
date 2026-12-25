#!/usr/bin/env python3
"""Bialowieza Forest TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. Project's own material only.

trunks_back: sixteen stems and the standing snag behind the clearing; trunks_front: three hornbeams, two oaks and a sapling on the clearing, with roots.
crowns_<season>_back: leaves of the forest behind the clearing, open to the sky where the master shows light between them. Winter keeps a few dry leaves of hornbeam and oak.
crowns_<season>_front: leaves and herbs in front of the near trunks (none in winter).
ground_<season>: herbs over the litter. Summer keeps the pixels of the master, other seasons change colour and density. Moss is evergreen and belongs to BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bialowieza_base_v2 as R
from repair_bialowieza_base_v2 import FAR, H, L, NEAR, ROOTS, W, X, Y, g, noise, poly, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter')


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def stack(parts):
    A, C = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, c in parts: n = a + A * (1 - a); C = (c * a[..., None] + C * (A * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None]; A = n
    return np.dstack([C, A * 255])


def stems(r):
    b = stack([(r['trunks'][k][1], r['trunks'][k][0]) for k in FAR]); foot = ss(389, 379, Y + 2 * noise((1, 2), 63)); b[..., 3] *= foot
    f = [(r['trunks'][k][1] * ss(2, -2, Y - e + 2.5 * noise((1, 2), 64)), r['trunks'][k][0]) for k, e in (('hornbeam_a', 411), ('hornbeam_b', 403), ('oak', np.interp(X, [528, 556, 600, 690], [419, 429, 437, 439])), ('hornbeam_c', 440), ('sapling', 495), ('giant_oak', 384))]; f.append((np.clip(poly(ROOTS) * ss(-1.2, -.2, noise((1, 1.6), 65) * ss(494, 514, Y) - ss(500, 524, Y) * .8) * ss(350, 372, Y), 0, 1), r['roots'])); return b, stack(f)


def tint(c, col, w, keep, gain):
    """Colour of the leaves changes, their own light and dark stay; bark and twigs between them keep their tone."""
    l = (c @ L)[..., None]; col = np.asarray(col, float); t = c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep); return (c * (1 - w[..., None]) + t * w[..., None]).clip(0, 240)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def zones(r):
    c, lu = r['raw'].astype(float), r['lu'].astype(float); green = np.maximum(ss(-4, 7, g(r['gr'], .8)), .0); up = ss(14, 6, Y - r['line']); near = r['living']; front = r['occ']['front'].astype(float); main = r['near'][..., 3] / 255.
    far = np.max([R.edges_alpha(FAR[k]) for k in FAR], 0); lf = g(np.maximum(r['fl'], ndi.binary_closing(r['fl'] > .4, iterations=1) * .9), .6); gap = ss(172, 214, lu) * ss(.42, .20, r['sat']) * ss(345, 300, Y); gap = np.maximum(gap, .8 * g(gap, 1.2)); crown = up * np.where(far > .5, lf, 1.) * (1 - .9 * gap)
    root = poly(ROOTS, 1.); nz = np.maximum(near * (Y < 440), root); hang = g(np.where(ndi.uniform_filter((r['leaf'] > .35) * 1., 5) > .22, r['leaf'], 0), .55) * nz; hang = np.maximum(hang, (r['leaf_wood'] > .3) * nz * .8); hang = np.where((root > .5) & (Y > 380) & (Y < 455), hang * ss(5, 12, r['gr']), hang) * (1 - np.max([poly(R.GIANT), poly(R.STUB), poly(R.LIMB)], 0)); hang = np.where(Y > 440, hang * np.maximum(1 - np.abs(noise((3, 5), 66)) * .1, 0), hang)
    wood = np.where(r['wood'] > .5, g(ndi.binary_dilation(r['leaf_wood'] > .3, iterations=1) * 1., .6), 0) * (1 - root); herb = np.maximum(r['cw'] * (1 - r['wood']), wood) * main; herb *= np.maximum(ss(-10, 4, g(r['gr'], 1.5)), wood)
    lit = main * (1 - np.clip(r['wood'], 0, 1)) * (1 - root); base = r['base'][..., :3].astype(float); return dict(c=c, lu=lu, green=green, crown=np.clip(crown, 0, 1), hang=np.clip(hang, 0, 1), herb=np.clip(herb, 0, 1), litter=lit, base=base, front=front, main=main)


def layers(z):
    c, gn, lu = z['c'], z['green'], z['lu']; u, t = ss(-1, 1.1, noise((26, 44), 71)), ss(-1, 1, noise((4, 6), 72)); bright = np.clip((g(lu, .9) - g(lu, 9)) / 22, -1.2, 1.2); out = {}; mid = noise((5, 8), 73); wide = noise((18, 30), 74); fine = noise((1.6, 2.2), 75); low = ss(150, 330, Y)
    dens = dict(spring=ss(-.30, .45, .55 * bright + .42 * mid + .30 * wide + .22 * fine - .10), summer=np.ones((H, W)), autumn=ss(-.95, -.25, .45 * bright + .42 * mid + .34 * wide + .22 * fine), winter=.8 * ss(1.62, 1.95, .55 * bright + .62 * mid + .50 * wide + .30 * fine + .35 * low) * ss(70, 150, Y) * ss(5, 12, z['green'] * 12))
    col = dict(spring=(mix((150, 178, 84), (128, 164, 76), t), .30, 1.12), autumn=(mix((214, 170, 62), (188, 118, 54), u) * (1 - .55 * ss(.75, .95, t * u)[..., None]) + np.array([70, 88, 30.]) * ss(.75, .95, t * u)[..., None], .16, 1.10), winter=(mix((146, 116, 88), (124, 98, 76), t), .10, .86))
    hd = dict(spring=ss(-.55, .25, .5 * bright + .5 * mid + .3 * wide + .2 * fine), summer=np.ones((H, W)), autumn=ss(-.35, .35, .5 * bright + .45 * mid + .3 * wide + .2 * fine), winter=ss(1.5, 1.8, .5 * bright + .6 * mid + .4 * wide + .3 * fine))
    hc = dict(spring=(mix((136, 172, 84), (118, 156, 76), t), .35, 1.08), autumn=(mix((190, 166, 72), (150, 128, 62), t), .25, 1.02), winter=(mix((150, 124, 88), (128, 108, 82), t), .10, .9))
    lit = dict(spring=((124, 104, 80), .30, .98), summer=((116, 98, 74), .22, .96), autumn=(mix((190, 128, 58), (164, 100, 52), u), .62, 1.16), winter=((122, 110, 98), .45, .98)); bl = g(z['base'], (.0, .0, 0)); lb = bl @ L
    glade = ss(1.25, .55, np.hypot((X - 814) / 100, (Y - 66) / 96)) ; glade = g(ss(.36, .60, glade + .26 * fine + .24 * mid + .14 * bright - .08), .5)            # an opening in the canopy, so that sun and moon can be seen
    for s, k in (('spring', .95), ('summer', .96), ('autumn', .97)): dens[s] = dens[s] * (1 - k * glade)
    for s in SEASONS:
        f = (lambda q, w: q) if s == 'summer' else (lambda q, w, k=col[s]: tint(q, k[0], w, k[1], k[2])); h = c if s == 'summer' else tint(c, hc[s][0], gn, hc[s][1], hc[s][2]); full = f(c, gn)
        b = np.dstack([full, z['crown'] * dens[s] * 255]); k = np.dstack([full, z['hang'] * dens[s] * 255]) if s != 'winter' else None
        a, w, gain = lit[s]; w = w * (ss(60, 120, lb) if s == 'autumn' else 1); out[s] = (b, k, stack([(z['litter'] * w, tint(bl, a, np.ones((H, W)), .1, gain)), (z['herb'] * hd[s], h)]))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-bialowieza')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    r = R.build(); z = zones(r); tb, tf = stems(r); n = {'trunks': [save(tb, a.out / 'trunks_back.png'), save(tf, a.out / 'trunks_front.png')]}
    for s, (b, k, f) in layers(z).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(k, a.out / f'crowns_{s}_front.png') if k is not None else None, save(f, a.out / f'ground_{s}.png')]
    an = [dict(id=k, plane='back' if k in FAR else 'main', foot_xy=[round((v[-1][1] + v[-1][2]) / 2), v[-1][0]], width_at_foot_px=v[-1][2] - v[-1][1], rows=v) for k, v in {**FAR, **NEAR}.items()]
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(n))

#!/usr/bin/env python3
"""Roztocze, Stawy Echo TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. The project's own masters, no outside pixels.

trunks_front: the tree on the beach left of the boardwalk, as in the inspected photo: bark of an old trunk of the Bialowieza scene, bare twigs hanging into the frame.
crowns_<season>_front: leaves on those twigs, from a crown of the Zulawy master (none in winter).
crowns_<season>_back: the far wood, broadleaved trees and pines; no single trunk can be made out from here.
ground_<season>: reed meadow with bushes and its short soft reflection, grass tufts on the beach.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_roztocze_base_v2 as R
from repair_roztocze_base_v2 import BUSHES, H, HOR, L, REPO, W, X, Y, ZUL, g, key_crown, line, noise, over, put, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); BARK = REPO / 'assets/wallpapers/scenes/region-bialowieza/trunks_front.png'; BARE = REPO / 'assets/wallpapers/candidates/vegetation_tree_bare_01.png'; FOOT = (112, 744); Z = .60


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def hang(q, x, bottom, z, flip=0):
    """A crown turned over: its tips hang into the frame from boughs above it."""
    q = q[::-1]; q = q[:, ::-1] if flip else q; out = np.zeros((H + 600, W, 4), np.float32); q = cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = q.shape[:2]; al = np.clip(q[..., 3:], 0, 1); q = np.dstack([np.clip(q[..., :3] / np.maximum(al, .02), 0, 235), al]); y0, x0 = 600 + bottom - h, round(x - w / 2); a0, a1 = max(x0, 0), min(x0 + w, W); out[y0:y0 + h, a0:a1] = q[:, a0 - x0:a1 - x0]; return out[600:]


def tree():
    """Trunk: bark in coordinates of its own width, mirrored upwards where the source ends at its frame."""
    t = np.asarray(Image.open(BARK)).astype(np.float32); lab, _ = ndi.label((t[..., 3] > 200) & (X > 1200)); al = t[..., 3] * (lab == lab[200, 1420]); lo, hi = [], []
    for v in range(500): q = np.nonzero(al[v] > 200)[0]; lo.append(q.min()); hi.append(q.max())
    lo, hi = (ndi.gaussian_filter1d(np.array(v, float), 6) for v in (lo, hi)); up = (FOOT[1] - Y) / Z; sv = 486 - up; k = np.where(sv < 30, 30 + np.abs((30 - sv) % 560 - 0), sv); k = np.where((sv < 30) & (k > 310), 620 - k, k); k = np.clip(k, 0, 499)
    half = 46 - 7 * ss(80, 744, FOOT[1] - Y) + 26 * ss(105, -8, FOOT[1] - Y) ** 1.7; cx = FOOT[0] + 7 * np.sin((FOOT[1] - Y) / 330) - 10 * ss(0, 744, FOOT[1] - Y); u = (X - cx) / half; i = k.astype(int); sx = (lo[i] + hi[i]) / 2 + u * (hi[i] - lo[i]) / 2 * .985; c = cv2.remap(t[..., :3], sx.astype(np.float32), k.astype(np.float32), cv2.INTER_LINEAR)
    lu = (c @ L)[..., None]; c = c * .42 + lu * np.array([1.07, .99, .86]) * .58; c = c * (1.05 - .34 * ss(.45, 1., np.abs(u + .12)))[..., None] * .92; edge = 1 + .022 * np.repeat(ndi.gaussian_filter1d(np.random.default_rng(63).normal(size=(H, 2)), 9, axis=0) * 5.6, W // 2, 1); foot = FOOT[1] + 5 * np.cos(u * 1.5) + 2.2 * noise((1, 1.6), 64); a = np.clip((edge - np.abs(u)) * half + .5, 0, 1) * np.clip(foot - Y, 0, 1)
    shade = .42 * np.exp(-(((X - FOOT[0] - 26) / 92) ** 2 + ((Y - FOOT[1] - 1) / 11) ** 2) ** 1.2); v = over(np.dstack([np.full((H, W, 3), (62, 50, 40), np.float32), shade]), np.dstack([c, a]))
    b = np.asarray(Image.open(BARE).convert('RGBA')).astype(np.float32)[80:640, 300:1254]; b = np.dstack([b[..., :3] * b[..., 3:] / 255 * .80, b[..., 3] / 255]); tw = over(over(hang(b, 322, 124, .60), hang(b, 100, 96, .56, 1)), hang(b, 478, 70, .50, 1)); tw[..., :3] = (tw[..., :3] @ L)[..., None] * np.array([1.06, 1., .90]) * .80; tw[..., 3] = np.clip(tw[..., 3] * 1.25, 0, 1); return over(tw, v) * np.array([1, 1, 1, 255.])


def leaves():
    z = np.array(Image.open(ZUL).convert('RGB')).astype(np.float32); a, b = key_crown(z, (2, 346, 336, 476)), key_crown(z, (432, 394, 672, 474)); return over(over(hang(a, 322, 104, 1.05), hang(a, 84, 78, .95, 1)), hang(b, 478, 50, 1.0))


def zones(r):
    c = r['far'][..., :3].astype(float); lu = c @ L; back = r['occ']['back'] * (1 - r['occ']['main']); e = g(c[..., 1] - (c[..., 0] + c[..., 2]) / 2, (.6, .9)); leafy = back * ss(50, 78, g(lu, (.6, .8))) * ss(4, 11, e); mea = r['meadow']; bush = r['bush'][..., 3] * ss(.15, .5, mea[..., 3]); fr = r['bank'][None]; hh = (fr - HOR) * .42; t = (Y - fr) / hh; rf = np.clip(ss(1.15, .1, t) * (t > -.06) * (.86 + .30 * noise((.8, 9), 65)), 0, 1) * .62 * np.maximum(r['water'], (Y > fr - 1.5) & (Y < fr + 2))
    ym = np.clip(fr - (Y - fr), 0, H - 1); mir = cv2.remap(mea[..., :3].astype(np.float32), X, ym.astype(np.float32), cv2.INTER_LINEAR); mir = g(mir, (1.5, .8, 0)) * .60 + np.array([36, 48, 52]) * .40; fm = np.where((Y > fr)[..., None], mir, mea[..., :3])
    return dict(c=c, lu=lu, back=back, leafy=leafy, pine=back * (1 - leafy), reed=np.maximum(mea[..., 3] * (Y <= fr + 1), np.maximum(rf, .7 * ((Y > fr - 1.5) & (Y < fr + 1.2)))), bush=bush, mea=fm, tone=r['meadow_tone'], tuft=r['tuft'] * r['land'] * (1 - r['occ']['front']), blade=r['blade'], refl=rf, leaf=leaves())


def tint(c, col, keep, gain): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1) * 255])


def layers(z):
    u, t, m = ss(-1, 1.2, noise((2, 7), 71)), ss(-1, 1, noise((3, 4), 72)), z['tone']; out = {}; ramp = ss(.2, 1.2, (Y - 255) / 70)
    leaf = dict(spring=(mix((132, 166, 74), (150, 172, 92), u), .30, 1.18), summer=(mix((86, 122, 56), (100, 132, 66), u), .55, 1.0), autumn=(mix((178, 140, 68), (158, 112, 62), u), .30, 1.12), winter=(mix((120, 106, 92), (104, 98, 92), u), .14, .95)); pine = dict(spring=((84, 108, 62), .55, 1.02), summer=((76, 100, 58), .7, 1.0), autumn=((80, 98, 60), .5, .98), winter=((74, 90, 72), .5, .94))
    reed = dict(spring=(mix((156, 160, 88), (120, 152, 66), m), .22, 1.10), summer=(mix((108, 134, 62), (140, 156, 80), m), .30, 1.06), autumn=(mix((186, 150, 84), (158, 134, 74), m), .22, 1.16), winter=(mix((186, 164, 124), (164, 144, 110), m), .16, 1.20)); bush = dict(spring=((136, 164, 78), .3, 1.12), summer=((84, 116, 54), .4, .92), autumn=((188, 146, 62), .2, 1.05), winter=((122, 106, 92), .12, .86))
    tuft = dict(spring=((122, 156, 66), .4, 1.10), summer=((98, 130, 58), .8, 1.0), autumn=((166, 148, 78), .3, 1.10), winter=((168, 148, 110), .2, 1.05)); lf = dict(spring=(mix((142, 172, 76), (118, 154, 66), t), .16, 1.16), summer=(mix((88, 122, 50), (110, 140, 58), t), .22, 1.0), autumn=(mix((208, 158, 58), (186, 118, 50), t), .16, 1.16)); q = z['leaf']; thin = ss(-.7, .5, noise((1.8, 2.2), 81) + .5 * noise((6, 7), 82)); worn = ss(-1.0, .1, noise((1.6, 2.), 83) + .5 * noise((7, 9), 84))
    for s in SEASONS:
        a, b = (tint(z['c'], *v) for v in (leaf[s], pine[s])); cb = blend([(z['leafy'] * .92, a), (z['pine'] * .78, b)]); f = over(np.dstack([tint(z['mea'], *reed[s]), z['reed'] * .96]), np.dstack([tint(z['mea'], *bush[s]), z['bush'] * (.96 if s != 'winter' else .80)])); f = over(f, np.dstack([tint(z['blade'], *tuft[s]), z['tuft']])); cf = None
        if s in lf: cf = np.dstack([tint(q[..., :3], *lf[s]), q[..., 3] * (thin * .92 if s == 'spring' else worn if s == 'autumn' else 1.) * 255])
        out[s] = (cb, cf, f * np.array([1, 1, 1, 255.]))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-roztocze')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    z = zones(R.build()); n = {'trunks': save(tree(), a.out / 'trunks_front.png')}; an = [dict(id='beach_tree', kind='drzewo na plaży po lewej', plane='main', foot_xy=list(FOOT), crown='zwisające gałęzie u górnej krawędzi; reszta korony poza kadrem')]; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m))
    for s, (b, k, f) in layers(z).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(k, a.out / f'crowns_{s}_front.png') if k is not None else None, save(f, a.out / f'ground_{s}.png')]
    for i, (k, x, y, s, _) in enumerate(BUSHES, 1): an.append(dict(id=f'bush_{i}', kind='krzew na łące trzcinowej', plane='main', foot_xy=[x, y], scale=s))
    for k, kind, pl in (('leafy', 'drzewa liściaste w lesie za łąką', 'back'), ('pine', 'sosny w lesie za łąką', 'back'), ('reed', 'łąka trzcinowa za stawem', 'main'), ('tuft', 'kępy trawy na plaży', 'main')): m = z[k] > .3; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=len(an)), ensure_ascii=False))

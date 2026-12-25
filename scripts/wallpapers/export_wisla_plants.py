#!/usr/bin/env python3
"""Vistula valley TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2.

trunks_front: bare floodplain trees of the island and both banks. Two photographed specimens, both CC BY-SA 4.0 on Wikimedia Commons:
a lime (Horst Bechtel) and an ash (PanRedaktor); the layer is a CC BY-SA 4.0 adaptation. Heights follow the perspective of the plain, twigs end at the outline of the summer crowns.
crowns_<season>_front: leaves of those trees, the project's own master (none in winter).
crowns_<season>_back: woods and fields of the far plain.
ground_<season>: meadows, reeds, fields and the far hedges of the river plane, grass of the near bank.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_wisla_base_v2 as R
from export_mszczonow_trunks import bend
from export_pomorskie_plants import blend, hues, mix, save, specimens, tint
from repair_wisla_base_v2 import H, HOR, L, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); HAZE = np.array([139, 143, 147.])
# trees whose foot is seen in the master: id, specimen, foot x, foot y, height
SEEN = [('willow_near', 'lime', 1556, 709, 138), ('tree_right_edge', 'ash', 1650, 752, 140), ('willow_mid', 'lime', 1380, 645, 92), ('willow_behind', 'ash', 1424, 628, 112), ('poplar_near', 'lime', 1528, 610, 118), ('shrub_a', 'lime', 1288, 688, 64), ('shrub_b', 'ash', 1370, 709, 70), ('shrub_pond', 'lime', 1270, 624, 40),
        ('island_tree', 'lime', 644, 561, 72), ('island_shrub', 'ash', 578, 556, 48), ('island_willow', 'lime', 928, 543, 84), ('island_willow_b', 'ash', 966, 528, 72), ('left_tall', 'ash', 90, 358, 58), ('left_trunk', 'lime', 207, 388, 62), ('left_willow', 'lime', 18, 455, 82), ('left_bright', 'lime', 50, 446, 48), ('right_oak', 'ash', 1522, 466, 84), ('right_mid', 'lime', 1450, 372, 58)]


def trees(r):
    """Feet spread over the wooded ground, closer together with distance; every tree fits under the summer outline."""
    S = specimens(); rng = np.random.default_rng(12); full = ndi.binary_closing(np.pad(r['tree'] > .5, 9, mode='edge'), iterations=3)[9:-9, 9:-9]; low = ndi.maximum_filter1d(full, 41, axis=0, origin=20); e = ndi.distance_transform_edt(np.pad(low, 12, mode='edge'))[12:-12, 12:-12] / (.05 * np.maximum(Y - HOR, 0) + 1.5); room = ss(-.1, 1.5, e - .12 * np.clip(noise((1.1, 1.1), 55), -1.2, 1.9)); stem = np.zeros((H, W)); lum = g(r['leaf'] @ L, (4, 5))
    sp = {k: [bend(s, a, w, p, l) for a, w, p, l in ((30, 170, .8, -14), (24, 210, 2.6, 10), (36, 160, 4.4, 14), (20, 300, 1.6, -6))] for k, (s, _) in S.items()}; prem = {k: [np.dstack([q[..., :3] * q[..., 3:] / 255., q[..., 3]]).astype(np.float32) for q in v] for k, v in sp.items()}
    feet = [(x, y, h, k, i) for i, k, x, y, h in SEEN]; ok = full & (r['land'] > .5) & ((r['ground'] > .5) | (r['under'] < .02)); ys, xs = np.nonzero(ok); o = rng.permutation(len(ys))
    for j in o[:60000]:
        x, y = int(xs[j]), int(ys[j]); z = (y - HOR); h = .31 * z * rng.uniform(.72, 1.18) * (1.15 - .3 * float(ss(70, 105, lum[y, x]))); col = full[max(0, int(y - h * .92)):y + 1, x]; n = int((~col[::-1]).argmax()) if not col.all() else len(col); h2 = h if n >= h * .9 else n * 1.06
        if h2 < .45 * h or h2 < 9: continue
        if any(abs(x - a) < .47 * (h2 + c) * .5 and abs(y - b) < .24 * (h2 + c) * .5 for a, b, c, *_ in feet): continue
        feet.append((x, y, h2, 'lime' if rng.random() < .55 else 'ash', None))
    out = np.zeros((H, W, 4)); an = []; foot = {k: v[1] for k, v in S.items()}
    for n, (x, y, h, kind, name) in enumerate(sorted(feet, key=lambda f: f[1])):
        i = int(rng.integers(4)); q = prem[kind][i]; flip = rng.random() < .5; k = h / 1190.; sx = rng.uniform(.95, 1.25) * (1.25 if h < .2 * (y - HOR) else 1); fx, fy = foot[kind]; q = q[:, ::-1] if flip else q; fx = q.shape[1] - 1 - fx if flip else fx; t = cv2.resize(q, None, fx=k * sx, fy=k, interpolation=cv2.INTER_AREA); hh, ww = t.shape[:2]; x0, y0 = round(x - fx * k * sx), round(y - fy * k)
        a, b, c, d = max(x0, 0), max(y0, 0), min(x0 + ww, W), min(y0 + hh, H); t = t[b - y0:d - y0, a - x0:c - x0]; al = t[..., 3:] / 255.; rgb = t[..., :3] / np.maximum(al, 1e-3); hz = .10 + .42 * float(ss(560, 250, y)); top = np.clip(1 - np.arange(b - y0, d - y0) / (fy * k), 0, 1)[:, None, None]; rgb = (rgb * (1.08 + rng.uniform(-.14, .22)) + 4) * (1 + .30 * top * np.array([1.04, .99, .92])); rgb = rgb * (1 - hz) + HAZE * hz; al = np.clip(al * (1.05 + .25 * float(ss(90, 30, h)) - .30 * top), 0, 1); out[b:d, a:c] = over(out[b:d, a:c], np.dstack([rgb, al]))
        q = np.s_[max(int(y - .55 * h), 0):min(int(y + 3), H), max(int(x - .16 * h), 0):min(int(x + .16 * h) + 1, W)]; stem[q] = np.maximum(stem[q], ss(.55, .35, (y - Y[q]) / h) * ss(.16, .09, np.abs(X[q] - x) / h))
        an.append(dict(id=name or f'tree_{n:03d}', kind='drzewo łęgowe' if h > .2 * (y - HOR) else 'krzew lub młode drzewo', specimen=kind, layer='trunks_front.png', plane='main', foot_xy=[int(x), int(y)], height_px=round(float(h), 1), foot_seen_in_master=name is not None, mirrored=bool(flip)))
    out[..., 3] *= np.maximum(room, stem) * 255; return out, an, [(x, y, h) for x, y, h, *_ in feet]


def zones(r):
    B = r['base'][..., :3].astype(float); al = r['base'][..., 3] / 255.; s = g(B, (.7, .7, 0)); ex = s[..., 1] - (s[..., 0] + s[..., 2]) / 2; rb = s[..., 0] - s[..., 2]; lu = g(B @ L, .8); land = r['land'] * al
    plain = np.clip(g((R.poly(PLAIN) > .5) * (r['under'] < .5) * 1., .8), 0, 1); low = g(B @ L, 2.2); sd = np.sqrt(np.maximum(g((B @ L) ** 2, 2.2) - low ** 2, 0)); smooth = ss(6.5, 3.5, sd) * ss(12, 18, g(ex, 1.5)) * ss(62, 70, low) * (Y > 236); smooth = g(ndi.binary_opening(smooth > .5, np.ones((3, 9))) * 1., .7); field = plain * np.maximum(ss(94, 108, lu), smooth) * land; wood = plain * land - field; veg = (1 - plain) * land * np.maximum(ss(5, 12, ex), ss(76, 62, lu))
    z = dict(B=B, field=field, wood=wood.clip(0, 1), veg=veg, straw=veg * ss(56, 74, g(rb, 1.2)), sand=((1 - plain) * land - veg).clip(0), land=land, leaf=r['leaf'], tree=r['tree'], green=ss(12, 24, g(ex, 1.5)) * ss(70, 50, g(rb, 1.5))); z['grass'] = (z['veg'] - z['straw']).clip(0); return z


PLAIN = [(-9, 170), (1681, 170), (1681, 354), (1600, 348), (1560, 331), (1500, 301), (1440, 278), (1370, 257), (1300, 252), (1236, 268), (1180, 262), (1100, 244), (1000, 230), (960, 224), (960, 262), (836, 262), (830, 236), (828, 252), (760, 268), (640, 286), (640, 253), (520, 261), (430, 273), (400, 284), (340, 295), (300, 307), (240, 323), (190, 331), (-9, 332)]


def owner(r, feet):
    """Nearest crown centre decides which tree a leaf belongs to; every tree turns its own colour in autumn."""
    best = np.full((H, W), 1e9, np.float32); o = np.zeros((H, W), int); wob = 4 * noise((3, 3), 31)
    for n, (x, y, h) in enumerate(feet):
        a, b, c, d = max(int(x - h), 0), max(int(y - 1.5 * h), 0), min(int(x + h), W), min(int(y + .5 * h), H); q = np.s_[b:d, a:c]; e = np.hypot((X[q] - x + wob[q] * h / 60) / .42, (Y[q] - y + .55 * h + wob[q] * h / 60) / .5) / h; m = e < best[q]; best[q] = np.where(m, e, best[q]); o[q] = np.where(m, n, o[q])
    return o


def layers(z, r, feet):
    out = {}; u, t = ss(-1, 1.2, noise((3, 5), 71)), ss(-1, 1, noise((7, 18), 72)); own = owner(r, feet); q = np.random.default_rng(8).uniform(0, 1, len(feet)); tone_ = g(q[own], 1.2); big = ss(-1.2, 1.2, noise((6, 14), 73)); lf = z['leaf']; ll = g(lf @ L, .8); grey = ss(24, 12, g(lf[..., 1] - (lf[..., 0] + lf[..., 2]) / 2, 3)); gr = z['green'][..., None]
    wood = dict(spring=(mix((108, 138, 82), (124, 146, 92), u), .45, 1.10), summer=(mix((82, 110, 80), (92, 118, 84), u), .85, 1.0), autumn=(mix((150, 122, 78), (112, 114, 84), np.clip(big * .7 + u * .3, 0, 1)), .35, 1.08), winter=(mix((118, 112, 106), (104, 102, 100), u), .25, .95))
    F = lambda a, b: np.array(a, float) * gr + np.array(b, float) * (1 - gr); field = dict(spring=(F((118, 156, 72), (146, 166, 88)), .35, 1.0), summer=(F((116, 142, 74), (190, 168, 110)), .85, 1.0), autumn=(F((126, 140, 78), (156, 130, 94)), .35, .90), winter=(F((128, 128, 88), (142, 126, 104)), .35, .88))
    grass = dict(spring=(mix((112, 150, 58), (130, 158, 72), t), .35, 1.06), summer=(mix((100, 128, 54), (112, 134, 60), t), .75, 1.0), autumn=(mix((146, 134, 70), (124, 124, 64), t), .35, .98), winter=(mix((140, 126, 92), (122, 112, 82), t), .22, .92)); straw = dict(spring=(mix((142, 156, 78), (124, 150, 66), t), .35, 1.0), summer=(mix((158, 146, 82), (140, 142, 72), t), .75, 1.0), autumn=(mix((174, 146, 88), (156, 126, 76), t), .35, .98), winter=(mix((162, 144, 110), (146, 128, 98), t), .25, .94))
    young = np.maximum(ss(-.5, .6, noise((1.4, 1.8), 81) + .5 * noise((5, 6), 82)), .4) * ss(30, 62, ll); worn = ss(-1.5, -.2, noise((1.4, 1.8), 83) + .7 * noise((6, 8), 84) + .6 * (1 - 2 * tone_))
    leaf = dict(spring=(mix(mix((126, 162, 66), (152, 176, 84), tone_), (150, 166, 112), grey), .25, 1.18), summer=(mix(mix((84, 114, 48), (98, 124, 56), tone_), (108, 122, 82), grey), .85, 1.0), autumn=(mix(hues((122, 128, 58), (196, 150, 56), (176, 104, 50), np.clip(.85 * tone_ + .15 * u, 0, 1)), (172, 158, 84), grey * .7), .20, 1.18))
    for s in SEASONS:
        parts = [*([(z['sand'] * .75, tint(z['B'], (150, 140, 128), .15, .92))] if s == 'winter' else []), (z['wood'] * .92, tint(z['B'], *wood[s])), (z['field'] * .9, tint(z['B'], *field[s])), (z['grass'] * .95, tint(z['B'], *grass[s])), (z['straw'] * .95, tint(z['B'], *straw[s]))]; f = blend(parts); b = f.copy(); b[..., 3] *= r['occ']['back'] > 0; c = None
        if s in leaf: c = np.dstack([tint(lf, *leaf[s]), z['tree'] * (young * .96 if s == 'spring' else np.maximum(worn, .28) if s == 'autumn' else 1.) * 255])
        out[s] = (b, c, np.dstack([f[..., :3], f[..., 3] * (r['occ']['main'] > 0)]))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-dolina-wisly')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); z = zones(r); t, an, feet = trees(r); n = {'trunks': save(t, a.out / 'trunks_front.png'), 'trees': len(feet)}; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m))
    for s, (b, c, f) in layers(z, r, feet).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(c, a.out / f'crowns_{s}_front.png') if c is not None else None, save(f, a.out / f'ground_{s}.png')]
    for k, kind, pl in (('wood', 'dalekie lasy, zadrzewienia śródpolne i dalsza część lewego brzegu', 'back, main'), ('field', 'pola za brzegami', 'back, main'), ('grass', 'łąki zalewowe, szuwary i zioła na brzegach', 'main, front'), ('straw', 'suche trawy', 'main, front')): m = z[k] > .4; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(n, ensure_ascii=False))

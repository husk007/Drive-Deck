#!/usr/bin/env python3
"""Pojezierze Pomorskie TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2.

trunks_front: bare trees below the viewpoint, one for every crown of the master. Two photographed specimens, both CC BY-SA 4.0 on Wikimedia Commons:
a lime (Horst Bechtel) and an ash (PanRedaktor); the layer is a CC BY-SA 4.0 adaptation. Twigs end at the outline of the summer crowns.
crowns_<season>_front: leaves of that belt, the project's own master (none in winter).
crowns_<season>_back: woods and fields of the hills beyond the lake.
ground_<season>: trees and reeds of the headlands, near shore, and the grass slope.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_pomorskie_base_v2 as R
from export_mszczonow_trunks import bend, lime, place
from export_wiskitki_trunks import K, ash
from repair_pomorskie_base_v2 import H, L, REPO, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); CAND = REPO / 'assets/wallpapers/candidates'; HAZE = np.array([139, 141, 142.])
LIME = CAND / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'; ASH = CAND / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'
# id, specimen, foot x, top row of the crown, share of the height sunk behind the slope, horizontal stretch, haze, mirrored, bend, pale bark
TREES = [('oak_far_left', 'lime', 28, 540, .10, 1.0, .16, 0, (30, 170, .8, -14), 0), ('oak_left', 'lime', 132, 534, .10, 1.05, .16, 1, (34, 160, 2.1, 10), 0), ('oak_left_gap', 'ash', 214, 574, .12, .95, .16, 0, (20, 300, 1.2, 8), 0),
         ('tree_mid_gap', 'lime', 372, 596, .12, .9, .16, 1, (30, 180, 3.3, 12), 0), ('tree_beside_birch', 'ash', 566, 548, .12, .82, .14, 1, (22, 320, .4, 10), 0), ('oak_main_back', 'ash', 716, 500, .14, 1.05, .12, 0, (24, 300, 2.2, -16), 0),
         ('oak_crest_a', 'lime', 1066, 456, .12, 1.15, .14, 0, (32, 190, 1.7, 12), 0), ('oak_crest_b', 'lime', 1196, 462, .12, 1.0, .14, 1, (30, 170, 4.4, -10), 0), ('oak_crest_c', 'ash', 1276, 460, .14, .9, .14, 0, (20, 330, 3.0, 6), 0),
         ('birch_left', 'lime', 296, 492, .04, .60, .05, 0, (22, 210, 1.1, -10), 1), ('birch_right', 'lime', 482, 476, .04, .86, .05, 1, (26, 190, 2.7, -8), 1), ('oak_main', 'lime', 838, 474, .06, 1.10, .04, 0, (34, 180, 5.0, 10), 0),
         ('tree_right_a', 'lime', 1352, 486, .26, 1.5, .08, 1, (30, 170, .3, 14), 0), ('tree_right_b', 'ash', 1452, 470, .26, 1.5, .06, 0, (22, 300, 1.9, 8), 0), ('tree_right_c', 'lime', 1560, 384, .10, 1.2, .04, 1, (32, 200, 3.8, -12), 0), ('tree_right_edge', 'ash', 1652, 386, .12, 1.2, .0, 1, (20, 320, 4.6, 10), 0),
         ('shrub_far_left', 'lime', 26, 640, .30, 1.35, .0, 1, (30, 170, 2.9, 8), 0), ('shrub_left', 'lime', 180, 632, .24, 1.45, .0, 0, (36, 160, 1.4, -10), 0), ('shrub_left_b', 'ash', 268, 668, .30, 1.3, .0, 1, (22, 300, .9, 8), 0), ('shrub_mid', 'lime', 548, 672, .34, 1.9, .0, 1, (34, 170, 4.8, 12), 0), ('shrub_mid_a', 'ash', 456, 738, .36, 1.6, .0, 0, (22, 300, 3.9, 8), 0),
         ('shrub_mid_b', 'ash', 660, 690, .32, 1.6, .0, 0, (24, 310, 2.6, -8), 0), ('shrub_mid_c', 'lime', 772, 654, .30, 1.7, .0, 0, (32, 180, .5, 10), 0), ('tree_front', 'lime', 1002, 500, .10, 1.2, .0, 0, (34, 180, 3.1, -14), 0), ('shrub_right_a', 'ash', 1136, 578, .30, 1.5, .0, 1, (22, 320, 1.5, 8), 0), ('shrub_right_b', 'lime', 1246, 560, .32, 1.7, .0, 1, (32, 170, 5.4, 12), 0), ('shrub_right_c', 'lime', 1610, 430, .30, 1.7, .0, 0, (34, 160, 2.3, -8), 0)]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def specimens():
    s = np.pad(lime(Image.open(LIME)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(ASH)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k))
    p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.LANCZOS)) for i in range(4)]).clip(0, 255); p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = max(round(1334 - fy), 0); return {'lime': (s, (593, 1334)), 'ash': (np.pad(p, ((pad, 40), (0, 0), (0, 0))), ((716 * K + 160) * k, fy + pad))}


def trees(r):
    """Bare belt; the feet stand on the hidden part of the slope behind the crest."""
    S = specimens(); out = np.zeros((H, W, 4)); an = []; full = ndi.binary_closing(np.pad(r['tree'] > .5, 9, mode='edge'), iterations=4)[9:-9, 9:-9] | (r['d'] > -30); room = np.clip(g(full * 1., 1.6) * 2.4 - 1.25, 0, 1)
    for i, kind, x, top, sunk, sx, hz, flip, b, pale in TREES:
        crest = r['crest'][int(np.clip(x, 0, W - 1))]; h = (crest - top) / (1 - sunk); y = top + h; src, foot = S[kind]; t = place(bend(src, *b), foot, h / 1190., sx, (x, y), bool(flip)); m = t[..., 3] / 255.
        if pale: thick = ss(.55, .95, g(m, .8)) * ss(top + .15 * h, top + .5 * h, Y); spots = ss(.3, 1.4, noise((1.0, 2.4), 41)); c = np.array([176, 172, 162]) * (1 - .55 * spots[..., None]); t[..., :3] = t[..., :3] * (1 - .85 * thick[..., None]) + c * .85 * thick[..., None]; t[..., :3] = t[..., :3] * .9 + np.array([96, 70, 66]) * .1
        t[..., :3] = t[..., :3] * (1 - hz) + HAZE * hz; m = np.clip(m * 1.12, 0, 1); out = over(out, np.dstack([t[..., :3], m])); v = np.nonzero(m * room > .1); an.append(dict(id=i, kind='brzoza (umowna)' if pale else 'drzewo liściaste' if sunk < .22 else 'krzew lub niskie drzewo', specimen=kind, layer='trunks_front.png', plane='main', foot_xy=[x, round(float(y), 1)], crest_y=round(float(crest), 1), foot_hidden_behind_slope=True, mirrored=bool(flip), bbox_xyxy=[int(v[1].min()), int(v[0].min()), int(v[1].max()) + 1, int(v[0].max()) + 1]))
    out[..., 3] *= room * 255; return out, an


def zones(r):
    F, N, B = r['far'][..., :3].astype(float), r['near'][..., :3].astype(float), r['main'][..., :3].astype(float); up = r['occ']['back'] * (1 - r['occ']['main']); ex = lambda c: c[..., 1] - (c[..., 0] + c[..., 2]) / 2; vis = 1 - r['front']
    z = dict(F=F, N=N, B=B, up=up); z['field'] = up * ss(112, 130, g(F @ L, .7)) * (Y > 256); z['far_wood'] = (up - z['field']).clip(0); hd = r['head'] * vis; lo = g(ndi.binary_opening((B @ L > 84) & (Y > 384), np.ones((3, 9))) * 1., 1)
    z['reed'] = hd * np.clip(lo * 1.6, 0, 1) * (Y > 384); z['wood'] = (hd - z['reed']).clip(0); lw = g(B @ L, (.8, 1)); z['fringe'] = r['reed'] * vis; z['soil'] = r['soil'] * vis; z['turf'] = r['front']
    warm = g(N[..., 0] - N[..., 1], 1.2); z['green'] = z['turf'] * ss(6, -14, warm); z['straw'] = z['turf'] - z['green']; z['leaf'] = r['leaf']; z['tree'] = r['tree']; return z


def tint(c, col, keep, gain): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 238)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1) * 255])


def hues(a, b, c, u): return np.where((u < .5)[..., None], mix(a, b, u * 2), mix(b, c, np.clip(u * 2 - 1, 0, 1)))


def owner(r):
    """Which tree a leaf belongs to: nearest crown centre, borders bent by the light on the leaves. Every tree turns its own colour in autumn."""
    best = np.full((H, W), 1e9); o = np.zeros((H, W), int); wob = 9 * noise((7, 7), 31)
    for n, (i, _, x, top, sunk, sx, *q) in enumerate(TREES):
        h = r['crest'][int(np.clip(x, 0, W - 1))] - top; low = sunk > .22; d = np.hypot((X - x + wob) / (.42 * h * sx), (Y - top - (.52 if low else .40) * h + wob) / (.52 * h)) - .12 * low; m = d < best; best = np.where(m, d, best); o = np.where(m, n, o)
    return o


def layers(z, r):
    out = {}; u, t = ss(-1, 1.2, noise((3, 5), 71)), ss(-1, 1, noise((7, 18), 72)); own = owner(r); q = np.random.default_rng(8).uniform(0, 1, len(TREES)); tone_ = g(q[own], 3); pale = g(np.array([k[-1] for k in TREES], float)[own], 3); big = ss(-1.2, 1.2, noise((6, 8), 73))
    wood = dict(spring=(mix((112, 146, 66), (138, 162, 86), u), .30, 1.14), summer=(mix((78, 108, 52), (92, 120, 58), u), .62, 1.0), autumn=(hues((104, 116, 58), (176, 136, 56), (170, 114, 54), np.clip(big * .6 + u * .4, 0, 1)), .22, 1.16), winter=(mix((118, 106, 94), (100, 94, 88), u), .10, .90))
    far = dict(spring=((108, 140, 104), .55, 1.10), summer=((84, 116, 100), .85, 1.0), autumn=(mix((150, 126, 88), (112, 116, 92), u), .35, 1.06), winter=((116, 116, 118), .30, .98)); field = dict(spring=((142, 166, 90), 1.0), summer=((186, 172, 110), 1.0), autumn=((158, 136, 94), .92), winter=((146, 132, 108), .92))
    reed = dict(spring=((150, 154, 90), .25, 1.04), summer=((104, 126, 68), .5, 1.0), autumn=((178, 148, 88), .2, 1.08), winter=((174, 152, 112), .16, 1.10)); soil = dict(spring=((112, 134, 62), .25, 1.05), summer=((92, 112, 54), .30, .95), autumn=((142, 104, 60), .25, 1.05), winter=((118, 98, 74), .3, .98))
    straw = dict(spring=(mix((146, 156, 78), (120, 150, 62), t), .30, .92), summer=(mix((176, 156, 88), (150, 150, 74), t), .60, .98), autumn=(mix((178, 146, 86), (160, 124, 74), t), .35, .94), winter=(mix((164, 146, 112), (146, 126, 96), t), .20, .90)); grn = dict(spring=((108, 148, 56), .35, 1.05), summer=((104, 134, 54), .65, .95), autumn=((138, 132, 66), .30, .95), winter=((136, 122, 84), .18, .88))
    young = ss(-.5, .6, noise((1.6, 2.0), 81) + .5 * noise((6, 7), 82)); worn = ss(-1.5, -.2, noise((1.6, 2.0), 83) + .7 * noise((8, 10), 84) + .5 * (1 - 2 * tone_)); edge = ss(.0, .6, z['tree']); lf = z['leaf']; l5 = g(lf @ L, 5); young = np.maximum(young, .35) * ss(34, 74, g(lf @ L, 1.2))
    leaf = dict(spring=(mix(mix((130, 164, 66), (156, 178, 84), tone_), (150, 172, 88), pale), .18, 1.24), summer=(mix((84, 116, 46), (98, 126, 54), tone_), .72, .98), autumn=(mix(hues((120, 126, 54), (196, 148, 50), (178, 96, 44), np.clip(.8 * tone_ + .2 * u + .10 * (l5 - 70) / 30, 0, 1)), (208, 172, 66), pale), .16, 1.20))
    for s in SEASONS:
        b = blend([(z['far_wood'] * .9, tint(z['F'], *far[s])), (z['field'] * .85, tint(z['F'], field[s][0], .3, field[s][1]))])
        f = blend([(z['wood'] * .95, tint(z['B'], *wood[s])), (z['reed'] * .95, tint(z['B'], *reed[s])), (z['fringe'] * .95, tint(z['B'], *reed[s])), (z['soil'] * .92, tint(z['B'], *soil[s])), (z['straw'] * .95, tint(z['N'], *straw[s])), (z['green'] * .95, tint(z['N'], *grn[s]))])
        c = None
        if s in leaf: c = np.dstack([tint(lf, *leaf[s]), z['tree'] * (young * .96 if s == 'spring' else np.maximum(worn, .25) if s == 'autumn' else 1.) * 255])
        out[s] = (b, c, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-pojezierze-pomorskie')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); z = zones(r); t, an = trees(r); n = {'trunks': save(t, a.out / 'trunks_front.png')}; bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m))
    for s, (b, c, f) in layers(z, r).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(c, a.out / f'crowns_{s}_front.png') if c is not None else None, save(f, a.out / f'ground_{s}.png')]
    for k, kind, pl in (('far_wood', 'lasy na wzgórzach za jeziorem', 'back'), ('field', 'pola za jeziorem', 'back'), ('wood', 'lasy na dwóch cyplach', 'main'), ('reed', 'szuwar u brzegu cypli', 'main'), ('fringe', 'szuwar na bliskim brzegu', 'main'), ('soil', 'stok pod drzewami', 'main'), ('turf', 'trawy na wzniesieniu widokowym', 'front')): m = z[k] > .4; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=len(an)), ensure_ascii=False))

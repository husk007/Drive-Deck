#!/usr/bin/env python3
"""Zulawy TRUNKS, SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2.

trunks_back: bare trees and shrubs behind the farm and the mound and five lone trees of the fields; trunks_front: three shrubs before the walls.
Two photographed specimens, both CC BY-SA 4.0 on Wikimedia Commons: a lime (Horst Bechtel) and an ash (PanRedaktor); these layers are a CC BY-SA 4.0 adaptation. Twigs end at the outline of the summer crowns.
crowns_<season>_back: fields, hedges and the leaves of the back trees; crowns_<season>_front: leaves of the shrubs before the walls (none in winter).
ground_<season>: turf of the yard, the mound and the near meadow with its weeds.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zulawy_base_v2 as R
from export_mszczonow_trunks import bend, place
from export_pomorskie_plants import hues, mix, save, specimens, tint
from repair_zulawy_base_v2 import H, L, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); HAZE = np.array([139, 143, 146.])
# id, specimen, foot x, foot y, top row, horizontal stretch, haze, mirrored, bend
BACK = [('field_a', 'lime', 1258, 523, 476, 1.0, .46, 0, (30, 170, .8, -10)), ('field_b', 'ash', 1425, 529, 472, 1.15, .36, 0, (22, 300, 1.2, 8)), ('field_c', 'lime', 1562, 531, 476, 1.05, .36, 1, (30, 180, 2.4, 8)), ('field_d', 'lime', 717, 524, 474, 1.0, .46, 1, (28, 170, 3.3, 8)), ('field_e', 'ash', 366, 563, 498, .95, .30, 1, (22, 300, .5, 8)),
        ('yard_far_left', 'ash', 8, 652, 488, 1.0, .10, 0, (20, 300, 1.4, 8)), ('yard_left', 'lime', 74, 654, 432, .95, .08, 1, (30, 170, 2.2, 12)), ('yard_big', 'lime', 160, 660, 346, 1.0, .05, 0, (34, 170, 5.0, 8)), ('yard_big_right', 'ash', 256, 660, 388, .95, .06, 1, (24, 310, .9, -12)), ('yard_low', 'ash', 306, 640, 470, .8, .10, 0, (22, 300, 3.0, 8)),
        ('barn_left', 'lime', 508, 652, 392, .95, .06, 1, (32, 180, 1.1, -10)), ('barn_right', 'lime', 584, 652, 394, 1.0, .06, 0, (30, 170, 3.8, 14)), ('barn_low', 'ash', 654, 640, 506, .9, .10, 1, (22, 300, 2.0, 8)), ('mound_tree', 'lime', 800, 648, 458, 1.0, .06, 0, (30, 180, 4.4, -8)),
        ('shrub_hedge', 'ash', 424, 602, 532, 1.3, .18, 0, (20, 300, 2.6, 6)), ('shrub_a', 'lime', 672, 668, 562, 1.25, .04, 1, (30, 160, .3, 10)), ('shrub_b', 'ash', 712, 668, 548, 1.2, .04, 0, (22, 300, 1.8, -8)), ('shrub_c', 'lime', 762, 656, 566, 1.3, .04, 0, (34, 170, 2.9, 8)), ('shrub_right_a', 'ash', 1204, 652, 572, 1.2, .04, 1, (22, 320, 3.6, 8)), ('shrub_right_b', 'lime', 1258, 668, 592, 1.35, .04, 0, (30, 170, 1.6, -8)), ('shrub_right_c', 'ash', 1290, 672, 614, 1.2, .04, 0, (20, 300, .7, 8))]
FRONT = [('bush_a', 'lime', 34, 858, 612, .85, .0, 0, (34, 180, 3.1, 14)), ('bush_b', 'ash', 58, 858, 640, 1.15, .0, 1, (22, 320, 1.5, 8)), ('bush_c', 'lime', 112, 852, 648, 1.0, .0, 1, (32, 170, 5.4, -12)), ('wall_shrub_barn', 'lime', 488, 732, 620, 1.05, .0, 1, (30, 170, 4.8, 8)), ('wall_shrub_house', 'ash', 380, 748, 690, 1.6, .0, 0, (22, 300, 3.9, 8))]


def trees(rows, al, S, pad):
    out = np.zeros((H, W, 4)); an = []; full = ndi.binary_closing(np.pad(al > .4, 12, mode='edge'), iterations=6)[12:-12, 12:-12] | pad; room = np.clip(g(full * 1., 1.6) * 2.4 - 1.0, 0, 1)
    for i, kind, x, y, top, sx, hz, flip, b in rows:
        src, foot = S[kind]; t = place(bend(src, *b), foot, (y - top) / 1190., sx, (x, y), bool(flip)); m = t[..., 3] / 255.; t[..., :3] = t[..., :3] * (1 - hz) + HAZE * hz; m = np.clip(m * 1.12, 0, 1); rm = room if not i.startswith('field') else np.ones((H, W)); m = m * rm; o = over(out, np.dstack([t[..., :3], m])); out = o; v = np.nonzero(m > .1)
        an.append(dict(id=i, kind='krzew' if 'shrub' in i or 'bush' in i else 'drzewo liściaste', specimen=kind, foot_xy=[x, y], mirrored=bool(flip), bbox_xyxy=[int(v[1].min()), int(v[0].min()), int(v[1].max()) + 1, int(v[0].max()) + 1]))
    out[..., 3] *= 255; return out, an


def bare(r):
    S = specimens(); d = r['near_y']; near = (Y > d - 6) & (Y < d + 60); feet = np.zeros((H, W), bool)
    for q in BACK[5:]: feet |= (np.abs(X - q[2]) < 5) & (Y > (q[3] + q[4]) / 2) & (Y <= q[3] + 2)
    b, ab = trees(BACK, r['tree'], S, near | feet); feet = np.zeros((H, W), bool)
    for q in FRONT: feet |= (np.abs(X - q[2]) < 5) & (Y > (q[3] + q[4]) / 2) & (Y <= q[3] + 2)
    f, af = trees(FRONT, r['shrub'], S, feet); return b, ab, f, af


def zones(r, tb):
    F, B = r['far'][..., :3].astype(float), r['near'][..., :3].astype(float); up = r['far'][..., 3] / 255.; free = 1 - tb[..., 3] / 255.; ar = 1 - r['arch'][..., 3] / 255.; lu = F @ L; z = dict(F=F, B=B, up=up)
    warm = g(F[..., 0] - F[..., 1], 1.); stub = ss(6, 18, warm) * ss(526, 536, Y); dark = ss(118, 98, g(lu, .7)); z['wood'] = up * dark * (Y < 548) ; z['stub'] = (up * np.maximum(stub, ss(546, 552, Y)) - z['wood']).clip(0); z['green'] = (up - z['stub'] - z['wood']).clip(0) * ss(488, 494, Y); z['horizon'] = (up - z['stub'] - z['wood'] - z['green']).clip(0); z['free'] = free
    nr = r['near'][..., 3] / 255. * ar; w2 = g(B[..., 0] - B[..., 1], 1.); lb = g(B @ L, .8); z['turf'] = nr; z['weed'] = nr * ss(62, 46, lb) * (Y > 600); z['straw'] = (nr - z['weed']).clip(0) * ss(-8, 8, w2); z['grass'] = (nr - z['weed'] - z['straw']).clip(0); return z


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1) * 255])


def layers(z, r, tb):
    out = {}; u, t = ss(-1, 1.2, noise((3, 5), 71)), ss(-1, 1, noise((7, 18), 72)); big = ss(-1.2, 1.2, noise((9, 9), 73)); lf, sc = r['leaf'], r['shrub_c']
    stub = dict(spring=((116, 154, 68), .22, .92), summer=((206, 176, 110), .7, 1.0), autumn=((138, 112, 82), .22, .80), winter=((132, 116, 94), .22, .86)); grn = dict(spring=((122, 164, 74), .4, 1.04), summer=((132, 156, 92), .7, 1.0), autumn=((140, 146, 88), .4, .96), winter=((134, 132, 100), .28, .92))
    wood = dict(spring=((112, 142, 78), .4, 1.15), summer=((82, 108, 72), .8, 1.0), autumn=(mix((158, 122, 66), (118, 118, 72), big), .3, 1.12), winter=((112, 104, 98), .16, 1.05)); hor = dict(spring=((130, 146, 140), .8, 1.), summer=((128, 142, 142), .9, 1.), autumn=((144, 138, 130), .75, 1.), winter=((136, 136, 138), .6, 1.))
    grass = dict(spring=((104, 150, 56), .35, 1.04), summer=((112, 138, 60), .72, 1.0), autumn=((134, 134, 68), .32, .95), winter=((138, 126, 88), .18, .90)); straw = dict(spring=(mix((142, 154, 76), (118, 148, 62), t), .32, .96), summer=(mix((172, 154, 90), (150, 148, 78), t), .62, 1.0), autumn=(mix((172, 142, 86), (156, 124, 76), t), .35, .95), winter=(mix((162, 144, 112), (146, 126, 98), t), .2, .92))
    weed = dict(spring=((92, 134, 52), .4, 1.2), summer=((70, 96, 44), .8, 1.0), autumn=((130, 98, 54), .3, 1.15), winter=((116, 98, 74), .2, 1.2)); young = ss(-.5, .6, noise((1.6, 2.0), 81) + .5 * noise((6, 7), 82)); young = np.maximum(young, .30); worn = np.maximum(ss(-1.5, -.2, noise((1.6, 2.0), 83) + .7 * noise((8, 10), 84)), .22)
    own = np.interp(X[0], [0, 40, 70, 200, 260, 330, 400, 460, 540, 590, 690, 720, 770, 850, 1180, 1230, 1300], [.15, .2, .55, .6, .75, .8, .95, .5, .45, .85, .8, .55, .7, .25, .5, .8, .6])[None] * np.ones((H, W)); tn = np.clip(own + .16 * noise((14, 10), 85) * .7, 0, 1); l5 = g(lf @ L, 5)
    leaf = dict(spring=(mix((130, 164, 66), (158, 178, 84), tn), .18, 1.24), summer=(mix((84, 116, 46), (102, 122, 52), tn), .80, 1.0), autumn=(hues((118, 126, 54), (196, 148, 50), (178, 98, 44), np.clip(tn * .85 + .2 * u + .1 * (l5 - 70) / 30, 0, 1)), .16, 1.22))
    for s in SEASONS:
        b = blend([(z['wood'] * .92, tint(z['F'], *wood[s])), (z['stub'] * .92, tint(z['F'], *stub[s])), (z['green'] * .9, tint(z['F'], *grn[s])), (z['horizon'] * .5, tint(z['F'], *hor[s]))]); b[..., 3] *= z['free']; c = None; seen = 1 - ndi.binary_erosion(r['occ']['main'] > .98, iterations=4)
        if s in leaf:
            k = young * .96 if s == 'spring' else worn if s == 'autumn' else 1.; ln = tint(r['base'][..., :3] * 0 + r['lone_c'], leaf[s][0], .5, 1.05); al = np.maximum(r['tree'] * k, 0); b = over(np.dstack([b[..., :3], b[..., 3] / 255.]), np.dstack([ln, r['lone'] * (.9 if s == 'summer' else .75)])); b = over(b, np.dstack([tint(lf, *leaf[s]), al])); b[..., 3] *= 255
            c = np.dstack([tint(sc, *leaf[s]), r['shrub'] * k * 255])
        f = blend([(z['straw'] * .95, tint(z['B'], *straw[s])), (z['grass'] * .95, tint(z['B'], *grass[s])), (z['weed'] * .95, tint(z['B'], *weed[s]))]); b[..., 3] *= seen; out[s] = (b, c, f)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-zulawy')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); tb, ab, tf, af = bare(r); z = zones(r, tb); bx = lambda m: (lambda q: [int(q[1].min()), int(q[0].min()), int(q[1].max()) + 1, int(q[0].max()) + 1])(np.nonzero(m)); n = {'trunks': [save(tb, a.out / 'trunks_back.png'), save(tf, a.out / 'trunks_front.png')]}
    for s, (b, c, f) in layers(z, r, tb).items(): n[s] = [save(b, a.out / f'crowns_{s}_back.png'), save(c, a.out / f'crowns_{s}_front.png') if c is not None else None, save(f, a.out / f'ground_{s}.png')]
    an = [dict(q, layer='trunks_back.png', plane='back') for q in ab] + [dict(q, layer='trunks_front.png', plane='main') for q in af]
    for k, kind, pl in (('stub', 'ściernisko', 'back'), ('green', 'pola za ścierniskiem', 'back'), ('wood', 'miedze i dalekie zadrzewienia', 'back'), ('grass', 'murawa podwórza, nasypu i łąki', 'main + front'), ('straw', 'suche źdźbła', 'main + front'), ('weed', 'zielsko przy ścianach i na łące', 'main + front')): m = z[k] > .4; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, zones=len(an)), ensure_ascii=False))

#!/usr/bin/env python3
"""Wiskitki TRUNKS: bare deciduous trees of the churchyard, registered to BASE V5 / DEPTH V1.

trunks_front.png: one mature ash between the belfry and the clock tower, matted from a CC BY-SA 4.0 photo by PanRedaktor.
trunks_back.png: limes behind the belfry and the church, from the CC BY-SA 4.0 photo by Horst Bechtel (matte shared with Mszczonow).
Both layers are CC BY-SA 4.0 adaptations. Evergreen conifers belong to the seasonal crown layers.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, L, W, bend, lime, over, place, polym, save, ss

K = 1.28                                                                   # polygon coordinates below were read on a 1500x2000 view
# id, foot x, foot y, height px, mirrored, haze of a farther tree, horizontal stretch, bend (amplitude, wavelength, phase, lean)
LIMES = [('lime_right_far', 1640, 820, 330, True, .22, 1.0, (30, 160, 1.1, 24)), ('lime_behind_belfry', 322, 820, 402, True, .10, 1.0, (32, 190, .6, 22)),
         ('lime_gap_left', 554, 813, 338, False, .20, .96, (36, 160, 2.4, -26)), ('lime_gap_right', 768, 814, 436, True, .14, .92, (28, 200, 4.0, 18)),
         ('lime_right', 1556, 819, 428, False, .06, .94, (34, 180, 5.1, 28))]
ASH = dict(id='ash_front', foot=(630, 823), height=505, sx=.97, foot_src=(716, 1752))
ASH_MARKS = dict(first_fork=(722, 1330), bough_left=(640, 1140), bough_right=(860, 990), leader_mid=(660, 760), leader_top=(640, 420), crown_center=(700, 640))


def ash(photo):
    """Straight-alpha ash sprite. Thin twigs: darkening against the local sky; boughs: absolute darkness; stem below the roofs: outline."""
    c = np.asarray(photo.convert('RGB')).astype(float); lu = c @ L; h, w = lu.shape; yy, xx = np.mgrid[0:h, 0:w]; P = lambda q: polym((h, w), [(x * K, y * K) for x, y in q], 2)
    open_ = (lu > ndi.grey_closing(lu, (15, 15)) - 16) * (lu > 95.) * 1.; wt = ndi.gaussian_filter(open_, 7)       # sky seen between twigs, never its local maximum
    sky = np.maximum(ndi.gaussian_filter(lu * open_, 7) / np.maximum(wt, .02), 105); a = np.clip((sky - lu - 20) / (sky - 20 - 52), 0, 1); a = np.maximum(a, np.clip((100 - lu) / 38, 0, 1))
    own = P([(30, 20), (1420, 20), (1420, 900), (1172, 975), (1105, 1012), (1045, 1022), (1000, 1052), (938, 1066), (905, 1118), (902, 1184), (850, 1200), (845, 1292), (590, 1292), (540, 1240), (30, 1235)])
    stem = P([(621, 1284), (626, 1310), (637, 1370), (645, 1440), (652, 1530), (656, 1610), (655, 1680), (661, 1735), (668, 1757), (782, 1757), (778, 1715), (766, 1650), (764, 1560),
              (768, 1480), (776, 1400), (789, 1320), (793, 1284)])
    f = np.clip((1 - ndi.gaussian_filter(own, 9)) * 2, 0, 1) * (xx > 812 * K); a = np.clip((a - f) / np.maximum(1 - f, .02), 0, 1)      # neighbour trees start here: twigs end first
    fork = P([(700, 1200), (714, 1284), (720, 1320), (725, 1356), (731, 1320), (738, 1284), (752, 1200)])                                    # open sky, then a sharp crotch
    mark = ndi.binary_dilation((c[..., 0] - c[..., 2] > 60) & (np.abs(xx / K - 775) < 14) & (np.abs(yy / K - 1262) < 40), np.ones((3, 3)), 6)  # orange paint
    a = np.maximum(np.maximum(a * own * (1 - fork * (yy > 1270 * K)), stem * (1 - fork)), mark)
    a = np.where(ndi.gaussian_filter(a, 7) > .84, np.maximum(a, ndi.grey_closing(a, (9, 9))), a)                                            # bright bark specks
    lab, _ = ndi.label(a > .12, np.ones((3, 3))); a = np.where(ndi.binary_dilation(lab == lab[int(1500 * K), int(700 * K)], np.ones((3, 3)), 2), a, 0)
    lb = lu.copy(); t0, t1 = int(1640 * K), int(1682 * K)                  # barrier tape: bark from directly below it
    lb[t0:t1] = lu[t1:t1 + t1 - t0][::-1]; lb[mark] = 42
    core = a > .97; wt = ndi.gaussian_filter(core * 1., 1.6); lb = np.where(wt > .1, ndi.gaussian_filter(np.where(core, lb, 0), 1.6) / np.maximum(wt, .1), 34)
    low = ss(700 * K, 1500 * K, yy); tex = np.clip((lb - 38) * 1.15, -24, 34) * (.5 + .5 * low)
    side = np.clip((xx / K - 712) / 62, -1, 1) * ss(1250 * K, 1450 * K, yy) * -13                     # round the stem
    rgb = (np.array([76, 68, 59]) + low[..., None] * [8, 7, 5]) * (1 + (tex + side) / 100)[..., None]
    return np.dstack([rgb, a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--ash', type=Path, required=True)
    ap.add_argument('--lime', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene
    box = lambda t: [int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()]; anchors = {}
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); back = np.zeros((H, W, 4))
    marks = dict(first_fork=(478, 690), boughs_low=(484, 600), boughs_mid=(486, 505), leader_mid=(474, 380), leader_top=(494, 150), crown_center=(478, 410))
    grass = lambda y, seed: np.clip(y - 1 - 2.4 * ndi.gaussian_filter1d(np.random.default_rng(seed).random(W), .8) - np.mgrid[0:H, 0:W][0] + 1, 0, 1)  # blades over the foot
    def contact(x, y, r):                                                  # soft occlusion of the turf right at the foot
        yy, xx = np.mgrid[0:H, 0:W]; m = np.exp(-(((xx - x) / r) ** 2 + ((yy - y + 1.5) / 2.6) ** 2)); return np.dstack([np.full((H, W, 3), (24., 27., 15.)), m * 130])
    for n, (i, x, y, h, flip, haze, sx, b) in enumerate(LIMES):
        put = lambda q: place(bend(q, *b), (593, 1334), h / 1236., sx, (x, y), flip)
        t = put(s); t[..., :3] = t[..., :3] * (1 - haze) + np.array([139, 137, 134]) * haze; t[..., 3] *= grass(y, n)
        back = over(over(back, contact(x, y, h * .034)), t); q = anchors[i] = dict(layer='trunks_back.png', trunk_foot_xy=[x, y], sprite_bbox_xyxy=box(t), mirrored=flip)
        for m, (mx, my) in marks.items():
            d = np.zeros(s.shape); d[my + 83:my + 98, mx + 113:mx + 128] = 255; cy, cx = ndi.center_of_mass(put(d)[..., 3]); q[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]
    save(back, o / 'trunks_back.png')
    k = ASH['height'] / (1700 * K); fx, fy = ASH['foot']; sx, sy = ASH['foot_src']
    t = place(ash(Image.open(a.ash)), (sx * K, sy * K), k, ASH['sx'], ASH['foot']); t[..., 3] *= grass(fy, 11); save(over(contact(fx, fy, 25), t), o / 'trunks_front.png')
    anchors[ASH['id']] = dict(layer='trunks_front.png', trunk_foot_xy=[fx, fy], sprite_bbox_xyxy=box(t), mirrored=False,
                              **{m + '_xy': [round(fx + (x - sx) * K * k * ASH['sx'], 1), round(fy + (y - sy) * K * k, 1)] for m, (x, y) in ASH_MARKS.items()})
    print(json.dumps(anchors))

#!/usr/bin/env python3
"""TRUNKS for Grodzisk Mazowiecki, Skierniewice, the Zyrardow church and the Warsaw Palace of Culture: bare trees at the photographed tree groups, registered to the frozen BASE.

Two photographed specimens, both CC BY-SA 4.0 on Wikimedia Commons: a lime (Horst Bechtel) and an ash (PanRedaktor). Their mattes come
from export_mszczonow_trunks.py and export_wiskitki_trunks.py; every exported layer is a CC BY-SA 4.0 adaptation.
Evergreens with branches down to the ground belong to the seasonal crown layers.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, bend, lime, over, place, save
from export_wiskitki_trunks import ASH_MARKS, K, ash

# layer, id, planting zone, specimen, foot x, foot y, height px, mirrored, haze, horizontal stretch, bend (amplitude, wavelength, phase, lean)
SCENES = {
    'grodzisk-mazowiecki-kosciol': [
        ('back', 'lime_by_tower', 'yard_left', 'lime', 372, 862, 432, True, .14, 1.0, (32, 170, .8, -20)),
        ('back', 'lime_behind_presbytery', 'yard_right', 'lime', 1404, 860, 352, False, .22, 1.0, (34, 160, 2.6, 24)),
        ('front', 'lime_left_near', 'yard_left', 'lime', 146, 866, 566, False, .0, .92, (28, 200, 4.4, 20)),
        ('front', 'ash_right_near', 'yard_right', 'ash', 1640, 868, 610, True, .0, .92, (20, 330, 1.2, 10))],
    'skierniewice-palac-prymasowski': [
        ('back', 'lime_behind_link', 'park_behind_link', 'lime', 1196, 692, 424, True, .24, 1.04, (34, 170, 1.9, 22)),
        ('back', 'ash_behind_left_wing', 'park_left', 'ash', 214, 690, 486, False, .18, 1.0, (22, 340, .3, -12)),
        ('back', 'lime_right_far', 'park_right', 'lime', 1564, 700, 468, True, .24, 1.0, (30, 150, 5.0, -24)),
        ('back', 'lime_left', 'park_left', 'lime', 30, 704, 446, False, .06, 1.0, (30, 190, 3.1, 18)),
        ('back', 'ash_right', 'park_right', 'ash', 1650, 709, 508, True, .04, .92, (20, 330, 2.2, 8))],
    'zyrardow-kosciol': [                                                  # groups beside the church as on the 2024 photograph; the outer two stand behind the side houses
        ('back', 'lime_behind_left_house', 'back_left_yard', 'lime', 74, 826, 268, False, .22, 1.06, (32, 160, 1.1, 18)),
        ('back', 'ash_behind_right_house', 'back_right_yard', 'ash', 1536, 826, 312, True, .20, 1.04, (22, 340, 1.0, 10)),
        ('back', 'lime_left_by_church', 'back_left_yard', 'lime', 538, 831, 262, True, .16, 1.0, (34, 170, 3.3, 24)),
        ('back', 'lime_right_by_church', 'back_right_yard', 'lime', 1142, 831, 232, False, .16, 1.0, (30, 150, 5.4, -22)),
        ('back', 'lime_left_large', 'back_left_yard', 'lime', 402, 832, 338, False, .06, 1.08, (28, 190, .5, -18)),
        ('back', 'lime_right_large', 'back_right_yard', 'lime', 1262, 832, 356, True, .06, .98, (30, 180, 2.4, 22)),
        # tall bushes under the trees: only the crown of the specimen is above ground, the last number is the sunken stem in px
        ('back', 'bush_left_house', 'back_left_yard', 'lime', 350, 832, 142, True, .06, 1.12, (40, 140, 2.0, 20), 48),
        ('back', 'bush_left_mid', 'back_left_yard', 'lime', 466, 832, 122, False, .10, 1.20, (44, 130, 4.1, -24), 41),
        ('back', 'bush_left_church', 'back_left_yard', 'lime', 584, 832, 136, True, .06, 1.10, (40, 150, 5.6, 16), 46),
        ('back', 'bush_right_church', 'back_right_yard', 'lime', 1090, 832, 128, False, .06, 1.14, (42, 135, .9, -18), 43),
        ('back', 'bush_right_mid', 'back_right_yard', 'lime', 1198, 832, 138, True, .10, 1.16, (40, 145, 3.0, 22), 46),
        ('back', 'bush_right_house', 'back_right_yard', 'lime', 1328, 832, 126, False, .06, 1.20, (44, 130, 5.0, -14), 42)],
    'warszawa-pkin': [                                                     # mature trees before the city blocks (photo 2018), young trees on the lawns of the square (photos 2025); front trees are rooted in BASE front
        ('back', 'lime_city_a', 'back_city_left', 'lime', 22, 729, 70, False, .18, 1.10, (32, 160, 1.1, 18)),
        ('back', 'ash_city_b', 'back_city_left', 'ash', 176, 729, 78, True, .18, 1.05, (22, 340, 1.0, 10)),
        ('back', 'lime_city_c', 'back_city_left', 'lime', 222, 729, 68, True, .18, 1.14, (34, 170, 3.3, 24)),
        ('back', 'lime_city_d', 'back_city_left', 'lime', 318, 729, 74, False, .18, 1.10, (30, 150, 5.4, -22)),
        ('back', 'ash_city_e', 'back_city_left', 'ash', 368, 729, 88, False, .16, 1.0, (24, 320, 2.7, -12)),
        ('back', 'lime_city_f', 'back_city_left', 'lime', 446, 730, 72, True, .16, 1.12, (28, 190, .5, -18)),
        ('back', 'lime_city_g', 'back_city_right', 'lime', 1546, 734, 66, True, .20, 1.10, (30, 180, 2.4, 22)),
        ('back', 'lime_city_h', 'back_city_right', 'lime', 1638, 734, 74, False, .20, 1.12, (34, 140, 4.4, -20)),
        ('front', 'lime_lawn_far_b', 'front_left_lawn', 'lime', 736, 740, 74, False, .10, .96, (34, 150, 5.0, -16)),
        ('front', 'lime_lawn_far', 'front_left_lawn', 'lime', 770, 742, 92, True, .08, .92, (30, 170, 2.0, 16)),
        ('front', 'ash_lawn_mid_b', 'front_left_lawn', 'ash', 574, 741, 82, False, .08, .96, (24, 300, 3.6, 12)),
        ('front', 'lime_lawn_mid', 'front_left_lawn', 'lime', 612, 744, 116, False, .06, .90, (34, 160, 4.0, -18)),
        ('front', 'lime_lawn_mid_c', 'front_left_lawn', 'lime', 356, 743, 96, True, .06, .94, (30, 180, 1.0, -14)),
        ('front', 'ash_lawn_mid', 'front_left_lawn', 'ash', 306, 747, 132, True, .04, .92, (22, 330, 1.4, 8)),
        ('front', 'ash_lawn_left_b', 'front_left_lawn', 'ash', 112, 745, 104, False, .06, .96, (22, 310, 2.2, -10)),
        ('front', 'lime_lawn_left', 'front_left_lawn', 'lime', 58, 748, 142, False, .04, .92, (28, 200, 5.2, 20)),
        ('front', 'ash_round_far_b', 'front_right_lawn', 'ash', 1218, 754, 98, True, .06, .96, (24, 320, 4.6, 10)),
        ('front', 'lime_round_far', 'front_right_lawn', 'lime', 1184, 757, 128, False, .05, .90, (32, 180, .7, -20)),
        ('front', 'lime_round_mid_b', 'front_right_lawn', 'lime', 1506, 757, 116, False, .05, .94, (32, 150, 1.6, 18)),
        ('front', 'lime_round_mid', 'front_right_lawn', 'lime', 1456, 762, 160, True, .03, .92, (30, 160, 3.0, 22)),
        ('front', 'ash_round_near', 'front_right_lawn', 'ash', 1628, 806, 344, True, .0, .86, (20, 330, 1.2, 10))]}
LAMPS = {'warszawa-pkin'}                                                  # scenes whose free-standing lamps cut the front trees that stand behind them
LIME_MARKS = dict(first_fork=(478, 690), boughs_low=(484, 600), boughs_mid=(486, 505), leader_mid=(474, 380), leader_top=(494, 150), crown_center=(478, 410))
HAZE = np.array([139, 137, 134])


def contact(x, y, r, near=False):                                                      # soft occlusion of the turf right at the foot
    yy, xx = np.mgrid[0:H, 0:W]; m = np.exp(-(((xx - x) / r) ** 2 + ((yy - y + 1.5) / 2.6) ** 2))
    if near: m = np.maximum(m, 1.5 * np.exp(-(((xx - x) / (1.7 * r)) ** 2 + ((yy - y + 4) / 5.5) ** 2))).clip(0, 1)
    return np.dstack([np.full((H, W, 3), (24., 27., 15.)), m * 130])


def lamps_before(scene, y):                                                # alpha of the lamps whose foot is nearer to the camera than row y
    al = lambda n: np.asarray(Image.open(scene / n).convert('RGBA'))[..., 3] / 255.
    m = al('architecture.png') * al('occlusion_front.png'); lab, _ = ndi.label(m > .02, np.ones((3, 3)))
    near = [i + 1 for i, b in enumerate(ndi.find_objects(lab)) if b[0].stop > y]; return m * np.isin(lab, near)


def grass(y, seed):                                                        # uneven blades over the foot
    return np.clip(y - 2.4 * ndi.gaussian_filter1d(np.random.default_rng(seed).random(W), .8) - np.mgrid[0:H, 0:W][0], 0, 1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--ash', type=Path, required=True)
    ap.add_argument('--lime', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    # sprite on the common 1090 px foot-to-top grid that bend() expects, padded so that bent twigs stay inside; foot point; marks
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0)))
    k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k))
    p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0)))
    SP = {'lime': (s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}),
          'ash': (p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()})}
    out, anchors = {}, []
    for n, (layer, i, zone, kind, x, y, h, flip, haze, sx, b, *sink) in enumerate(SCENES[a.scene.name]):
        src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y + sum(sink)), flip)
        t = put(src); t[..., :3] = t[..., :3] * (1 - haze) + HAZE * haze; t[..., 3] *= grass(y, n)
        cut = 1 - lamps_before(a.scene, y) if layer == 'front' and a.scene.name in LAMPS else 1
        if h > 300 and a.scene.name in LAMPS: cut = cut * np.clip(y - 1 - 5 * ndi.gaussian_filter1d(np.random.default_rng(90 + n).random(W), .7) - np.mgrid[0:H, 0:W][0], 0, 1)   # longer turf over the near foot
        t[..., 3] *= cut
        out[layer] = over(over(out.get(layer, np.zeros((H, W, 4))), contact(x, y, h * (.034 if kind == 'lime' else .05), a.scene.name in LAMPS and h > 300)), t)
        c = dict(id=i, planting_zone=zone, specimen=kind, layer=f'trunks_{layer}.png', trunk_foot_xy=[x, y],
                 sprite_bbox_xyxy=[int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()], mirrored=flip)
        for m, (mx, my) in marks.items():                                   # the same bend and placement moves the anchor points
            yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; d = np.zeros(src.shape); d[..., 3] = 255 * np.exp(-((xx - mx) ** 2 + (yy - my) ** 2) / 72.)
            v = np.pad(put(d)[..., 3], 0); cy, cx = ndi.center_of_mass(v) if v.sum() > 50 else (np.nan, np.nan)
            c[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None    # None: outside the frame
        anchors.append(c)
    for layer, v in out.items(): save(v, o / f'trunks_{layer}.png')
    print(json.dumps(anchors))

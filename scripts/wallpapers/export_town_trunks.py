#!/usr/bin/env python3
"""TRUNKS for Grodzisk Mazowiecki, Skierniewice and the Zyrardow church: bare trees at the photographed tree groups, registered to the frozen BASE.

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
        ('back', 'bush_right_house', 'back_right_yard', 'lime', 1328, 832, 126, False, .06, 1.20, (44, 130, 5.0, -14), 42)]}
LIME_MARKS = dict(first_fork=(478, 690), boughs_low=(484, 600), boughs_mid=(486, 505), leader_mid=(474, 380), leader_top=(494, 150), crown_center=(478, 410))
HAZE = np.array([139, 137, 134])


def contact(x, y, r):                                                      # soft occlusion of the turf right at the foot
    yy, xx = np.mgrid[0:H, 0:W]; m = np.exp(-(((xx - x) / r) ** 2 + ((yy - y + 1.5) / 2.6) ** 2)); return np.dstack([np.full((H, W, 3), (24., 27., 15.)), m * 130])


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
        out[layer] = over(over(out.get(layer, np.zeros((H, W, 4))), contact(x, y, h * (.034 if kind == 'lime' else .05))), t)
        c = dict(id=i, planting_zone=zone, specimen=kind, layer=f'trunks_{layer}.png', trunk_foot_xy=[x, y],
                 sprite_bbox_xyxy=[int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()], mirrored=flip)
        for m, (mx, my) in marks.items():                                   # the same bend and placement moves the anchor points
            yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; d = np.zeros(src.shape); d[..., 3] = 255 * np.exp(-((xx - mx) ** 2 + (yy - my) ** 2) / 72.)
            v = np.pad(put(d)[..., 3], 0); cy, cx = ndi.center_of_mass(v) if v.sum() > 50 else (np.nan, np.nan)
            c[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None    # None: outside the frame
        anchors.append(c)
    for layer, v in out.items(): save(v, o / f'trunks_{layer}.png')
    print(json.dumps(anchors))

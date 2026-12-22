#!/usr/bin/env python3
"""Seasonal crowns for Mszczonow, registered to the TRUNKS anchors (method and lime foliage: export_town_seasons.py).

The evergreen beside the entrance is the conifer matted for Skierniewice from Piotr Kozurno's photograph (Wikimedia Commons, CC BY-SA 3.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_town_seasons import HAZE, crown, leaf_out, noise, put, season
from export_skierniewice_seasons import CONIFER, CX, CY, on, place, plant, scatter, shade, tint

TREES = {   # painted in the order of the trunks: far trees first
    'lime_left_far': dict(layer='back', haze=.18, tone=1.0, turn=.25, twigs=(80, 494, 363, 712), parts=[(221, 500, 276, 208, True, 30, 2.6)]),
    'lime_right_far': dict(layer='back', haze=.18, tone=.98, turn=-.2, twigs=(1330, 435, 1618, 706), parts=[(1476, 440, 272, 262, False, 34, 5.0)]),
    'lime_left': dict(layer='back', haze=.03, tone=1.0, turn=-.25, twigs=(207, 387, 540, 684), parts=[(374, 392, 316, 288, False, 26, .6)]),
    'lime_right': dict(layer='back', haze=.0, tone=.96, turn=.2, twigs=(1145, 278, 1529, 650), parts=[(1332, 284, 360, 356, True, 40, 3.4)]),
    'small_round_tree': dict(layer='front', haze=.0, tone=1.04, turn=.5, twigs=(1098, 614, 1336, 768), parts=[(1217, 622, 190, 146, False, 40, 1.4), (1166, 652, 118, 104, True, 30, 3.0), (1272, 646, 112, 110, False, 30, .3)])}

def yard(far, s):
    """Seasonal hedge and lawn behind the fence: recoloured terrain_far.png, which has no bars; returns the layer and its lawn mask."""
    c = far[..., :3]; lu = (c @ L)[..., None]; g = ss(.98, 1.05, c[..., 1] / np.maximum(c[..., 0], 1)) * ss(1.12, 1.25, c[..., 1] / np.maximum(c[..., 2], 1)); g = ss(.35, .6, ndi.gaussian_filter(g, 1.2)) * (far[..., 3] / 255.)
    y, x = np.mgrid[0:H, 0:W]; g *= (x < 480) | (x > 1186) | ((y > 861) & ((x < 576) | (x > 1100))); low = ss(849.5, 851.5, y)[..., None]; n = noise((H * 3, W), 9, 51)[::3]      # not the weeds between the paving stones
    if s == 'spring': h, w = c * [1.18, 1.18, 1.0] + [6, 7, 1], c * [1.06, 1.14, .96] + [2, 4, 1]
    elif s == 'summer': h, w = c * [1.05, 1.08, .94] + [1, 2, 0], c * [1.02, 1.05, .92]
    elif s == 'autumn': h, w = (c * .85 + lu * .15) * [1.06, .98, .90], (c * .72 + lu * .28) * [1.10, 1.0, .88]
    else: t = (.42 + .2 * ss(-1.4, 1.4, n))[..., None]; h, w = (c * .70 + lu * .30) * [.95, .92, .95], (c * .6 + lu * .4) * [.95, .92, .94] * (1 - t) + lu / 92 * np.array([134, 120, 88]) * t
    return np.dstack([(h * (1 - low) + w * low).clip(0, 255), g * 255]), g * low[..., 0]


def fallen(sprites, lawn, seed):
    """Leaves under the trees on the lawn, along the wall foot, on the coping and in the corners of the steps: (x range, y range, count, size)."""
    rng = np.random.default_rng(seed); sp, z = [], [(184, 470, 851, 864, 190, 4.2), (1206, 1500, 851, 864, 210, 4.2), (190, 560, 868, 871, 10, 4.2), (1120, 1500, 868, 871, 12, 4.2),
        (0, 84, 924, 935, 14, 7.5), (160, 530, 923, 934, 74, 7.5), (1140, 1520, 923, 934, 84, 7.5), (1594, 1666, 924, 935, 14, 7.5), (606, 650, 884, 886, 5, 6.), (1030, 1072, 884, 886, 6, 6.), (590, 660, 908, 910, 7, 6.5), (1010, 1090, 908, 910, 8, 6.5)]
    for x0, x1, y0, y1, n, k in z:
        for _ in range(n):
            x, y = rng.uniform(x0, x1), y0 + (y1 - y0) * rng.beta(1, 1.7 if y0 > 900 else 1)
            if y > 866 or lawn[int(y), int(x)] > .5: sp.append((x, y, k * rng.uniform(.75, 1.25)))
    return scatter(sprites, sorted(sp, key=lambda v: v[1]), seed + 1, .45, .45)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--conifer', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args()
    o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / n).convert('RGBA')).astype(float)
    sp = crown(Image.open(a.photo)); tr = {k: rd(f'trunks_{k}.png') for k in ('back', 'front')}; lay, box = {}, {}
    for n, (tid, t) in enumerate(TREES.items()):
        full = np.zeros((H, W, 4))
        for prt in t['parts']: full = over(full, put(sp, *prt))
        x0, y0, x1, y1 = t['twigs']; tw = np.zeros((H, W)); tw[y0:y1, x0:x1] = tr[t['layer']][y0:y1, x0:x1, 3] / 255.; own = full[..., 3:] / 255.
        tw *= ss(34, 12, ndi.distance_transform_edt(own[..., 0] < .5))                              # twigs of the neighbouring tree are not ours
        full = leaf_out(full, tw, sp, t['parts'][0], y1, 170 + n); al = full[..., 3] / 255.; loc = ndi.gaussian_filter((full[..., :3] @ L) * al, 7) / np.maximum(ndi.gaussian_filter(al, 7), .05)
        full[..., :3] *= 1 + (np.clip((74 / np.maximum(loc, 20)) ** .85, .55, 1.6)[..., None] - 1) * (1 - own)      # twig-tip leaves get the tone of the crown
        for s in ('spring', 'summer', 'autumn'):
            v = season(full, s, 80 + 7 * n, t['turn']); v[..., :3] = v[..., :3] * t['tone'] * (1 - t['haze']) + HAZE * t['haze']
            k = s, t['layer']; lay[k] = over(lay[k], v) if k in lay else v
        box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
    ph = Image.open(a.conifer).convert('RGB'); con = plant(np.asarray(ph.crop((CX, CY, CX + 1020, CY + 880))).astype(float), CONIFER, 1, 30, 4); q = .365
    con[..., 3] *= 1 - ss(256, 262, np.arange(1020)) * ss(74, 66, np.arange(880))[:, None]                          # a wire end beside the tip
    # the yew hid the foot of the photographed conifer: its own widest boughs, mirrored and lowered, make the skirt down to the ground
    foot = 858.5 + 1.6 * ndi.gaussian_filter1d(np.random.default_rng(71).standard_normal(W), 2.2) / .35 * .5; edge = np.clip(foot - np.arange(H)[:, None], 0, 1)
    parts = [place(con, q * .98, 991 + 250 * q * .98, 858 - 474 * q * .98, flip=True), place(con, q * 1.0, 990 - 250 * q, 858 - 560 * q), place(con, q, 989 - 250 * q, 858 - 640 * q)]; con = parts[0]
    for v in parts[1:]: con = over(con, v)
    con[..., 3] *= edge; con[..., :3] *= (1 - .38 * ss(800, 858, np.arange(H)))[:, None, None]                         # darker towards the ground
    con[..., 3] = np.where(con[..., 3] < 8, 0, con[..., 3]); box['spruce_beside_entrance'] = [int(z) for z in Image.fromarray((con[..., 3] > 25).astype(np.uint8)).getbbox()]
    for s, ev in dict(spring=([1.05, 1.08, .95], 1.0, 2), summer=([.98, 1.0, .95], .95, 0), autumn=([.98, .94, .90], .92, 0), winter=([.90, .92, .93], .92, 0)).items():
        v = on(tint(con, *ev), shade(990, 859, 50, 6, .62)); lay[s, 'front'] = over(lay[s, 'front'], v) if (s, 'front') in lay else v
    for (s, l), v in lay.items(): save(v, o / f'crowns_{s}_{l}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    base, far, fr = rd('base_reference.png')[..., :3], rd('terrain_far.png'), 1 - (1 - rd('occlusion_front.png')[..., 3] / 255.) * (1 - rd('occlusion_main.png')[..., 3] / 255.)   # fence and church
    for s in ('spring', 'summer', 'autumn', 'winter'):
        g, lw = yard(far, s); street = np.zeros((H, W, 4))
        if s == 'autumn': f = fallen(lv, lw, 61); street = np.where((np.mgrid[0:H, 0:W][0] > 866)[..., None], f, 0); q = f - street; m = q[..., 3:] / 255.; g[..., :3] = g[..., :3] * (1 - m) + q[..., :3] * m
        # drawn last, so the layer keeps the bars and everything that stands before the hedge: exact shift of BASE by (new - old) yard colour
        clear = (1 - fr) * (1 - tr['front'][..., 3] / 255.) * (1 - lay[s, 'front'][..., 3] / 255. if (s, 'front') in lay else 1)
        g = np.dstack([(base + g[..., :3] - far[..., :3]).clip(0, 255), g[..., 3] * clear]); save(on(street, g), o / f'ground_{s}.png')
    print(json.dumps(box))

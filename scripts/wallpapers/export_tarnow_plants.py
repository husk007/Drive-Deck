#!/usr/bin/env python3
"""Tarnow Town Hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: three small red-leaved maples in the concrete planters, low growth and fallen leaves.

Places, size and leaf colour after the photo of the square (MOs810, 2023): three planters with red-leaved maples. No other tree grows in this frame. The sprites are a generic small tree tinted red, not a portrait of the species.
Order: BASE back, BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>.
Bare tree: Horst Bechtel (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tarnow_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
top = lambda n: (R.POTS[n][0], R.POTS[n][1] - 30.6 * R.POTS[n][2])
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('pot_left', 'planters', 'lime', *top('left'), 76, False, .04, 1.05, (24, 200, 1.9, 8)), .2), (('pot_middle', 'planters', 'lime', *top('middle'), 78, True, .03, 1.02, (26, 180, 3.7, -10)), .45), (('pot_right', 'planters', 'lime', *top('right'), 96, False, .0, 1.08, (26, 210, 5.1, 12)), .3)]
RED = {'spring': ([1.42, .72, .62], 1.02), 'summer': ([1.34, .58, .62], .98), 'autumn': ([1.62, .50, .42], 1.12)}


def red(v, s):
    """Leaves of a red-leaved maple: brightness of the photographed leaves, wine red, brighter in spring and autumn."""
    t, g = RED[s]; lu = (v[..., :3] @ L)[..., None]; n = noise((H, W), 2.0, 9711)[..., None]; q = lu * np.array(t) * g * (1 + .06 * n); v = v.copy(); v[..., :3] = (q * .86 + v[..., :3] * .14).clip(0, 225); return v


def growth(ex, s):
    """Low growth on the earth of the planters."""
    k = {'spring': .80, 'summer': .88, 'autumn': .74, 'winter': .42}[s]; col = np.array({'spring': [98, 122, 58], 'summer': [80, 104, 50], 'autumn': [116, 96, 52], 'winter': [98, 88, 66]}[s], float); f = noise((H, W), (1., .7), 9721); b = noise((H, W), (1.6, 4), 9722); a = np.clip(k * (.72 + .4 * b + .3 * f), 0, .94) * ex['soil']; return np.dstack([(col * (1 + .20 * f[..., None])).clip(0, 235), a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'; ap.add_argument('--scene', type=Path, default=D / 'scenes/tarnow-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); ex = R.build()[2]; lf = crown(Image.open(a.photo)); anchors = []
    src = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); foot = (593, 1334); marks = {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}; tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='małe drzewo w donicy', planting_zone=zone, specimen=kind, layer='trunks_front.png', trunk_foot_xy=[round(x, 1), round(y, 1)], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c); full = tree(lf, one, n, ('front',) + t)
        for m in SEASONS[:3]: v = red(season(full, m, 1710 + 7 * n, turn), m); v[..., :3] = v[..., :3] * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for m in SEASONS[:3]: lab, _ = ndi.label(np.maximum(lay[m][..., 3], tr[..., 3]) > 40, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 9999; lay[m][..., 3][ndi.binary_dilation(sz[lab] < 200, iterations=2) & (tr[..., 3] < 40)] = 0
    for n, v in [('trunks_front', tr)] + [(f'crowns_{m}_front', lay[m]) for m in SEASONS[:3]]: v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24)]
    rng = np.random.default_rng(9731); spots = []; roots = np.array([(R.POTS[n][0], R.POTS[n][1], R.POTS[n][2]) for n in R.POTS])
    while len(spots) < 210:
        x = rng.uniform(330, 1010); y = 836 + 90 * rng.random(); near = np.exp(-(np.abs(x - roots[:, 0]) / (52 * roots[:, 2]) + np.abs(y - roots[:, 1] - 3) / 14.)).max()
        if (ex['street'][int(y), int(x)] or ex['soil'][int(y), int(x)] > .5) and rng.random() < .012 + near: spots.append((x, y, (1.7 + .05 * (y - 846)) * rng.uniform(.8, 1.25)))
    fall = red(scatter(lv, sorted(spots, key=lambda q: q[1]), 9732, .45, .4), 'autumn'); fall[..., 3] *= np.maximum(ex['street'], ex['soil'] > .5)
    for s in SEASONS: g = growth(ex, s); g = over(g, fall) if s == 'autumn' else g; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots))))

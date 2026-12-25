#!/usr/bin/env python3
"""Koszalin Cathedral TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: one young tree beside the choir, three trees on the lawn by the tower, seasonal lawn, fallen leaves.

Places after small previews of photos on Wikimedia Commons (looked at only) and after the trees of our own master: a tree at the left part of the choir, a row on the lawn right of the monument. Species of the sprites are generic.
Order: BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>. The trees are cut out behind the lanterns. Spruces and hedges are evergreen and stay in BASE.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Turf: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_koszalin_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('choir', 'choir', 'lime', 284, 827, 262, False, .0, .92, (26, 190, 2.9, 18)), .75), (('lawn_1', 'lawn', 'lime', 1356, 787, 214, True, .04, .92, (28, 200, 1.3, -20)), .1), (('lawn_2', 'lawn', 'ash', 1466, 798, 246, False, .02, .90, (22, 330, 1.2, 10)), .45), (('lawn_3', 'lawn', 'lime', 1572, 814, 292, False, .0, .92, (26, 210, 4.1, 22)), -.1)]


def lawn(base, stop, s):
    """Turf of the paved square and of the lawn by the tower, recoloured by season."""
    c = base[..., :3]; f = lambda v: ndi.gaussian_filter(v, 1.1); r, g, b = (f(c[..., i]) for i in range(3)); m = (g - b > 15) & (g > r - 9) & (Y > 764) & ~stop; m |= (Y > np.interp(X, [1330, 1672], [784, 768])) & (Y < np.interp(X, [1230, 1330, 1672], [784, 797, 836])) & (X > 1330) & ~stop
    m = ndi.binary_closing(np.pad(m, 6, mode='edge'), np.ones((3, 5)))[6:-6, 6:-6] & ~stop; lab, _ = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0; m = np.isin(lab, np.flatnonzero(sz > 60)); a = ndi.gaussian_filter(m * 1., .5) * ~stop; lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 26, 21)[::3], noise((H * 3, W), 7, 22)[::3]
    if s == 'spring': o = lu * [.92, 1.12, .52] * .70 + c * .30
    elif s == 'summer': o = lu * [.86, 1.02, .52] * .70 + c * .28
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (lu * [.98, 1.0, .54] * .6 + c * .4); o = o * (1 - .45 * t) + lu / 96 * np.array([122, 104, 60]) * .45 * t
    else: t = (.36 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .50 + lu * .50) * [.90, .88, .86] * (1 - t) + lu / 96 * np.array([108, 98, 74]) * t
    return np.dstack([o.clip(0, 235), a * 255]), m


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/koszalin-katedra'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); before = np.maximum(ex['lamp'], ex['monument'] * (Y < 800)); stop = (ex['lamp'] > .02) | (ex['hedge'] > .02) | (ex['monument'] > .02); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='drzewo liściaste', planting_zone=zone, specimen=kind, layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c)
        full = tree(lf, one, n, ('front',) + t)
        for m in SEASONS[:3]: v = season(full, m, 1610 + 7 * n, turn); v[..., :3] = v[..., :3] * .96 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for m in SEASONS[:3]: lab, _ = ndi.label(np.maximum(lay[m][..., 3], tr[..., 3]) > 40, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 9999; lay[m][..., 3][ndi.binary_dilation(sz[lab] < 700, iterations=2) & (tr[..., 3] < 40)] = 0      # leaf clumps that hang on no twig
    for n, v in [('trunks_front', tr)] + [(f'crowns_{m}_front', lay[m]) for m in SEASONS[:3]]: v[..., 3][v[..., 3] < 4] = 0; v[..., 3] *= 1 - before; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9611); spots = []; roots = np.array([(q[3], q[4], q[5]) for q, _ in TREES]); free = ~ndi.binary_dilation(stop | (ex['steps'] > .02), iterations=2) & (rd('occlusion_front')[..., 3] > 250); brick = lawn(base, stop, 'summer')[1] | (Y > np.interp(X, [0, 1170, 1400, 1672], [828, 828, 832, 890]))
    while len(spots) < 480:
        x = rng.uniform(4, W - 12); y = 768 + 165 * rng.random() ** 1.2; near = np.exp(-(np.abs(x - roots[:, 0]) / (.42 * roots[:, 2]) + np.abs(y - roots[:, 1] - 6) / 26.)).max(); keep = .03 + .97 * near
        if free[int(y), int(x)] and brick[int(y), int(x)] and rng.random() < keep: spots.append((x, y, (1.6 + .055 * (y - 766)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9612, .45, .4); fall[..., 3] *= free; turf = 0
    for s in SEASONS:
        g, m = lawn(base, stop, s); turf = int(m.sum()); g = over(g, fall) if s == 'autumn' else g; g[..., 3] *= 1 - tr[..., 3] / 255.; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), turf_pixels=turf, fallen_leaves=len(spots))))

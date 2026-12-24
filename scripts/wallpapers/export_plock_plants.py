#!/usr/bin/env python3
"""Plock, Tumskie Hill TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: trees on the crest before the walls and on the slope, low thickets, one group behind the roofs, seasonal grass, woods on the far bank.

Layout after the photo of the same view (looked at only): a closed row of trees on the crest that hides the feet of the walls, tall trees at the left edge, thinner growth on the slope. Species of the sprites are generic.
Order: BASE back, trunks_back, crowns_<season>_back (with the woods on the far bank), BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>. Trees are cut out behind the street lamps.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_plock_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# foot x, foot y, height px
CREST = [(66, 520, 176), (128, 530, 118), (186, 541, 142), (246, 527, 112), (300, 540, 136), (352, 530, 116), (408, 543, 140), (468, 529, 108), (520, 541, 132), (584, 530, 112), (632, 537, 116), (706, 543, 134), (760, 531, 108), (812, 542, 138), (862, 541, 116), (908, 553, 124), (958, 563, 104), (1004, 579, 98), (1046, 594, 84)]
SLOPE = [(18, 566, 262), (96, 668, 196), (236, 640, 128), (408, 652, 124), (532, 636, 108), (752, 616, 92), (878, 630, 104), (964, 640, 88), (300, 742, 168), (494, 748, 146), (662, 742, 122), (28, 806, 268), (182, 846, 236), (398, 878, 214), (580, 830, 150), (806, 716, 104), (906, 716, 88), (1122, 630, 44)]
THICKET = [(156, 590, 46), (330, 596, 44), (470, 590, 42), (586, 584, 38), (724, 572, 36), (826, 588, 38), (920, 600, 36), (1006, 618, 34), (170, 724, 62), (420, 726, 56), (580, 700, 50), (716, 690, 44), (840, 672, 42), (960, 690, 38), (270, 880, 84), (490, 850, 72), (690, 800, 58), (780, 770, 50), (884, 760, 44)]


def specimen(kind, n, x, y, h):
    r = np.random.default_rng(700 + n); low = kind == 'thicket'; k = 'lime' if low or r.random() < .6 else 'ash'; far = np.clip(1 - (y - 512) / 330., 0, 1)
    return (f'{kind}_{n + 1}', kind, k, x, y, h, bool(r.random() < .5), round(.10 * far, 3), round((1.5 if low else 1.12 if k == 'lime' else 1.0) * r.uniform(.94, 1.08), 3), (round(r.uniform(22, 34), 1), round(r.uniform(160, 260) if k == 'lime' else r.uniform(280, 330), 1), round(r.uniform(0, 6), 2), round(r.uniform(-20, 20), 1))), round(r.uniform(-.3, .6), 2)


TREES = sorted([specimen(k, i, *p) for k, l in (('crest', CREST), ('slope', SLOPE), ('thicket', THICKET)) for i, p in enumerate(l)], key=lambda t: t[0][4])
BACK = [(('behind_roofs_1', 'behind_houses', 'lime', 268, 498, 146, False, .24, 1.1, (28, 190, 2.1, 12)), .2), (('behind_roofs_2', 'behind_houses', 'ash', 322, 498, 128, True, .28, 1.0, (24, 300, 4., -10)), .35), (('behind_tower', 'left_edge', 'lime', 8, 514, 188, True, .22, 1.1, (30, 200, .9, 14)), .1)]


def turf_mask(rgb, ex):
    """Grass of the hillside, verge and lawns without the path, road, stones and lamps."""
    c = ndi.gaussian_filter(rgb, (1., 1., 0)); near = ex['shore'] & ~ex['pier']; left = X < 1012; v = (Y - R.LOWER(X)) / np.maximum(R.WATER(X) - R.LOWER(X), 1); g = np.where(left, ss(10, 20, c[..., 1] - c[..., 2]) * ss(.52, .47, v + .02 * noise((H, W), 1.2, 7)), ss(16, 27, c[..., 1] - c[..., 2])) * ss(-30, -15, c[..., 1] - c[..., 0]) * near * (Y > 597); q = ndi.binary_opening(g > .5, np.ones((3, 3))); g = ndi.gaussian_filter(np.where(left, ndi.binary_closing(q, np.ones((5, 5))), q) * 1., .5); return np.maximum(ex['hill'], g * near) * (1 - np.clip(1.4 * ex['path'], 0, 1)) * (1 - ex['iron'])


def grass(c, m, s, feet):
    lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 34, 2721)[::3], noise((H * 3, W), 8, 2722)[::3]
    if s == 'spring': o = c * [.90, 1.06, .84] + [2, 6, 0]
    elif s == 'summer': t = ss(-.2, 2.2, n1 + .4 * n2)[..., None]; o = c * [.84, .99, .80] * (1 - .35 * t) + lu * np.array([1.12, 1.02, .55]) * .35 * t
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .72 + lu * .28) * [1.04, .97, .90]; o = o * (1 - .42 * t) + lu * np.array([1.24, 1.02, .58]) * .42 * t
    else: t = (.42 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .56 + lu * .44) * [.94, .92, .93] * (1 - t) + lu * np.array([1.12, 1.0, .76]) * .97 * t
    return np.dstack([(o * (1 - {'spring': .22, 'summer': .40, 'autumn': .26, 'winter': .12}[s] * feet)[..., None]).clip(0, 255), m * 255])


def woods(base, s, ex, back):
    """Leaves on the woods of the far bank: colour over the light and dark of BASE."""
    c = base[..., :3]; lu = c @ L; land = back * (Y > 446) * (Y < 540) * ((X > 830) | (X < 100)) * ~ndi.binary_dilation(ex['water'], np.ones((2, 3))) * (1 - np.clip(1.6 * ex['bridge'], 0, 1)); field = ss(6, 26, ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.2)) * ss(96, 128, ndi.gaussian_filter(lu, 1.2)); m = land * (1 - field) * ss(446, 454, Y) * {'spring': .62, 'summer': .78, 'autumn': .70}[s]
    near = ss(450, 500, Y)[..., None]; n = noise((H, W), (3, 7), 2741); col = {'spring': np.array([112, 134, 82.]), 'summer': np.array([70, 98, 58.]), 'autumn': np.array([150, 116, 62.]) + 18 * n[..., None] * [1, .4, -.2]}[s] * near + np.array({'spring': [122, 140, 118.], 'summer': [94, 116, 102.], 'autumn': [140, 126, 100.]}[s]) * (1 - near)
    return np.dstack([(col * (lu / 82.).clip(.45, 1.6)[..., None]).clip(0, 235), m * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/plock-wzgorze-tumskie'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); main, front, back = (rd('occlusion_' + n)[..., 3] / 255. for n in ('main', 'front', 'back')); hide = dict(back=(main < 1) * (front < 1) * 1., front=1 - ex['iron']); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = {l: np.zeros((H, W, 4)) for l in hide}; lay = {(l, m): np.zeros((H, W, 4)) for l in hide for m in SEASONS[:3]}; feet = np.zeros((H, W))
    for n, (l, (t, turn)) in enumerate([('back', t) for t in BACK] + [('front', t) for t in TREES]):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]
        # a small tree is the crown of a large one: thicker twigs, short stem sunk into the grass
        sink = {'thicket': .30, 'crest': .10, 'slope': .17}.get(zone, 0) * h if y != 630 else 0; hh = h + sink; put = lambda v: place(bend(v, *b), foot, hh / 1236., sx, (x, y + sink), flip); v = put(src); v[..., 3] = (255 * (1 - (1 - v[..., 3] / 255.) ** (1.0 + .9 * np.clip((220 - h) / 160, 0, 1)))) * np.clip(y - Y + .6 + .8 * noise((H, W), .8, 5), 0, 1); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr[l] = over(tr[l], v)
        c = dict(id=i, kind={'crest': 'drzewo na koronie skarpy', 'slope': 'drzewo na zboczu', 'thicket': 'niski krzew'}.get(zone, 'drzewo za zabudową'), planting_zone=zone, specimen=kind, layer=f'trunks_{l}.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 2400.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 5 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        if l == 'front': feet = np.maximum(feet, np.exp(-(((X - x) / (.30 * h * sx)) ** 2 + ((Y - y) / (.075 * h + 2)) ** 2)))
        full = tree(lf, one, n, (l, i, zone, kind, x, y + sink, hh, flip, haze, sx, b)); full[..., 3] *= np.clip(y - Y + .5 + 1.5 * noise((H, W), 1.2, 6), 0, 1)
        for m in SEASONS[:3]: v = season(full, m, 2610 + 7 * n, turn); v[..., :3] = v[..., :3] * (.93 + .07 * np.sin(3.1 * n)) * (1 - haze) + HAZE * haze; lay[l, m] = over(lay[l, m], v)
    for m in SEASONS[:3]:
        v = lay['front', m]; lab, _ = ndi.label(np.maximum(v[..., 3], tr['front'][..., 3]) > 40, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 9999; v[..., 3][ndi.binary_dilation(sz[lab] < 220, iterations=2) & (tr['front'][..., 3] < 40)] = 0      # leaf clumps that hang on no twig
        lay['back', m] = over(woods(base, m, ex, back), lay['back', m])
    for n, l, v in [(f'trunks_{l}', l, v) for l, v in tr.items()] + [(f'crowns_{m}_{l}', l, v) for (l, m), v in lay.items()]: v[..., 3][v[..., 3] < 4] = 0; v[..., 3] *= hide[l]; save(v, o / f'{n}.png')
    c = base[..., :3]; m = turf_mask(c, ex); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(2711); spots = []; free = (m > .8) | (ex['path'] > .5)
    while len(spots) < 1500:
        x, y = rng.uniform(4, 1100), 520 + 414 * rng.random()
        if free[int(y), int(x)] and rng.random() < .06 + feet[int(y), int(x)]: spots.append((x, y, (1.3 + .010 * (y - 520)) * rng.uniform(.75, 1.25)))
    for s in SEASONS:
        g = grass(c, m, s, feet)
        if s == 'autumn': g = over(g, scatter(lv, sorted(spots, key=lambda q: q[1]), 2712, .5, .35))
        g[..., 3] *= 1 - ndi.binary_dilation(tr['front'][..., 3] > 90) * (Y < R.H) * np.clip(tr['front'][..., 3] / 255., 0, 1); g[..., 3] *= 1 if s == 'winter' else 1 - lay['front', s][..., 3] / 255.; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots), turf_px=int((m > .5).sum()))))

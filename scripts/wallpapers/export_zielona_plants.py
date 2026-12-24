#!/usr/bin/env python3
"""Zielona Gora Town Hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: four large trees that frame the town hall, two small ones in the planters, grass in the tree pits, geraniums on the sills, fallen leaves.

Places after the photos of the square (2016, 2023): large trees before the long side and before the wing, more at both edges of the frame. The real ones are maples; the species of the sprites is generic.
Order: BASE back, BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>: trees stand on the paving, cut out behind lamps and planters.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Geraniums: SuperGlob (CC BY 4.0). Plants of the planters: our own Gorzow master.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2
import repair_zielona_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('left_near', 'left_edge', 'ash', 62, 906, 540, False, .0, .92, (22, 300, 1.2, 10)), .35), (('left_hall', 'long_side', 'lime', 336, 868, 408, True, .02, .92, (26, 200, 2.6, 16)), .1), (('wing', 'wing', 'ash', 1168, 858.5, 372, True, .03, .90, (22, 280, 3.1, 12)), -.1), (('right_near', 'right_edge', 'lime', 1592, 881, 470, False, .0, .95, (28, 210, .6, -18)), .25),
         (('planter_1', 'planters', 'lime', 711.5, 853, 96, False, .0, .85, (24, 200, 1.9, 8)), .2), (('planter_2', 'planters', 'lime', 905.5, 847, 92, True, .0, .85, (26, 180, 3.7, -10)), .45)]
TINT = {'spring': ([.86, 1.10, .50], .70, 1.16), 'summer': ([.74, 1.06, .46], .85, 1.04), 'autumn': ([1.34, .90, .50], .62, 1.06), 'winter': ([1.06, .97, .84], .55, .92)}


def planters(tex, s):
    """Low plants of the two planters: leafy texture of our own shrubs, uneven top."""
    c, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, (x0, y0, x1, y1) in enumerate(R.CRATES):
        sx, sy = 575 + (X - x0) * .9 + 4 * n, 842 + (Y - y0 + 7) * .9; t = np.dstack([ndi.map_coordinates(tex[..., i], [sy, sx], order=1) for i in range(3)]); u = (X + .5 - x0) / (x1 - x0); top = y0 - (6.5 if s != 'winter' else 4) * np.clip(np.sin(np.pi * u.clip(0, 1)), 0, 1) ** .5 + 1.5 * noise((H, W), 1.3, 9650 + n); m = np.clip(Y - top, 0, 1) * np.clip(y0 + 1.2 - Y, 0, 1) * (X > x0 + 3) * (X < x1 - 3); c = np.where((m > 0)[..., None], t, c); a = np.maximum(a, m)
    v = shrubs(np.dstack([c, a * 255]), a > 0, s); v[..., 3] = a * 255; return v


def turf(ex, s):
    """Thin grass on the earth of the tree pits."""
    k = {'spring': .62, 'summer': .72, 'autumn': .5, 'winter': .34}[s]; col = np.array({'spring': [104, 128, 58], 'summer': [92, 116, 52], 'autumn': [122, 112, 58], 'winter': [112, 102, 74]}[s], float); f = noise((H, W), (1.4, .8), 9671); b = noise((H, W), (3, 8), 9672); a = np.clip(k * (.55 + .55 * b + .45 * f), 0, .92) * ex['soil']; return np.dstack([(col * (1 + .16 * f[..., None])).clip(0, 235), a * 255])


def geraniums():
    """Flower boxes of the three first-floor windows, cut out of the photo by colour in the plane of the wall; the middle one, hidden there by a lamp, repeats the first."""
    Z = R.Z; P = Z.FRONT; p = np.asarray(Image.open(Z.PHOTO).convert('RGB')).astype(np.float32); f = P.flat(p); lu = (f @ L.astype(np.float32)); red = f[..., 0] - f[..., 1]; green = f[..., 1] - np.maximum(f[..., 0], f[..., 2]); a = np.maximum(ss(48, 74, red), ss(-4, 8, green)); a = np.maximum(a, ss(120, 92, lu) * (P.V > 1117)); zone = lambda u0, u1: (P.U > u0) * (P.U < u1) * (P.V > 1082 + 6 * np.abs((P.U - (u0 + u1) / 2) / 40)) * (P.V < 1147)
    one, three = a * zone(70, 160), a * zone(455, 574); a = np.maximum(one, three); sh = round(198 * Z.K); a = np.maximum(a, np.roll(one, sh, 1)); g = np.where((np.roll(one, sh, 1) > 0)[..., None], np.roll(f, sh, 1), f); lab, _ = ndi.label(a > .4); sz = np.bincount(lab.ravel()); a = a * (sz[lab] > 24); a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .6); g = np.dstack([g * a[..., None], a]).astype(np.float32)
    k = 3; yy, xx = np.mgrid[0:H * k, 0:W * k].astype(np.float32); xx, yy = ((xx + .5) / k - R.OX) / R.S, ((yy + .5) / k - R.OY) / R.S; q = P.back(g, xx, yy) * ((xx > 845) & (xx < 1330))[..., None]; q = q.reshape(H, k, W, k, 4).mean((1, 3)); return np.dstack([q[..., :3] / np.maximum(q[..., 3:], 1e-3) * .95, q[..., 3] * 255])


def shrubs(base, m, s):
    t, k, g = TINT[s]; c = base[..., :3]; lu = (c @ L)[..., None]; q = ((c * (1 - k) + lu * np.array(t) * k) * g).clip(0, 235)
    if s != 'winter': leaf = ss(.1, 1.2, noise((H, W), 1.3, 9601) + .4 * noise((H, W), 3.5, 9602) + {'spring': -.1, 'summer': .7, 'autumn': .1}[s]) * ss(26, 80, lu[..., 0]); q = q * (1 + (.22 if s != 'autumn' else .10) * leaf[..., None])
    return np.dstack([q.clip(0, 235), ndi.gaussian_filter(m * 1., .5) * m * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/zielona-gora-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--shrubs', type=Path, default=D / 'scenes/gorzow-katedra/base_reference.png'); ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); before = np.maximum(ex['iron'], ex['crate']); tex = np.asarray(Image.open(a.shrubs).convert('RGBA')).astype(float); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='młode drzewo' if h < 120 else 'duże drzewo', planting_zone=zone, specimen=kind, layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c)
        full = tree(lf, one, n, ('front',) + t)
        for m in SEASONS[:3]: v = season(full, m, 1610 + 7 * n, turn); v[..., :3] = v[..., :3] * .96 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for m in SEASONS[:3]: lab, _ = ndi.label(np.maximum(lay[m][..., 3], tr[..., 3]) > 40, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 9999; lay[m][..., 3][ndi.binary_dilation(sz[lab] < 700, iterations=2) & (tr[..., 3] < 40)] = 0      # leaf clumps that hang on no twig
    for n, v in [('trunks_front', tr)] + [(f'crowns_{m}_front', lay[m]) for m in SEASONS[:3]]: v[..., 3][v[..., 3] < 4] = 0; v[..., 3] *= 1 - before; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9611); spots = []; st = ex['street']
    roots = np.array([(t[3], t[5], t[4]) for t, _ in TREES])
    while len(spots) < 520:
        x = rng.uniform(4, W - 8); y = 848 + 90 * rng.random() ** 1.2; near = np.exp(-(np.abs(x - roots[:, 0]) / (.42 * roots[:, 1]) + np.abs(y - roots[:, 2]) / 30.)).max(); keep = .05 + .95 * near
        if (ex['street'][int(y), int(x)] or ex['soil'][int(y), int(x)] > .5) and rng.random() < keep: spots.append((x, y, (1.6 + .06 * (y - 846)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9612, .45, .4); fall[..., 3] *= np.maximum(ex['street'], ex['soil'] > .5)
    for s in SEASONS:
        g = over(turf(ex, s), planters(tex, s))
        if s == 'autumn': g = over(g, fall)
        if s == 'summer': g = over(g, geraniums())
        g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots))))

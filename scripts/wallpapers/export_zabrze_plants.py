#!/usr/bin/env python3
"""Zabrze water tower TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: trees behind the hedge, ornamental grasses in the steel-edged beds, seasonal lawns, fallen leaves.

Layout after the photo by Gabriel Wilk: trees left and right behind the plot, none under the tank; tall grasses and low sedges at the foot of the tower.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>.
Grasses: cut out of the same photo by Gabriel Wilk (CC BY-SA 4.0), recoloured by season. Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Turf: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zabrze_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

from export_gliwice_plants import lawn

SEASONS = ('spring', 'summer', 'autumn', 'winter'); FOOT = 839.
# id, zone, specimen, foot x, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('back', i, z, k, x, FOOT, h, f, hz, sx, b), t) for i, z, k, x, h, f, hz, sx, b, t in [
    ('far_l1', 'left', 'lime', 118, 84, True, .30, 1.2, (32, 160, 1.1, 18), .2), ('far_l2', 'left', 'ash', 222, 90, False, .30, 1.1, (22, 340, 1.0, 10), .5), ('far_l3', 'left', 'lime', 372, 96, False, .28, 1.2, (34, 170, 3.3, 24), -.2), ('far_r1', 'right', 'lime', 1196, 92, False, .30, 1.2, (30, 180, 2.4, 22), .5), ('far_r2', 'right', 'lime', 1296, 82, True, .30, 1.2, (34, 140, 4.4, -20), -.1), ('far_r3', 'right', 'ash', 1412, 96, False, .30, 1.1, (22, 310, 2.2, -10), .4), ('far_r4', 'right', 'lime', 1534, 88, True, .30, 1.2, (30, 150, 5.4, -22), .1),
    ('left_1', 'left', 'lime', 34, 196, True, .12, 1.0, (28, 190, 4.6, -16), .1), ('left_2', 'left', 'ash', 166, 158, True, .15, 1.0, (24, 300, 3.6, 12), .45), ('left_3', 'left', 'lime', 288, 146, False, .17, 1.05, (30, 170, 2.0, 16), -.25), ('left_4', 'left', 'lime', 440, 172, True, .13, 1.0, (26, 200, 2.7, 20), .3),
    ('right_1', 'right', 'lime', 1146, 164, True, .14, 1.0, (32, 150, 1.6, 18), .3), ('right_2', 'right', 'ash', 1252, 136, True, .17, 1.0, (22, 330, 1.4, 8), .35), ('right_3', 'right', 'lime', 1366, 150, False, .15, 1.0, (26, 210, 1.3, -22), .0), ('right_4', 'right', 'ash', 1482, 168, False, .13, 1.0, (20, 330, 1.2, 10), .5), ('right_5', 'right', 'lime', 1636, 204, True, .10, 1.0, (32, 180, .7, -20), .2)]]
# grasses: sprite, foot x, foot y, scale of the photo, mirrored
TALL = [(518, 858, .80, 0), (556, 858.5, .70, 1), (642, 857, .76, 1), (884, 858, .80, 1), (971, 857, .82, 0), (1040, 855.5, .70, 1), (1124, 856.5, .80, 1), (1176, 856, .72, 0), (1238, 856, .80, 0), (1276, 855.5, .66, 1)]
LOW = [(496, 859.5, .50, 0), (590, 858.5, .56, 1), (616, 858, .50, 0), (740, 859.5, .80, 0), (858, 859, .46, 1), (926, 858.5, .52, 0), (1012, 856.5, .50, 1), (1100, 857, .34, 0), (1150, 857, .44, 1), (1208, 857, .50, 0)]
TINT = {'spring': (np.array([.80, 1.06, .46]), .85, .62), 'summer': (np.array([.74, .98, .46]), .88, .96), 'autumn': (None, 0, 1.), 'winter': (np.array([1.14, .99, .72]), .62, .93)}


def grasses():
    """Tall and low clump with true alpha, premultiplied, at photo scale: straw and green against glass and brick."""
    p = np.asarray(Image.open(R.PHOTO).convert('RGB')).astype(float); g = ndi.gaussian_filter; out = []
    c = p[1104:1164, 714:790]; w = ss(6, 24, c[..., 0] - c[..., 2]) * ss(-6, 5, c[..., 0] - c[..., 1]); y, x = np.mgrid[0:60, 0:76]; core = np.exp(-(((x - 38) / 25.) ** 6 + ((y - 38) / 25.) ** 6)); w = np.clip(np.maximum(w, core * ss(24, 36, y)), 0, 1) * np.clip((60 - y) / 4., 0, 1); w *= ss(0, 3, x) * ss(76, 72, x); out.append((c, w))
    c = p[1134:1170, 388:532]; y, x = np.mgrid[0:36, 0:144]; w = ss(.70, .82, g(c[..., 1], .5) / np.maximum(g(c[..., 0], .5), 1)) * ss(8, 24, c[..., 0] - c[..., 2]) * ss(70, 95, c[..., 0]) * ss(14, 27, c[..., 1] - c[..., 2]); w = np.maximum(w, ss(20, 26, y) * ss(12, 30, x) * ss(130, 112, x)); w = w * np.clip((35 - y) / 4., 0, 1); out.append((c, w)); return [np.dstack([c * w[..., None], w]) for c, w in out]


def plant(sprites, s):
    """All grasses of one season, straight alpha 0-255."""
    tint, amount, tall = TINT[s]; o = np.zeros((H, W, 4)); items = sorted([(y, 0, x, k, m) for x, y, k, m in TALL] + [(y, 1, x, k, m) for x, y, k, m in LOW])
    for y, i, x, k, m in items:
        q = sprites[1 if s == 'spring' and i == 0 else i]; q = q[:, ::-1] if m else q; kx, ky = k, k * tall
        if s == 'spring': kx, ky = (k * .42, k * .85) if i == 0 else (k, k * .62)
        h, w = max(6, round(q.shape[0] * ky)), max(8, round(q.shape[1] * kx)); v = np.dstack([np.asarray(Image.fromarray(q[..., j].astype(np.float32)).resize((w, h), Image.BOX if kx < .55 else Image.LANCZOS)) for j in range(4)]); a = np.clip(v[..., 3], 0, 1); c = v[..., :3] / np.maximum(v[..., 3:], .05); lu = (c @ L)[..., None]
        if tint is not None: c = c * (1 - amount) + lu * tint * amount * (1.0 if s == 'winter' else .84)
        z = np.zeros((H, W, 4)); y0, x0 = round(y - h + 1), round(x - w / 2); z[y0:y0 + h, x0:x0 + w] = np.dstack([c.clip(0, 235), a * 255]); o = over(o, z)
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/zabrze-wieza-cisnien'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; main, front = rd('occlusion_main')[..., 3] / 255., rd('occlusion_front')[..., 3] / 255.; hide = (main < 1) * (front < 1) * (1 - ex['hedge']); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 1 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        full = tree(lf, one, n, t)
        for m in SEASONS[:3]: v = season(full, m, 1210 + 7 * n, turn); v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', v) for m, v in lay.items()]: v[..., 3] *= hide; v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    near = rd('terrain_near'); lp, e0 = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
    for n, v in enumerate(R.LAMPS): e0, lp = R.lamp(e0, lp, *v, 950 + n)
    stop = (lp > .02) | (ex['path'] > .5) | (ex['bed'] > .02); gs = grasses(); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(8411); spots = []
    while len(spots) < 520:
        x = rng.uniform(4, W - 14); y = 850 + 80 * rng.beta(1, 1.5); keep = .25 + .75 * ss(1000, 1500, x) + .75 * ss(460, 60, x)
        if rng.random() < keep and not stop[int(y), int(x)] and y < H - 8: spots.append((x, y, (1.5 + .062 * (y - 842)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 8412, .45, .4); fall[..., 3] *= ~stop; turf = 0
    for s in SEASONS:
        g, m = lawn(near, stop, s); turf = int(m.sum()); g = over(g, fall) if s == 'autumn' else g; g = over(g, plant(gs, s) * [1, 1, 1, 1] * np.dstack([np.ones((H, W, 3)), 1 - np.clip(1.2 * lp, 0, 1)])); g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), turf_pixels=turf, fallen_leaves=len(spots), grasses=len(TALL) + len(LOW))))

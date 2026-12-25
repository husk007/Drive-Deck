#!/usr/bin/env python3
"""Elblag Market Gate TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: park trees behind the gate, leaves of the low thicket (in crowns_<season>_back), grass strip, fallen leaves on the pavement.

Trees stand on the grass strip behind the gate, on the feet of the bare trees of the master and in the gaps opened by the narrower tower; none stands in the street.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Thicket and grass: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_elblag_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('left_far', 'left', 'ash', 598, 822, 168, True, .20, 1.0, (22, 310, 2.2, -10)), .4), (('right_far', 'right', 'lime', 1026, 822, 150, False, .20, 1.0, (28, 190, 4.6, -16)), .0), (('left_mid', 'left', 'lime', 676, 823, 186, True, .13, 1.0, (30, 160, 5.4, -22)), .3),
         (('left_1', 'left', 'lime', 556, 824, 236, False, .08, 1.0, (32, 180, .7, -20)), .1), (('left_2', 'left', 'ash', 625, 824, 214, False, .10, 1.0, (20, 330, 1.2, 10)), .45), (('left_3', 'left', 'lime', 728, 824, 222, False, .09, 1.0, (26, 210, 1.3, -22)), -.1),
         (('right_1', 'right', 'lime', 966, 824, 228, True, .09, 1.0, (30, 190, 2.9, 18)), .25), (('right_2', 'right', 'ash', 1008, 824, 204, True, .11, 1.0, (24, 300, 3.6, 12)), .5)]
TINT = {'spring': ([.84, 1.10, .48], .62, 1.18, .55), 'summer': ([.70, 1.04, .44], .86, 1.06, .92), 'autumn': ([1.30, .96, .46], .55, 1.05, .70), 'winter': ([1.04, .98, .88], .45, .90, 1.)}


def green(base, back, hide, s):
    """Seasonal colour of the grass strip and of the leaves in the low thicket; the view behind the bars keeps the same season."""
    t, k, g, cover = TINT[s]; c = base[..., :3]; lu = (c @ L)[..., None]; leaf = np.zeros((H, W, 4)); grass = back * ss(817, 820, Y) * (Y < 826.5) * (1 - R.poly([(803, 700), (890, 700), (890, 840), (803, 840)], 0))
    strip = np.dstack([((c * (1 - k) + lu * np.array(t) * k) * g).clip(0, 235), grass * 255])
    if s != 'winter':
        tuft = ss(.1, .9, noise((H, W), 1.5, 9301) + .55 * noise((H, W), 4.5, 9302) + {'spring': -.35, 'summer': .75, 'autumn': -.05}[s] + .9 * ss(812, 785, Y)); edge = 771 + 3.5 * noise((H, W), 11, 9305)[400][None] + 4.5 * noise((H, W), 4, 9306); wood = np.maximum(back, hide * ss(edge - 1.5, edge + 1.5, Y)) * (Y < 812) * ss(812, 806, Y); shade = 1 + .20 * noise((H, W), 1.1, 9303) + .12 * noise((H, W), 3.2, 9304); rich = np.array(t) * 84 * g * shade[..., None] * (.80 + .30 * ss(812, 778, Y))[..., None]; leaf = np.dstack([rich.clip(0, 235), wood * tuft * cover * 255])
    return strip, leaf


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/elblag-brama-targowa'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); back, main, front = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); bars = R.poly([(803, 700), (890, 700), (890, 840), (803, 840)], 0) > 0; hide = (main < 1) & (front < 1) & ~bars & (X > 526) & (X < 1056); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c)
        full = tree(lf, one, n, ('back',) + t)
        for m in SEASONS[:3]: v = season(full, m, 1410 + 7 * n, turn); v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    bush = {m: green(base, back * ~bars, hide * 1., m)[1] for m in SEASONS[:3]}
    for m in SEASONS[:3]: bush[m][..., 3] *= 1 - tr[..., 3] / 255.; lay[m] = over(bush[m], lay[m])
    for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', lay[m]) for m in SEASONS[:3]]: v[..., 3] *= hide; v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9311); spots = []; st = ex['street']; g0 = np.interp(np.arange(W), [0, 88, 285, 333, 445, 510, 552, 1055, 1216, 1423, 1672], [934, 934, 934, 913, 884, 859, 830, 830, 847, 876, 905])
    while len(spots) < 300:
        x = rng.uniform(6, W - 8); d = rng.random(); y = 828 + 108 * d ** 1.7; edge = np.exp(-max(y - g0[int(x)], 0) / 16.); keep = .12 + .6 * edge + .5 * np.exp(-(y - 828) / 14.) * (500 < x < 1100)
        if st[int(y), int(x)] and rng.random() < keep: spots.append((x, y, (1.5 + .075 * (y - 826)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9312, .45, .4); fall[..., 3] *= st
    stem = 1 - rd('trunks_back')[..., 3] / 255.
    for s in SEASONS:
        g = green(base, back * ~bars, hide * 1., s)[0]; g[..., 3] *= stem
        g = over(g, fall) if s == 'autumn' else g; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots))))

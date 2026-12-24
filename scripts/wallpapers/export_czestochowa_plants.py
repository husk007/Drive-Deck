#!/usr/bin/env python3
"""Czestochowa, Jasna Gora TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: tall park trees behind the wall and behind the iron fence, low evergreen shrubs in the bed, fallen leaves.

Layout after the photos listed in vegetation_anchors.json (looked at only): high broadleaved trees on both sides of the Lubomirski Gate, spreading evergreen shrubs in front of the fence.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main (gate, walls, fence), BASE front, ground_<season>.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves of trees and shrubs: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_czestochowa_base_v2 as R
from export_hiellego_seasons import ball, down
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import on, scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# (layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend), autumn hue
TREES = [(('back', 'left_far', 'park_left', 'ash', 206, 800, 372, False, .20, 1.0, (20, 330, 1.2, 10)), .1), (('back', 'left_edge', 'park_left', 'lime', -6, 806, 432, True, .10, 1.0, (28, 190, 4.6, -16)), .35), (('back', 'left_near', 'park_left', 'lime', 118, 808, 470, False, .05, .92, (30, 170, 2.0, 16)), -.15),
         (('back', 'right_far', 'fence_right', 'lime', 1486, 800, 300, True, .20, .95, (28, 180, 5.2, 16)), .3), (('back', 'right_near', 'fence_right', 'ash', 1588, 807, 520, False, .05, 1.0, (22, 330, 1.4, 8)), .45), (('back', 'right_edge', 'fence_right', 'lime', 1684, 809, 452, True, .04, .92, (26, 210, 1.3, -20)), -.1)]
# centre x, foot y, width, height above the foot
SHRUBS = [(1180, 848, 92, 25), (1268, 853, 132, 42), (1420, 860, 150, 50), (1345, 860, 140, 36), (1580, 870, 172, 58), (1500, 870, 150, 42), (1668, 878, 150, 52)]


def shrubs(lf):
    """Low spreading evergreens: dense fine tufts, flat foot, own shade on the soil."""
    y, x = np.mgrid[0:H, 0:W] + .5; out = np.zeros((H, W, 4))
    for n, (cx, fy, w, h) in enumerate(SHRUBS):
        b, z = ball(lf, w, h * 1.35, .105, 7700 + n); v = np.roll(down(b[:, ::-1] if n % 2 else b, z, cx - 200, fy - .56 * h), 200, 1); v[:, :200] = 0; v[..., 3] *= ss(fy + 1.8, fy - 1.2, y + 1.4 * noise((H, W), (.8, 2.2), 7720 + n)); t = np.clip((fy - y) / h, 0, 1); lu = (v[..., :3] @ L)[..., None]
        v[..., :3] = (lu * .55 + v[..., :3] * .45) * np.array([.90, 1.02, .74]) * (.62 + .50 * t)[..., None]; sh = 165 * np.exp(-(((x - cx - 4) / (.50 * w)) ** 2 + ((y - fy) / 4.) ** 2) ** 1.4); out = over(over(out, np.dstack([np.full((H, W, 3), (24., 20., 17.)), sh])), v)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/czestochowa-jasna-gora'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    main, front = rd('occlusion_main')[..., 3] / 255., rd('occlusion_front')[..., 3] / 255.; hide = (main < 1) & (front < 1); yy, xx = np.mgrid[0:H, 0:W]; hide &= ~((xx > 380) & (xx < 760)); lf = crown(Image.open(a.photo)); anchors = []      # nothing in the arch
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='wysokie drzewo parkowe' if h > 340 else 'drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 20 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        full = tree(lf, one, n, t); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 900 + n) + .40 * noise((H, W), max(3., .05 * h), 930 + n))
        for m in SEASONS[:3]: v = season(full, m, 510 + 7 * n, turn); v[..., 3] *= airy if m == 'summer' and haze < .2 else 1; v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', v) for m, v in lay.items()]: v[..., 3] *= hide; save(v, o / f'{n}.png')
    ev = shrubs(lf); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9811); spots = []; foot = np.interp(np.arange(W), *R.FOOT)
    while len(spots) < 560:
        x = rng.uniform(4, W - 14); near = min(abs(x - t[0][4]) / (.6 * t[0][6]) for t in TREES); y = foot[int(x)] + 2 + (76 * rng.random() if rng.random() < .55 else 14 * rng.random())
        if y < H - 8 and rng.random() < np.exp(-near ** 2 / 2) + .06: spots.append((x, y, (3.2 + .075 * (y - 845)) * rng.uniform(.75, 1.25)))
    TINT = dict(spring=[1.06, 1.10, .92], summer=[1., 1., 1.], autumn=[1.0, .96, .90], winter=[.90, .89, .90]); fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9812, .45, .4)
    for s in SEASONS: g = ev.copy(); g[..., :3] *= TINT[s]; g = over(fall, g) if s == 'autumn' else g; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    Path('/tmp/w/anchors.json').write_text(json.dumps(anchors, ensure_ascii=False)); print(json.dumps(dict(trees=len(anchors), shrubs=len(SHRUBS), fallen_leaves=len(spots))))

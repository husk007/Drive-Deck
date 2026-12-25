#!/usr/bin/env python3
"""Lublin Krakowska Gate TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: four white round planters with small ball-headed trees and low planting.

An aerial photo of the square (looked at only, see vegetation_anchors.json) shows such planters on both sides of the gate. Order: BASE front, trunks_front (planters, soil, stems), crowns_<season>_front, ground_<season>.
Stems: the project's own vegetation_tree_bare_01.png. Leaves: ImreKiss (CC BY 3.0). Low evergreens: Piotr Kozurno (CC BY-SA 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Planter surface: plaster of the tower storey in BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import export_hiellego_seasons as hs
from export_hiellego_trunks import CX, foot_y, tree, warp
from export_mszczonow_trunks import H, W, L, over, place, save, ss
from export_skierniewice_seasons import scatter
from export_town_seasons import crown, noise, season

SEASONS = ('spring', 'summer', 'autumn', 'winter')
HORIZON = 825.                                             # eaves, string course and foot of the yellow wing meet the eye level here
# id, centre x, foot row, half width, mirrored, warp phase, tree sprite height (its lowest fifth is under the soil: a short clear stem), hue shift
PLANTERS = [('planter_left_far', 110, 899, 41, False, 4.4, 92, -.15), ('planter_left_near', 287, 906, 45, True, 2.9, 101, .25), ('planter_right_far', 1190, 904, 43, False, 1.6, 98, .05), ('planter_right_near', 1434, 911, 47, True, 5.3, 106, -.05)]
N = 4


def shape(x, foot, r):
    """Rim height and the flat ellipses of rim and foot, from the eye level and a rim .75 m above the paving."""
    d = foot - HORIZON; h = .375 * d; return h, r * (d - h) / 1400 * 1.25, r * d / 1400 * 1.25


def planter(base, x, foot, r, seed):
    """Tapered concrete drum with a rounded lip, drawn at 4x; its grain is the photographed plaster of the project's own BASE."""
    h, er, ef = shape(x, foot, r); w, t = int(2 * r + 16) * N, int(h + 14) * N; yy, xx = np.mgrid[0:t, 0:w].astype(float); px, py = (xx + .5) / N - (r + 8), (yy + .5) / N - 6 - er      # py = 0 on the rim axis
    v = np.clip(py / (h - ef), 0, 1); half = r * (1 - .10 * v ** 1.3) * np.where(py < 4.2, 1.0, .965); u = np.clip(px / half, -1, 1); c = np.sqrt(1 - u ** 2)
    low = h - ef + ef * c * .93; body = np.clip((half - abs(px)) * N + .5, 0, 1) * np.clip(py * N + .5, 0, 1) * np.clip((low - py) * N + .5, 0, 1); top = np.clip((1 - np.hypot(px / r, py / er)) * er * N + .5, 0, 1); hole = np.clip((1 - np.hypot(px / (r - 3.2), (py - .15) / max(er - .55, .5))) * er * N + .5, 0, 1)
    tex = base[332:362, 434:494, :3] @ L; tex = tex - ndi.gaussian_filter(tex, 9); tex = np.block([[tex, tex[:, ::-1]], [tex[::-1], tex[::-1, ::-1]]]); rng = np.random.default_rng(seed); a = np.arcsin(u) * r * .9 + rng.uniform(0, 60)
    g = ndi.map_coordinates(tex, [(py + rng.uniform(0, 30)) % 60, a % 120], order=1, mode='wrap'); stain = noise((t, w), (22, 5), seed) * ss(.0, 1, v)                                 # rain streaks grow towards the foot
    lit = .70 + .30 * np.clip(c * .80 - u * .52, 0, 1.05); lit = lit * (1 - .13 * ss(.72, 1, v)) * np.where(py < 4.2, 1.035, 1 - .20 * np.exp(-np.clip(py - 4.2, 0, None) / 1.3)); val = 214 * lit + .9 * g - 2.6 * stain * ss(.2, 1, v)
    o = np.zeros((t, w, 4)); o[..., :3] = val[..., None] * np.array([1.0, .966, .905]); o[..., 3] = 255 * body; rimv = np.dstack([np.repeat((219 + g)[..., None], 3, 2) * [1, .968, .912], 255 * top]); soil = np.dstack([np.full((t, w, 3), (54., 45., 37.)) * (1 + .1 * noise((t, w), 3, seed + 1))[..., None], 255 * hole])
    o = over(over(o, rimv), soil); c4 = o.copy(); c4[..., :3] *= c4[..., 3:] / 255.; q = c4.reshape(t // N, N, w // N, N, 4).mean((1, 3)); q[..., :3] = np.where(q[..., 3:] > .2, q[..., :3] * 255 / np.maximum(q[..., 3:], .2), 0)
    full = np.zeros((H, W, 4)); y0, x0 = round(foot - h - 6 - er), round(x - r - 8); full[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; return full


def shade(x, foot, r):
    """Soft contact shadow on the setts, a little longer to the right, away from the light of BASE."""
    yy, xx = np.mgrid[0:H, 0:W] + .5; e = shape(x, foot, r)[2]; d = np.hypot((xx - x - .10 * r) / (r * .98), (yy - foot + e + .6) / (e + 2.6)); f = np.hypot((xx - x - .32 * r) / (r * 1.25), (yy - foot + e) / (e + 5.))
    return np.dstack([np.full((H, W, 3), (34., 32., 31.)), 165 * ss(1.12, .86, d) + 60 * ss(1.1, .4, f) * (1 - ss(1.12, .86, d))])


def flowers(g, s, seed):
    """Small blooms among the leaves; colours of common bedding plants, no species is claimed."""
    pal = dict(spring=[(232, 206, 96), (226, 222, 214), (150, 116, 176)], summer=[(228, 224, 216), (206, 120, 138), (228, 224, 216)], autumn=[(158, 92, 122), (196, 150, 74), (142, 84, 116)]).get(s)
    if pal is None: return g
    rng = np.random.default_rng(seed); a = g[..., 3]; ys, xs = np.nonzero(a > 170); n = len(ys) // dict(spring=22, summer=18, autumn=16)[s]; o = np.zeros((H, W, 4)); yy, xx = np.mgrid[-3:4, -3:4]
    for j in rng.choice(len(ys), n, replace=False):
        y, x = ys[j], xs[j]; r = rng.uniform(.55, 1.0); m = np.clip(r + .5 - np.hypot(xx + rng.uniform(-.4, .4), (yy + rng.uniform(-.4, .4)) * 1.2), 0, 1); c = np.array(pal[rng.integers(3)], float) * rng.uniform(.78, 1.0); p = np.s_[y - 3:y + 4, x - 3:x + 4]; o[p] = over(o[p], np.dstack([np.broadcast_to(c, (7, 7, 3)), 215 * m]))
    return over(g, o)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/lublin-brama-krakowska'); ap.add_argument('--tree', type=Path, default=C / 'vegetation_tree_bare_01.png'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--juniper', type=Path, default=C / 'skierniewice-seasons-v1-20261222/source-palace-kozurno-cc-by-sa-3.0-3840.jpg'); ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.asarray(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float); sp = tree(Image.open(a.tree)); lf = crown(Image.open(a.photo)); tr = np.zeros((H, W, 4)); anchors = []; crowns = {s: np.zeros((H, W, 4)) for s in SEASONS[:3]}
    for n, (i, x, foot, r, flip, ph, h, hue) in enumerate(PLANTERS):
        soil = foot - shape(x, foot, r)[0]; tr = over(tr, shade(x, foot, r)); tr = over(tr, planter(base, x, foot, r, 8100 + n)); sink = .20 * h; k = h / (foot_y - 40.); t = place(warp(sp, ph), (CX, foot_y), k, 1.3, (x, soil + sink), flip); t[round(soil + .5):] = 0; tr = over(tr, t)
        b, z = hs.ball(lf, .50 * h, .455 * h, 1.05 * h / 300, 8200 + n); full = hs.down(b[:, ::-1] if flip else b, z, x, soil + sink - .775 * h)
        for s in SEASONS[:3]: v = season(full, s, 8220 + 7 * n, hue); v[..., :3] *= dict(spring=.94, summer=1.04, autumn=1.0)[s]; crowns[s] = over(crowns[s], v)
        anchors.append(dict(id=i, kind='małe drzewko o kulistej koronie w donicy', planting_zone='okrągła donica na płycie placu', layer='trunks_front.png', trunk_foot_xy=[x, round(soil, 1)], height_px=round(h - sink, 1), mirrored=flip, planter=dict(foot_row=foot, width_px=2 * r, rim_row=round(soil, 1)), crown_center_xy=[x, round(soil + sink - .775 * h, 1)], sprite_bbox_xyxy=[int(q) for q in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()]))
    tr[..., 3][tr[..., 3] < 4] = 0; save(tr, o / 'trunks_front.png')
    for s in SEASONS[:3]: save(crowns[s], o / f'crowns_{s}_front.png')
    rng = np.random.default_rng(8300); hs.DOMES = [(x + q * r, foot - shape(x, foot, r)[0] - 3.4 + .8 * abs(q), 2 * r * w) for _, x, foot, r, *_ in PLANTERS for q, w in ((-.62, .36), (.60, .38), (-.02, .44), (-.34, .34), (.33, .33))]
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); lv = [at.crop((q[1].start, q[0].start, q[1].stop, q[0].stop)) for q in ndi.find_objects(lab) if min(q[0].stop - q[0].start, q[1].stop - q[1].start) > 24]; spots = []
    while len(spots) < 150:
        _, x, foot, r, *_r = PLANTERS[rng.integers(4)]; u, v = x + rng.normal(0, 1.15 * r), foot + rng.normal(2, 6)
        if 4 < u < W - 8 and v < 936 and v > (foot + .8 if abs(u - x) < r + 2 else 884): spots.append((u, v, 1.5 + .032 * (v - 875) + rng.uniform(0, 1.1)))
    fallen = scatter(lv, sorted(spots, key=lambda q: q[1]), 8301, .45, .4); jn = Image.open(a.juniper).convert('RGB')
    for s in SEASONS: g = flowers(hs.tufts(jn, s), s, 8310); save(over(fallen, g) if s == 'autumn' else g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=anchors, fallen_leaves=len(spots)), ensure_ascii=False))

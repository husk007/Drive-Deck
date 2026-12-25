#!/usr/bin/env python3
"""Torun Old Town Hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: two limes in paved pits before the right front.

A night photo of the same corner (looked at only, see vegetation_anchors.json) shows leafy trees standing on the square right of the corner turret. Order: BASE front, trunks_front, crowns_<season>_front, ground_<season>.
Bare limes: Horst Bechtel (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Pits: project material.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import on, scatter
from export_town_seasons import crown, noise, season
from export_town_trunks import LIME_MARKS, contact

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend; the farther one first
TREES = [('front', 'lime_far', 'right_pit_far', 'lime', 1392, 867, 236, True, .04, .90, (30, 170, 2.0, 14)), ('front', 'lime_near', 'right_pit_near', 'lime', 1290, 876, 288, False, .02, .94, (28, 190, .5, -18))]
PITS = [(1392, 867, 15, 2.6), (1290, 876, 19, 3.6)]      # centre, half width, half depth


def pits(k=4):
    """Soil flush with the setts and its stone rim."""
    a, b = (Image.new('L', (W * k, H * k)) for _ in range(2))
    for x, y, w, d in PITS:
        t = (x - W / 2) * .018                                                      # sides run to the vanishing point of the square
        quad = lambda g: [((x - (w + g) * .90 - t * .5) * k, (y - d - g * .35) * k), ((x + (w + g) * .90 - t * .5) * k, (y - d - g * .35) * k), ((x + (w + g) * 1.08 + t * .5) * k, (y + d + g * .45) * k), ((x - (w + g) * 1.08 + t * .5) * k, (y + d + g * .45) * k)]
        ImageDraw.Draw(a).polygon(quad(2.2), fill=255); ImageDraw.Draw(b).polygon(quad(0), fill=255)
    f = lambda i: np.asarray(i.resize((W, H), Image.BOX)) / 255.; return f(a), f(b)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/torun-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); y, x = np.mgrid[0:H, 0:W] + .5
    sp = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); tr = np.zeros((H, W, 4)); one = []; anchors = []
    for n, (_, i, zone, _, fx, fy, h, flip, haze, sx, b) in enumerate(TREES):
        put = lambda v: place(bend(v, *b), (593, 1334), h / 1236., sx, (fx, fy), flip); t = put(sp); t[..., :3] = t[..., :3] * (1 - haze) + np.array([139, 137, 134]) * haze; t[..., 3] *= np.clip(fy + 1.2 - y + .5 * noise((H, W), 1, 7100 + n), 0, 1); one.append(t[..., 3] / 255.); tr = over(over(tr, contact(fx, fy, h * .03)), t)
        c = dict(id=i, kind='lipa', planting_zone=zone, layer='trunks_front.png', trunk_foot_xy=[fx, fy], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()])
        for m, (mx, my) in LIME_MARKS.items():
            yy, xx = np.mgrid[0:sp.shape[0], 0:sp.shape[1]]; d = np.zeros(sp.shape); d[..., 3] = 255 * np.exp(-((xx - mx - 120) ** 2 + (yy - my - 90) ** 2) / 72.); cy, cx = ndi.center_of_mass(put(d)[..., 3]); c[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]
        anchors.append(c)
    tr[..., 3][tr[..., 3] < 5] = 0; save(tr, o / 'trunks_front.png')
    ph = crown(Image.open(a.photo)); crowns = {s: np.zeros((H, W, 4)) for s in SEASONS}
    for n, t in enumerate(TREES):
        full = tree(ph, one[n], n, t); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 7200 + n) + .40 * noise((H, W), max(3., .05 * t[6]), 7210 + n))
        for s in SEASONS[:3]: v = season(full, s, 7220 + 7 * n, (.25, -.10)[n]); v[..., 3] *= airy if s == 'summer' else 1; v[..., :3] = v[..., :3] * (1 - t[8]) + np.array([150, 156, 158]) * t[8]; crowns[s] = over(crowns[s], v)
    for s in SEASONS[:3]: save(crowns[s], o / f'crowns_{s}_front.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]; rng = np.random.default_rng(7400); spots = []
    while len(spots) < 430:
        n = rng.random() < .62; u, v = (TREES[1][4] + rng.normal(0, 105), 876 + rng.normal(0, 13)) if n else (TREES[0][4] + rng.normal(0, 80), 867 + rng.normal(0, 8))
        if 1090 < u < 1668 and np.interp(u, [1090, 1250, 1384, 1671], [863, 859, 855, 855]) < v < 936: spots.append((u, v, 1.4 + .035 * (v - 852) + rng.uniform(0, 1.1)))
    rim, soil = pits(); tw = tr[..., 3:] / 255.
    for s in SEASONS:
        q = 1 + .12 * noise((H, W), (.6, 1.4), 7103); g = np.dstack([np.array([112, 110, 105.]) * (1 + .05 * noise((H, W), .8, 7104))[..., None], rim * 255]); g = on(np.dstack([np.array([62, 53, 44.]) * q[..., None] * (.85 if s == 'winter' else 1), soil * 255]), g)
        if s in ('spring', 'summer'): m = soil * ss(.35, .9, noise((H, W), (.6, 1.2), 7105 + (s == 'summer'))) * .55; g = on(np.dstack([np.array([84, 104, 48.]) * q[..., None], m * 255]), g)      # sparse weeds
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda q: q[1]), 7401, .45, .4), g)
        body = np.clip((tw - .45) / .4, 0, 1); g[..., :3] = g[..., :3] * (1 - tw) + tr[..., :3] * tw; g[..., 3:] *= 1 - body; save(g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=anchors, fallen_leaves=len(spots))))

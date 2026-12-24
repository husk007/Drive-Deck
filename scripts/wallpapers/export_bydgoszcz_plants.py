#!/usr/bin/env python3
"""Bydgoszcz granaries TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: the bank-side lawn with a clipped hedge and two limes on the left, shrubs by the granary and at the right end of the quay.

Zones come from camera.json (planting_zones), where BASE V2 cleared the plants of the first master. All plants are rooted between the walls and the railing:
order BASE front, trunks_front, crowns_<season>_front, ground_<season>; every layer is already cut by the railing, lamp and bollards, the ground also by the trees.
Bare limes: Horst Bechtel (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Hedge: Piotr Kozurno (CC BY-SA 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Shrub twigs and turf: project material.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bydgoszcz_base_v2 as R
from export_hiellego_seasons import ball, down
from export_kosciol_seasons import hedge
from export_lodz_trunks import shrub
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import lawns, tree
from export_skierniewice_seasons import CX, CY, on, scatter
from export_town_seasons import crown, noise, season
from export_town_trunks import LIME_MARKS, contact, grass

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend
TREES = [('front', 'lime_small', 'left_small_tree', 'lime', 71, 719, 138, True, .05, .84, (30, 170, 2.0, 16)), ('front', 'lime_large', 'left_tree', 'lime', 226, 722, 296, False, .03, .94, (28, 190, .5, -18))]
# zone, x, foot, crown width, height, mirrored, part of the bare crown used
SHRUBS = [('granary_shrub', 562, 711, 40, 38, 0, .62), ('granary_shrub', 590, 712, 46, 50, 1, .68), ('right_shrub', 1662, 745, 78, 82, 0, .84), ('right_shrub', 1602, 744.6, 72, 70, 1, .80), ('right_shrub', 1634, 745.4, 60, 54, 0, .70), ('right_shrub', 1571, 745, 54, 48, 1, .66)]
HEDGE = [[(-12, 711), (200, 712), (452, 712)], [(494, 713), (548, 713.4)]]
TURF = [[(-2, 698.6), (343, 704), (344, 701.6), (450, 700.6), (456, 701), (454, 723.6), (-2, 721)], [(490, 701.4), (538, 702.4), (603, 704), (612, 726.4), (488, 724)]]
BED = [(1548, 742.6), (1674, 743.4), (1674, 748), (1544, 746.8)]


def edge(z, seed):
    """Polygon with a slightly uneven border."""
    b = ndi.gaussian_filter(R.polys([z]), .8, mode='nearest'); return ss(.28, .72, b + .13 * noise((H, W), (.6, 3), seed)) * (b > .04)


def turf(pk, s, y, x):
    """The project's own Palace of Culture lawn in the same season, flattened to this view."""
    g = lawns(pk, s, np.zeros((H, W)))[0][..., :3]; p = g[757:817, 1013:1413]; h = round(p.shape[0] * .42); q = np.asarray(Image.fromarray(p.clip(0, 255).astype(np.uint8)).resize((round(p.shape[1] * .42), h), Image.BOX)).astype(float)
    q = np.pad(q, ((0, 0), (0, q.shape[1]), (0, 0)), mode='symmetric'); c = q[np.clip((y - 696).astype(int), 0, h - 1), x.astype(int) % q.shape[1]]
    t = np.maximum.reduce([edge(z, 6101) for z in TURF])
    return np.dstack([c * (.90 + .08 * ss(700, 722, y))[..., None], t * 255])


def laid(b, n, cx, cy):
    """down() for a tuft that runs past the right edge of the frame."""
    c = max(0, round(cx * n - b.shape[1] / 2) + b.shape[1] - W * n); c += c % 2; return down(b[:, :b.shape[1] - c], n, cx - c / 2 / n, cy)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/bydgoszcz-spichrze'); ap.add_argument('--master', type=Path, default=C / 'bydgoszcz-spichrze-alpha-repair-20261212/repaired-master-v2.png'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg')
    ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg'); ap.add_argument('--palace', type=Path, default=C / 'skierniewice-seasons-v1-20261222/source-palace-kozurno-cc-by-sa-3.0-3840.jpg')
    ap.add_argument('--lawn', type=Path, default=D / 'scenes/warszawa-pkin/terrain_near.png'); ap.add_argument('--tree', type=Path, default=C / 'vegetation_tree_bare_01.png'); ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    y, x = np.mgrid[0:H, 0:W] + .5; clear = 1 - R.build(np.array(Image.open(a.master).convert('RGBA')))[1]              # railing, lamp and bollards stand before every plant
    # TRUNKS
    sp = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); tr = np.zeros((H, W, 4)); one = []; anchors = []
    for n, (_, i, zone, _, fx, fy, h, flip, haze, sx, b) in enumerate(TREES):
        put = lambda v: place(bend(v, *b), (593, 1334), h / 1236., sx, (fx, fy), flip); t = put(sp); t[..., :3] = t[..., :3] * (1 - haze) + np.array([139, 137, 134]) * haze; t[..., 3] *= grass(fy, n); one.append(t[..., 3] / 255.); tr = over(over(tr, contact(fx, fy, h * .03)), t)
        c = dict(id=i, kind='lipa', planting_zone=zone, layer='trunks_front.png', trunk_foot_xy=[fx, fy], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()])
        for m, (mx, my) in LIME_MARKS.items():
            yy, xx = np.mgrid[0:sp.shape[0], 0:sp.shape[1]]; d = np.zeros(sp.shape); d[..., 3] = 255 * np.exp(-((xx - mx - 120) ** 2 + (yy - my - 90) ** 2) / 72.); cy, cx = ndi.center_of_mass(put(d)[..., 3]); c[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]
        anchors.append(c)
    tree_a = tr[..., 3].copy(); bare = Image.open(a.tree).convert('RGBA'); sh = np.zeros((H, W, 4))
    for k, (zone, cx, rim, w, h, f, z) in enumerate(SHRUBS):
        v = np.zeros((H, W, 4))
        for dx, hh, fl, sq in ((.06, .88, 1 - f, .88), (0, 1., f, 1.)): v = over(v, shrub(bare, cx + dx * w, rim, w, h * hh, fl, z, sq))
        v[..., :3] *= (.52 + .36 * ss(rim, rim - h, y))[..., None] * np.array([1.0, .90, .84]); v[..., 3] *= np.clip(rim - y + .8, 0, 1); sh = over(over(sh, contact(cx, rim, w * .30)), v); anchors.append(dict(id=f'{zone}_{k + 1}', kind='krzew', planting_zone=zone, layer='trunks_front.png', trunk_foot_xy=[cx, rim], crown_width_px=w, height_px=h, mirrored=bool(f), crown_center_xy=[cx, round(rim - .55 * h, 1)]))
    tr = over(tr, sh); tr[..., 3] *= clear; tr[..., 3][tr[..., 3] < 5] = 0; save(tr, o / 'trunks_front.png')
    # crowns
    ph = crown(Image.open(a.photo)); crowns = {s: np.zeros((H, W, 4)) for s in SEASONS}
    for n, t in enumerate(TREES):
        full = tree(ph, one[n], n, t); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 6200 + n) + .40 * noise((H, W), max(3., .05 * t[6]), 6210 + n))
        for s in SEASONS[:3]: v = season(full, s, 6220 + 7 * n, (.30, -.15)[n]); v[..., 3] *= airy if s == 'summer' else 1; v[..., :3] = v[..., :3] * (1 - t[8]) + np.array([150, 156, 158]) * t[8]; crowns[s] = over(crowns[s], v)
    full = np.zeros((H, W, 4)); shade = np.ones((H, W))
    for k, (zone, cx, rim, w, h, f, _) in enumerate(SHRUBS):
        for j, (dx, dy, q) in enumerate(((.0, .44, .86), (-.23, .36, .60), (.24, .38, .58), (.01, .56, .74))): b, z = ball(ph, w * q, h * q * 1.08, .10 + .0009 * w, 6300 + 5 * k + j); b = b[:, ::-1] if f else b; b[..., :3] *= .72 if j == 0 else 1; full = over(full, laid(b, z, cx + dx * w, rim - h * dy))
        near = (abs(x - cx) < .8 * w) & (y > rim - h * 1.3); shade = np.where(near, 1 - .36 * ss(rim - .5 * h, rim, y), shade); full[..., 3] *= np.where(near, 1 - ss(rim - .16 * h, rim - .02 * h, y + .08 * h * noise((H, W), (1.5, 2.5), 6340 + k)), 1)
    full[..., :3] *= shade[..., None]; air = noise((H, W), 1.4, 6350) + .5 * noise((H, W), 3.2, 6351); box = {}
    core = ndi.gaussian_filter(full[..., 3] / 255., 2.2); core = np.dstack([np.full((H, W, 3), (40., 50., 26.)), 235 * ss(.55, .85, core)])       # shaded inside of the summer shrubs: no wall shows through
    for i, s in enumerate(SEASONS[:3]):
        v = season(full, s, 6360 + i, (.1, .1, .2)[i]); v[..., :3] *= dict(spring=1.0, summer=.96, autumn=.96)[s]; v[..., 3] *= ss(*dict(spring=(-.8, .2), summer=(-2.2, -1.2), autumn=(-1.1, -.1))[s], air); crowns[s] = over(crowns[s], over(core, v) if s == 'summer' else v); crowns[s][..., 3] *= clear; save(crowns[s], o / f'crowns_{s}_front.png')
    # lawn, soil under the right shrubs, hedge, fallen leaves
    c = np.asarray(Image.open(a.palace).convert('RGB').crop((CX, CY, CX + 1020, CY + 880))).astype(float); pk = np.asarray(Image.open(a.lawn).convert('RGBA')).astype(float); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]; rng = np.random.default_rng(6400); spots = []
    while len(spots) < 520:
        k = rng.random(); u, v = (226 + rng.normal(0, 95), 716 + abs(rng.normal(0, 5.5))) if k < .62 else (71 + rng.normal(0, 40), 715 + abs(rng.normal(0, 5))) if k < .84 else (rng.uniform(496, 604), rng.uniform(712, 727))
        if 2 < u < 612 and 706 < v < 730: spots.append((u, v, rng.uniform(1.5, 2.6)))
    bed = edge(BED, 6102); tw = tr[..., 3] / 255.
    for s in SEASONS:
        g = turf(pk, s, y, x); g = on(np.dstack([np.array([66, 56, 46.]) * (1 + .10 * noise((H, W), (.6, 1.4), 6103))[..., None] * (.8 if s == 'winter' else 1), bed * 255]), g)
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda q: q[1]), 6401, .45, .4), g)
        for k, line in enumerate(HEDGE): g = on(hedge(c, s, line, 27, 27, 6410 + 10 * k), g)
        w = tr[..., 3:] / 255.; body = np.clip((w - .45) / .4, 0, 1) if s == 'winter' else np.clip(np.maximum((w - .45) / .4, crowns[s][..., 3:] / 255.), 0, 1); g[..., :3] = g[..., :3] * (1 - w) + tr[..., :3] * w; g[..., 3:] *= 1 - body; g[..., 3] *= clear; save(g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=anchors, fallen_leaves=len(spots)))); (o / '_anchors.json').write_text(json.dumps(anchors)) if a.out else None

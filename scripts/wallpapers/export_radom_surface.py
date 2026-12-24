#!/usr/bin/env python3
"""Radom town hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front (square, lawns, lamps), trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front. Panes and lamp glass stay dry and free of snow; snow_cover_front leaves out the stems. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_radom_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(770., 1.7, 1400.)
FOOT = np.interp(X, *R.FOOT)
PATHS = [([(1060, 815), (1062, 860), (1090, 960)], 1.2), ([(-5, 872), (600, 878), (1100, 868), (1680, 880)], 1.0), ([(905, 811), (1000, 822), (1290, 812)], .6)]
# ledges: top edge, depth
COURSES = [([(300, 625.5), (398, 625.5)], 1.8), ([(399, 621.5), (549, 621.5)], 2.0), ([(550, 625.8), (992, 626)], 1.8), ([(1142, 626.5), (1648, 625.5)], 1.8), ([(90, 640.3), (299, 640.3)], 1.8), ([(90, 614.3), (299, 614.3)], 1.3), ([(0, 641), (84, 641)], 1.6), ([(0, 516.5), (52, 516.5)], 1.6), ([(0, 657), (52, 657)], 1.5),
           ([(993, 589), (1139, 589)], 2.4), ([(992, 623.5), (1000, 623.5)], 1.4), ([(0, 444.5), (60, 444.5)], 2.4), ([(59, 442.5), (87, 442.5)], 2.4), ([(396, 101.8), (557, 101.8), (576, 116)], 2.8), ([(1642, 508), (1672, 508)], 2.0), ([(1646, 565), (1672, 565)], 1.4)]
STEPS = [(990, 1140, 777.5), (982, 1153, 784.5), (975, 1163, 792.5), (970, 1173, 800), (967, 1181, 807.8)]


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); lip = ndi.grey_dilation(np.maximum(om, ob), (5, 1)); n = 0
    items = list(COURSES) + [([(x0 - 1, t - 1.2), (x1 + 1, t - 1.2)], 2.6) for k, (x0, x1, t, _, _) in R.PARAPETS.items() if k not in ('tower', 'bay')] + [([(295, 350.8), (399.5, 350.8)], 2.6)]
    items += [([(a - 35 * k, 601), (a + 35 * k, 601)], 1.5) for a, k in [(x, 1) for x in R.UP + [R.BAY] if abs(x - 1060) > 5] + [(R.TOWER_AXIS, .74)]] + [([(a - 26, 751.5), (a + 26, 751.5)], 1.7) for a in (627.5, 726.5, 824.5, 962, 1158.5, 1288, 1379, 1469, 1558, 348, 473.5)] + [([(a - 24, 755), (a + 24, 755)], 1.6) for a in (147.5, 243.5)]
    items += [([(x - 7.2, 436.4), (x + 7.2, 436.4)], 1.2) for x in R.SLITS] + [([(429, 252.6), (471, 252.6)], 1.5), ([(476, 252.6), (518, 252.6)], 1.5), ([(447, 276.6), (501, 276.6)], 1.6), ([(453.5, 351.2), (493, 351.2)], 1.2)]
    items += [([(a - 37, 522), (a - 23, 522)], 1.2) for a in R.UP + [R.BAY] if abs(a - 1060) > 5] + [([(a + 23, 522), (a + 37, 522)], 1.2) for a in R.UP + [R.BAY] if abs(a - 1060) > 5]
    items += [([(a - 33 * np.cos(t), 523 - 36.5 * np.sin(t)) for t in np.linspace(.75, 2.39, 14)], 1.3) for a in R.UP + [R.BAY]] + [([(a, y), (b, y)], 1.7) for a, b, y in STEPS[:-1]] + [([(944, 776.5), (970, 776.5)], 2.2), ([(1171, 776.5), (1198, 776.5)], 2.2), ([(945, 776), (962, 768), (982, 760)], 1.6), ([(1138, 760), (1160, 768), (1176, 775.5)], 1.6), ([(0, 779), (84, 779)], 0.9)]
    for p, t in items: n += 1; a, s = ledge(p, t, .5, 9600 + n); A = merge(A, a * lip * .95, s)
    r = ndi.grey_opening(rim(np.maximum(om, ob), 2, 1), (1, 3)) * (Y < 452); A = merge(A, np.clip(1.2 * ndi.gaussian_filter(r, .4), 0, 1) * om * .92, .96 * np.ones((H, W))); hedge = ob * (Y > 778); A = merge(A, hedge * np.clip(ss(785, 779, Y) + .5 * ss(0, 12, lu - ndi.gaussian_filter(lu, 3)), 0, .9), .92 * np.ones((H, W)))
    return A[0] * (1 - np.minimum(1.5 * glass, 1)) * (1 - of), A[1]


def lamp_mask(rd):
    z = np.zeros((H, W), np.float32); e = np.zeros((H, W, 3), np.float32)
    for i, (x, f) in enumerate(R.LAMPS): e, z = R.lamp(e, z, x, f, 460 + i)
    return z.astype(float) * (rd('terrain_near')[..., 3] > 0)


def front(rd):
    near = rd('terrain_near')[..., 3] / 255.; lu = rd('base_reference')[..., :3] @ L; lawn = np.clip(rd('ground_summer')[..., 3] / 255., 0, 1); lp = lamp_mask(rd); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); depth = ss(835, 885, Y); rel = G.relief(9700, ((3.6, .055), (1.4, .035), (.6, .020))); A = np.zeros((H, W)), np.ones((H, W)); on = near * (1 - np.clip(1.2 * lp, 0, 1)) * ((Y >= FOOT - .5) | (poly(R.BED) > .5))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.85, .7, .6))]) * (1 - lawn); prints = ss(-.2, 1., G.field(.7, 9703) + .5 * G.field(1.4, 9704)); thin = ss(.7, 2.1, G.field(5., 9705) + .7 * G.field(1.7, 9706)) * (1 - lawn); joint = ss(-3, -15, hp) * depth * (1 - lawn); tips = ss(1.35, 2.2, noise((H, W), (.9, 1.0), 9707) + .4 * noise((H, W), (3, 9), 9708))
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint - lawn * .22 * tips; edge = ss(-.5, 3, Y - FOOT + 9 * (poly(R.BED) > .5) + 1.0 * noise((H, W), (1, 9), 9709)); face = np.maximum(poly([(-4, 836.4), (907, 836.4), (907, 841.5), (-4, 841.5)]), np.maximum(poly([(1296, 805), (1380, 824), (1636, 824), (1636, 833), (1380, 834), (1296, 813)]), 0)); steps = np.maximum.reduce([poly([(a, y + 2), (b, y + 2), (b, y + 6), (a, y + 6)]) for a, b, y in STEPS[-1:]])
    A = merge(A, on * (.62 + .38 * edge) * cover.clip(0, 1) * (1 - .86 * face) * (1 - .8 * steps), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) * (1 - lawn) - .03 * thin)
    glass = rd('lamps_mask')[..., 3] / 255.
    for i, (x, f) in enumerate(R.LAMPS):
        t = f - R.LAMP_H
        for p, d in (([(x - 10, t + 11.6), (x - 5, t + 5.2), (x - 3, t + 2.6), (x + 3, t + 2.6), (x + 5, t + 5.2), (x + 10, t + 11.6)], 1.8), ([(x - 5, f - 29.4), (x + 5, f - 29.4)], 1.4), ([(x - 4, f - 49), (x + 4, f - 49)], 1.2)): a, s = ledge(p, d, .5, 9720 + i); A = merge(A, a * .94 * (1 - glass), s)
    tr = rd('trunks_front')[..., 3] / 255.; A = A[0] * (1 - np.clip(1.15 * tr, 0, 1)), A[1]                      # stems stand before the lawn; snow stays on the upper sides of the boughs
    hold = np.clip(1.5 * np.clip(tr - .75 * np.roll(tr, 1, 0), 0, 1), 0, 1) * (1 - ndi.gaussian_filter(ndi.grey_opening(tr, (6, 6)), .5)) * ss(-.9, .5, noise((H, W), (2.2, 3), 9730)) * (Y < 745); return merge(A, .68 * hold, .97 * np.ones((H, W)))


TYPES = {'paving': ((0, 120, 255), .85), 'grass': ((60, 170, 60), .55), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near = rd('terrain_near')[..., 3] / 255.; lawn = rd('ground_summer')[..., 3] / 255.; lp = lamp_mask(rd); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; hedge = ob * (Y > 778)
    socle = om * np.maximum((Y > 777) * 1., poly([(992, 586), (1141, 586), (1141, 632), (992, 632)])); kerb = near * np.maximum(poly([(-4, 832), (907, 832), (907, 841.5), (-4, 841.5)]), poly([(1295, 802), (1610, 818), (1636, 822), (1636, 833.5), (1380, 834), (1295, 813)])); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', np.maximum(om, ob)), ('grass', hedge), ('stone', socle), ('paving', near), ('stone', kerb), ('grass', lawn), ('metal', lp)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/radom-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; lg = rd('lamps_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; up = ndi.maximum_filter(np.maximum(al, rd('trunks_front')[..., 3]), (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3] * (rd('trunks_front')[..., 3] == 0))      # snow on boughs in front of a window is not snow on the pane
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & g).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & lg).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((rd('windows_mask')[..., 3] > 250) | (rd('lamps_mask')[..., 3] > 250))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}))

#!/usr/bin/env python3
"""Krakow, Cloth Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front. The arcade is sheltered: no snow and no wetness inside. There are no plants and no water in the frame.
Ledges were measured on BASE and are then moved, column by column, onto the dark lead edge found within a few pixels.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_sukiennice_light import FOOT, openings, turrets
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(770., 1.7, 1100.)                             # puts the wall about 70 m away, so the front measures about 100 m, its real length
LONG = [[(142, 382), (772, 440)], [(157, 446), (780, 492)], [(155, 577), (792, 604)], [(1177, 481), (1572, 516)], [(1172, 529.5), (1240, 533), (1320, 537.5), (1400, 542.5), (1450, 546.5), (1500, 550.5), (1558, 556)], [(1558, 556), (1595, 551)], [(1595, 551), (1656, 558)], [(1177, 624), (1602, 646)], [(832, 385), (904, 389)], [(937, 392), (1097, 407)], [(1097, 415), (1152, 420)], [(832, 412), (907, 417)], [(832, 606), (912, 609)], [(1087, 617), (1177, 624)], [(912, 587), (1099, 600)]]
RAILS = [[(160, 542.5), (520, 562.5), (791, 576)], [(1177, 597), (1250, 600.5), (1320, 605), (1400, 610.5), (1450, 614), (1594, 625)], [(910, 551.5), (1095, 562)]]
CAPS = [[(88, 294), (135, 296)], [(86, 319), (137, 322)], [(80, 397), (167, 404)], [(83, 442), (157, 445)], [(82, 582), (155, 585)], [(152, 339), (181, 340)], [(270, 346), (316, 348)], [(406, 360), (449, 363)], [(559, 377), (601, 380)], [(680, 392), (717, 394)], [(775, 370), (822, 372)],
        [(906, 389), (937, 391)], [(1067, 406), (1102, 409)], [(887, 320), (939, 319)], [(1067, 342), (1102, 346)], [(1142, 415), (1178, 417)], [(1152, 445), (1179, 447)], [(1232, 450), (1259, 451)], [(1312, 459), (1341, 460)], [(1402, 470), (1429, 471)], [(1481, 479), (1512, 480)], [(1584, 461), (1619, 462)], [(1587, 476), (1621, 478)], [(1557, 526), (1652, 530)], [(1602, 646), (1654, 649)]]
SILLS = [[(222, 463), (290, 466)], [(357, 472), (419, 475)], [(516, 485), (574, 487)], [(652, 494), (706, 496)], [(849, 474), (911, 478)], [(1087, 496), (1138, 500)], [(832, 572), (912, 575)], [(1094, 585), (1136, 589)], [(1207, 545), (1241, 546)], [(1286, 551), (1319, 552)], [(1360, 558), (1391, 559)], [(1440, 564.5), (1471, 565.5)], [(1515, 570.5), (1546, 571.5)]]
SIDE = [[(17, 635), (82, 595)]]
PATHS = [([(0, 806), (420, 806), (836, 803), (1260, 800), (1672, 797)], 2.6), ([(930, 941), (985, 860), (1000, 820), (992, 799)], .8), ([(300, 941), (640, 850), (900, 815), (1150, 800)], .7)]      # along the arcade, to the middle gate, across the square


def snap(p, lu, reach=4):
    """Follow the lead edge: the darkest rows within reach of the measured line shift and tilt it."""
    x0, x1 = int(np.ceil(p[0][0])), int(p[-1][0]); xs = np.arange(x0, x1 + 1); y = np.interp(xs, *zip(*p)); d = np.arange(-reach, reach + .1, .5); f = ndi.gaussian_filter(lu, (.5, 2.5)); up = ndi.shift(f, (2, 0), order=1, mode='nearest')
    g = np.array([ndi.map_coordinates(f - .5 * up, [y + k, xs], order=1) for k in d]) + .9 * abs(d)[:, None]; k = d[g.argmin(0)]; t = np.linspace(-1, 1, len(xs)); w = np.ones(len(xs))
    for _ in range(8): q = np.polyfit(t, k, 1, w=w); w = 1 / np.sqrt(1 + ((k - np.polyval(q, t)) / .6) ** 2)               # ledges are straight: a robust line, not every wobble
    return list(zip(xs.astype(float), y + np.polyval(q, t).clip(-reach, reach)))


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one
    A = merge(A, np.clip(1.25 * ndi.gaussian_filter(rim(np.maximum.reduce([ob, om, of]), 2, 1) * ob * (Y < 725), .4), 0, 1) * .92, .93 * one); roof = ob * ss(20, 45, c[..., 0] - c[..., 1]) * (Y < 715) * (X < 30); A = merge(A, ndi.gaussian_filter(roof, .5) * .9, .90 + .03 * noise((H, W), 1.5, 1701))
    r = np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(om, of), 3, 1) * om, .4), 0, 1) * (Y < 632); A = merge(A, r * .95, .96 * one)
    # scrolls, urns and mouldings of the attic: sunlit tops under a darker edge hold a trace
    up = lu - ndi.shift(lu, (2, 0), order=1, mode='nearest'); A = merge(A, om * ss(16, 40, ndi.gaussian_filter(up, .5)) * .45 * (Y < np.interp(X, [90, 780, 781, 1174, 1177, 1600], [385, 440, 392, 420, 481, 518])), .93 * one)
    n = 0
    for group, t, u in ((LONG, 2.6, .9), (CAPS, 2.8, .8), (SILLS, 1.8, .6), (SIDE, 1.8, .6), (RAILS, 3.4, 1.1)):
        for p in group: n += 1; a, s = ledge(snap(p, lu, 1.5 if group is RAILS or p[0][0] > 1171 and 529 < p[0][1] < 572 else 4), t, u, 1710 + n); A = merge(A, a * np.maximum(ndi.grey_dilation(om, (5, 3)), 0) * (1 - glass) * .96, s)
    # copper roofs of the two corner turrets: a broken sheet on the slope, a cap on the dome, bare drum and ball
    t = turrets(c) * om; slope = t * np.where(X < 800, (Y > 509) * ss(543, 540, Y), (Y > 594) * ss(619, 616, Y)); dome = t * np.where(X < 800, (Y > 466) * ss(489, 478, Y), (Y > 567) * ss(584, 576, Y)); k = noise((H, W), (5, 3), 1790)
    A = merge(A, slope * np.clip(.93 + .05 * k, 0, .97), .92 + .02 * k + .10 * ss(-20, 20, np.where(X < 800, 107, 1626) - X) - .05); A = merge(A, dome * np.clip(.90 + .06 * k, 0, .95), .94 + .02 * k); lantern = t * np.where(X < 800, (Y > 489) & (Y < 508), (Y > 584) & (Y < 594)); A = A[0] * (1 - .9 * lantern), A[1]
    return A[0] * (1 - of) * (1 - np.maximum.reduce(openings())), A[1]


def front(rd):
    near = rd('terrain_near'); lu = near[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.5, 6)); depth = ss(772, 815, Y); rel = G.relief(1800, ((3.2, .055), (1.1, .035), (.42, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.75, 1., .8))]); prints = ss(-.2, 1., G.field(.5, 1803) + .5 * G.field(1.1, 1804)); thin = ss(.7, 2.1, G.field(4.5, 1805) + .7 * G.field(1.3, 1806))              # wind-blown spots where the setts show through
    joint = ss(-3, -16, hp) * depth; cover = .975 - walk * (.16 + .40 * prints) - thin * (.22 + .34 * joint) - .10 * joint
    shelter = ss(0, 7, Y - np.interp(X, *zip(*FOOT)) + 1.2 * noise((H, W), (1, 9), 1807)) ; side = (X < 160) | (X > 1600); cover = cover * np.where(side, 1, .35 + .65 * shelter)                                             # thinner under the arcade wall
    return merge(A, tn * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .0040 * np.clip(hp, -16, 8) - .03 * thin)


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'roof_sheet': ((90, 90, 110), .85), 'roof_tile': ((170, 60, 90), .70), 'gilding': ((230, 180, 40), .35)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3] / 255., np.maximum.reduce(openings()) * (1 - of)); red = ndi.gaussian_filter(c[..., 0] - c[..., 1], 1.2)
    b = om * ss(38, 50, red) * (Y > 440) * (Y < 646); b = ndi.binary_opening(ndi.binary_closing(b > .5, np.ones((5, 5))), np.ones((4, 4))); t = turrets(c) * om; ball = t * (((Y < 461) & (X < 800)) | ((Y < 566) & (X > 800)))
    M = dict(stone=al, brick=ndi.gaussian_filter(b * 1., .5), roof_tile=ob * ss(20, 45, c[..., 0] - c[..., 1]) * (Y < 715) * (X < 30), roof_sheet=t, gilding=ball, paving=of); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)

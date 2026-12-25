#!/usr/bin/env python3
"""Olsztyn castle SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, BASE main, snow_cover_back, trunks_front, BASE front, ground_winter, snow_cover_front. snow_cover_front also carries the snow on the boughs of the front trees.
The river and the weir carry no snow and no ice and have their own mask. The paving class marks only the puddles on the gravel path and the wet bridge deck.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_olsztyn_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_light import ROOFS, WALLTOP, WIN
from export_olsztyn_plants import turf
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(560., 2.2, 1400.); LEFT, WING, TOWER, LINK = ROOFS
sill = lambda x0, x1, y, t=1.8: ([(x0, y), (x1, y)], t, .5)
LEDGES = [([(319, 290), (430, 299), (630, 319.5)], 2.4, .8), ([(655, 553.5), (770, 555), (806, 558.5), (850, 566.5), (1000, 575), (1300, 589), (1500, 599.5), (1595, 605)], 3.8, 1.2),      # string course under the gable, coping of the river wall
          sill(389, 414, 362.5), sill(479, 503, 369.5), sill(388, 415, 442), sill(430, 459, 537), sill(543, 587, 545, 2.6), sill(562, 574, 374.5), sill(473, 484, 173.4, 1.3), sill(437, 445, 219, 1.2), sill(510, 521, 228, 1.3), sill(434.5, 446.5, 278, 1.4), sill(509, 521, 286, 1.4),
          *[sill(x0, x1, y, 1.4) for x0, x1, y in ((690, 703, 542.5), (762, 775, 547.4), (832, 845, 552), (900, 912.5, 555.5), (966, 978, 558.5), (1030, 1043, 562), (1093, 1105, 565.5), (1148, 1160, 568.5), (1163, 1174, 348.8), (1230, 1243, 346.3), (1167, 1179, 416.6), (1238, 1251, 506))]]
band = lambda dy: ([(1124, 377.5 + dy), (1135, 372 + dy), (1150, 367.5 + dy), (1180, 362.4 + dy), (1214, 360.4 + dy), (1245, 361.8 + dy), (1270, 366.5 + dy), (1291, 373.5 + dy)], 2.0, .4); LEDGES += [band(0), band(51)]
STEPS = [([(166 + 7.35 * i + (1 if i else 0), 654.6 + 7.0 * i), (212 + 7.0 * i, 654.2 + 7.0 * i)], 2.2, 1.6) for i in range(12)]
PATH = [([(-60, 800), (120, 772), (300, 742), (540, 727)], .85)]
PUDDLES = [(196, 772, 34, 3.4), (330, 746, 30, 2.4), (70, 797, 30, 3.6), (438, 734, 22, 1.8)]


def zones(rd):
    base = rd('base_reference'); c = base[..., :3]; front = rd('occlusion_front')[..., 3] / 255.; _, _, z = R.build(); water = z['river'] | z['upstream'] | z['weir']; tf = turf(front, c); bars = z['bars'] * (front > .5); dry = front * (1 - water) * (1 - bars)
    path = poly([(-2, 787), (60, 779), (150, 765), (236, 744), (244, 738), (296, 736), (360, 729), (430, 725.5), (536, 724), (536, 728), (470, 731), (400, 741), (300, 762), (200, 780), (110, 793), (0, 808), (-2, 808)]) * dry * (1 - tf); steps = poly([(165, 652), (212, 652), (294, 733), (246, 738)]) * dry
    stone = np.maximum(poly([(533, 721), (745, 721), (745, 816), (640, 816), (533, 734)]), poly([(1296, 721), (1500, 721), (1500, 735), (1392, 800), (1366, 816), (1296, 816)])) * dry * (1 - tf); deck = poly([(536, 716), (1000, 713), (1496, 717), (1496, 723), (1338, 722), (1000, 719.5), (680, 723), (536, 724)]) * dry
    beam = poly([(680, 722), (1340, 720), (1340, 742), (680, 746)]) * dry * (1 - tf) * (1 - deck); rest = np.clip(dry - np.maximum.reduce([tf, path, steps, stone, deck, beam]), 0, 1); return dict(front=front, water=water * 1., turf=tf, bars=bars, path=path, steps=steps, stone=stone, deck=deck, beam=beam, cobble=rest)


def boughs(t, seed):
    """Snow lying on the upper side of limbs and twigs, broken, none on upright trunks."""
    a = t[..., 3] / 255.; r = np.clip(a - np.roll(a, 2, 0), 0, 1); slope = ndi.gaussian_filter(r, .5); return np.clip(slope * 1.5, 0, 1) * a * ss(-.9, .4, noise((H, W), 2.6, seed)) * .92, np.full((H, W), .97)


def back(rd, z):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, ob = rd('occlusion_main')[..., 3] / 255., rd('occlusion_back')[..., 3] / 255.; glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; g = ndi.gaussian_filter
    hp = lu - g(lu, (3, 3)); lip = ndi.grey_dilation(om, (3, 1)); wind = noise((H, W), (9, 26), 9801); fine = noise((H, W), (1.2, 2.6), 9802); dark = ss(74, 56, g(lu, .9)); dark = ndi.grey_closing(dark, (3, 3))
    A = merge(A, boughs(rd('trunks_back'), 9811)[0] * (1 - np.maximum(om, z['front'])) * .85, .95 * one)
    snowy = lambda p, k: g(poly(p), .5) * om * (1 - dark) * np.clip(k - .20 * ss(-5, -20, hp) - .42 * ss(.9, 2.2, wind + .35 * fine), 0, 1)
    A = merge(A, snowy(LEFT, .95), .92 + .004 * np.clip(hp, -20, 10) + .02 * wind); A = merge(A, snowy(WING, .95), .93 + .004 * np.clip(hp, -20, 10) + .02 * wind); A = merge(A, snowy(LINK, .9), .93 * one)
    u = (X - 1206) / np.interp(Y, [185, 318, 340], [6, 88, 94]); cone = snowy(TOWER, .84) * ss(172, 188, Y); streak = noise((H, W), (14, 3.2), 9804); A = merge(A, cone * np.clip(1 - .55 * ss(.2, 1.7, streak), 0, 1), .97 - .16 * ss(-.2, 1., u) + .004 * np.clip(hp, -20, 10))
    r = rim(om, 4, 2) * (Y < 600); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * .94, .975 * one)
    for i, (p, t, w) in enumerate(LEDGES): a, s = ledge(p, t, w, 9820 + i); A = merge(A, a * lip * .95, s)
    ball = np.clip(1 - np.hypot((X - 1201.8) / 4.2, (Y - 167.4) / 2.2), 0, 1) ** .5 * om; A = merge(A, ball * .9, one * .97)
    far = ob * np.clip(.93 - .5 * ss(100, 62, g(lu, .7)) * (Y > 662), 0, 1); A = merge(A, far, .93 + .02 * wind); return A[0] * (1 - glass) * (1 - (z['front'] >= 1)), A[1]


def front(rd, z):
    base = rd('base_reference'); lu = base[..., :3] @ L; g = ndi.gaussian_filter; one = np.ones((H, W)); hp = lu - g(lu, (1.8, 3)); wide = lu - g(lu, 7); rel = G.relief(9900, ((3.0, .055), (1.2, .035), (.45, .02))); drift = noise((H, W), (7, 26), 9905); depth = ss(690, 860, Y)
    tb = rd('trunks_front'); b = boughs(tb, 9812); A = merge((np.zeros((H, W)), one), b[0] * (1 - z['front']), b[1])
    walk = np.maximum.reduce([G.track(p, h) for p, h in PATH]) * z['path']; prints = ss(-.2, 1.2, noise((H, W), (1.6, 3.4), 9903))
    blades = ss(6, 22, abs(hp)) * ss(.2, 1.4, noise((H, W), (1.6, 1.3), 9907) + .5 * drift); lump = g(wide, 1.4)
    A = merge(A, z['turf'] * np.clip(.985 - (.16 + .34 * depth) * blades - .22 * ss(1.2, 2.4, drift), 0, 1), .945 + .07 * rel * ss(620, 700, Y) + .0045 * np.clip(lump, -26, 16) + .015 * drift)
    A = merge(A, z['path'] * (.96 - .10 * prints - .22 * walk * prints), .90 - .07 * prints * walk + .02 * drift)
    A = merge(A, z['deck'] * (.93 - .22 * prints), .93 * one); A = merge(A, z['steps'] * .22, .82 * one)
    for i, (p, t, w) in enumerate(STEPS): a, s = ledge(p, t, w, 9930 + i); A = merge(A, a * z['steps'] * .93, s)
    # boulders of the bank: a cap on the upper, light side of each stone; dry reed between them keeps some straw colour
    c = base[..., :3]; reed = ss(20, 34, g(c[..., 0] - c[..., 2], 1.2)); top = g(lu, .9) - g(np.roll(lu, -5, 0), 1.6); k = z['cobble'] * (Y > 725) * (1 - z['beam'])
    A = merge(A, k * np.clip(ss(-4, 16, top) * (1 - .45 * reed) + .35 * reed * ss(2, 12, hp), 0, 1) * .95, .96 * one)
    A = merge(A, z['cobble'] * (Y <= 725) * .9, .92 * one)
    # railing: top rail and lower rail, abutment and pier heads
    rail = rim(z['bars'] * (Y < np.interp(X, [536, 1050, 1498], [692, 684, 688])), 3, 1); A = merge(A, np.clip(1.5 * g(rail, .5), 0, 1) * ndi.grey_dilation(z['bars'], (3, 1)) * .85, .97 * one); x = X[0]
    a, s = ledge([(538, 685.8), (680, 683), (900, 679.2), (1050, 678), (1200, 678.4), (1496, 681)], 2.0, .5, 9951); A = merge(A, a * .95, s)
    for i, (p, t, w) in enumerate([([(534, 724.5), (680, 722.5)], 2., .8), ([(680, 721.5), (1000, 717.5), (1338, 720)], 1.8, .7), ([(1338, 720.5), (1500, 721)], 2., .8), ([(705, 771.5), (741, 772.5)], 2.2, .9), ([(1290, 769), (1326, 770)], 2.2, .9), ([(640, 800.5), (678, 804.5)], 1.8, .7), ([(1342, 803.5), (1368, 800)], 1.8, .7)]): a, s = ledge(p, t, w, 9960 + i); A = merge(A, a * .94, s)
    keep = np.where(z['front'] > .5, 1, np.maximum(A[0] * 0 + (Y < 716), 0)); return A[0] * (1 - z['water']) * keep, A[1]


TYPES = {'brick': ((205, 95, 60), .55), 'plaster': ((220, 205, 150), .50), 'roof_tile': ((170, 60, 40), .80), 'stone': ((90, 160, 220), .60), 'metal': ((90, 90, 110), .85), 'gravel': ((200, 180, 140), .70), 'turf': ((60, 170, 60), .45), 'paving': ((0, 120, 255), .95)}


def wet(rd, z):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; om, ob = rd('occlusion_main')[..., 3] / 255., rd('occlusion_back')[..., 3] / 255.; glass = np.maximum.reduce([poly(p) for _, _, p in WIN]); roof = np.maximum.reduce([poly(p) for p in ROOFS]) * om
    plinth = om * np.maximum(poly([(296, 628), (656, 641), (656, 712), (296, 712), (240, 668)]), poly([(656, 655), (760, 664), (900, 678), (1500, 684), (1600, 690), (1600, 712), (656, 712)])); pale = om * (ss(150, 175, ndi.gaussian_filter(lu, 1.2)) > .5) * (Y < 330) * (X < 640)
    pud = np.zeros((H, W))
    for i, (x, y, a, b) in enumerate(PUDDLES): e = np.hypot((X - x) / a, (Y - (y - .13 * (X - x))) / b) + .16 * noise((H, W), (1.4, 9), 9970 + i); pud = np.maximum(pud, ss(1.02, .92, e))
    pud = np.maximum((pud * z['path'] > .5) * 1., 0); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('brick', om), ('plaster', pale * 1.), ('stone', plinth), ('roof_tile', roof), ('turf', ob), ('stone', np.maximum(z['cobble'], z['stone'])), ('turf', z['turf']), ('gravel', z['path']), ('stone', np.maximum(z['steps'], z['deck'])), ('metal', np.maximum(z['bars'], z['beam'])), ('paving', pud)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass) * (1 - z['water']); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/olsztyn-zamek')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    z = zones(rd); sb, sf = paint(back(rd, z)), paint(front(rd, z)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, z); save(w, o / 'wetness_mask.png'); wm = z['water']; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    g = rd('windows_mask')[..., 3]; al = rd('base_reference')[..., 3]; S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (g > 127) & (rd('trunks_front')[..., 3] < 25)).sum()), 'snow_on_water_px': int(((S > 0) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}, 'weir_bbox_xyxy': list(Image.fromarray((R.build()[2]['weir'] * 255).astype(np.uint8)).getbbox())}; (o / 'surface.tmp').write_text(json.dumps(rep)); print(json.dumps(rep))

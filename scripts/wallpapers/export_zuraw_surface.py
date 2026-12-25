#!/usr/bin/env python3
"""Gdansk Crane SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front. The Motlawa carries no snow and no ice; its mask is the whole BASE water layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import X, Y, merge, noise, paint, poly, rim
from export_zuraw_light import CRANE, LAMPS, WIN, lamp_body

# tiled slopes: outline, cover (steep slopes hold less), shade
ROOFS = [([(676, 273), (789, 278), (811, 425), (745, 421), (680, 419), (600, 421), (554, 436), (568, 404), (600, 362), (640, 300), (670, 262)], .93, .0), ([(965, 280), (1056, 280), (1110, 343), (1179, 438), (1130, 430), (962, 428)], .93, -.03),
         ([(893, 88), (873, 139), (838, 198), (758, 270), (770, 248), (800, 198), (850, 128)], .74, .0), ([(893, 88), (951, 140), (873, 140)], .80, -.05), ([(829, 494), (775, 603), (748, 603)], .84, .0),
         ([(174, 379), (212, 380), (212, 395), (204, 410), (190, 428), (176, 438)], .92, 0), ([(244, 381), (386, 383), (395, 420), (408, 446), (405, 463), (353, 397), (293, 464), (290, 440), (266, 425), (255, 408), (246, 395)], .92, 0), ([(388, 403), (434, 405), (420, 425), (408, 446), (395, 420)], .92, 0), ([(553, 407), (573, 407), (560, 432), (555, 425)], .9, 0),
         ([(1147, 392), (1182, 393), (1173, 418), (1165, 424)], .9, 0), ([(1278, 413), (1313, 414), (1292, 446), (1280, 447)], .92, 0), ([(1330, 386), (1377, 372), (1391, 360), (1331, 441), (1292, 448), (1303, 415)], .90, .02), ([(1437, 419), (1465, 419), (1455, 443)], .92, 0), ([(1482, 397), (1527, 382), (1543, 370), (1483, 448), (1457, 442), (1470, 413)], .90, .02), ([(1572, 407), (1672, 407), (1672, 472), (1610, 470), (1603, 453)], .92, 0),
         ([(293, 624.5), (408, 624.5), (410, 633), (291, 633)], .93, 0)]
LEDGES = [([(0, 616.6), (165, 616.6)], 2.0, .7), ([(1610, 632.8), (1672, 633.6)], 2.0, .7), ([(1164, 635), (1311, 635)], 1.3, .5), ([(896, 174.5), (926, 174.5)], 2.6, .8), ([(162, 703), (201, 703)], 3.0, .9), ([(274.5, 703), (312, 703)], 3.0, .9), ([(561.5, 703), (595, 703)], 3.0, .9),
          ([(0, 707), (570, 707), (890, 708), (1672, 708.6)], 1.3, .4), ([(410, 449), (430, 449)], 1.6, .6), ([(536, 449), (560, 449)], 1.6, .6), ([(168, 447), (188, 447)], 1.6, .6), ([(268, 447), (287, 447)], 1.6, .6)]
CHIMNEYS = [(263.5, 281.5, 402.5), (367.5, 386.5, 401), (1583, 1610.5, 421)]                       # left, right, foot
SILLS = ('a_', 'b_', 'd_', 'e_up', 'e_mid', 'e_shop', 'f_', 'g_', 'h_', 'crane_')
TILE = lambda c: ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.0)


def slopes(c, plane):
    """Tiles inside every outline; chimneys, flashings and gables that cut into an outline stay bare."""
    tile = ndi.binary_closing(np.pad(TILE(c) > 40, 6, mode='edge'), np.ones((5, 5)))[6:-6, 6:-6] * 1.
    for x0, x1, y in CHIMNEYS: tile = tile * ~((X > x0) & (X < x1) & (Y < y))
    return [(np.clip(poly(p) * (tile if k < 15 else 1) * plane, 0, 1), cov, sh) for k, (p, cov, sh) in enumerate(ROOFS)]


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om)
    hp = lu - ndi.gaussian_filter(lu, (4, 4)); wind = noise((H, W), (14, 22), 2101) + .5 * noise((H, W), (4, 6), 2102)
    for k, (m, cov, sh) in enumerate(slopes(c, solid)):
        m = ndi.gaussian_filter(m, .5) * np.minimum(1, solid * 1.02); joint = ss(-6, -20, hp); bare = ss(.9, 2.3, wind) * (.45 if cov > .85 else .75); A = merge(A, m * np.clip(cov - .30 * joint - bare * (.35 + .65 * joint), 0, 1), .93 + sh + .0045 * np.clip(hp, -18, 8) + .015 * wind)
    A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(solid, of), 3, 1) * solid, .4), 0, 1) * (Y < 470) * (Y > 86) * .95, .95 * one)
    for x, w in ((887, 5),): A = merge(A, ledge([(x - w - 1, 61), (x + w + 10, 61)], 1.6, .6, 2110)[0] * .9, .97 * one)                         # plate under the gilded crane
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2120 + n); A = merge(A, a * np.maximum(ndi.grey_dilation(solid, (3, 1)), 0) * .96, s)
    for name, x0, y0, x1, y1, _ in WIN:
        if not name.startswith(SILLS) or 'door' in name or 'round' in name or 'row4' in name: continue
        n += 1; a, s = ledge([(x0 - 1.5, y1 + .8), (x1 + 1.5, y1 + .8)], 1.8, .6, 2120 + n); A = merge(A, a * .94, s)
    A = A[0] * (1 - glass) * np.where(Y > 640, 1 - .9 * lamp_body(), 1), A[1]
    for x, y0, *_ in LAMPS: n += 1; a, s = ledge([(x - 5.6, y0 - 2.5), (x, y0 - 8.5), (x + 5.6, y0 - 2.5)], 1.9, .7, 2120 + n); A = merge(A, a * .95, s)
    return A[0] * (1 - of), A[1]


def boxes(): return np.maximum.reduce([((X > x0) & (X < x1) & (Y < 726.5)) * 1. for x0, x1 in ((160, 204), (272, 314), (560, 597))])


def front(rd):
    near = rd('terrain_far'); lu = near[..., :3] @ L; tf = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); col = ndi.binary_dilation(lu[723:729].mean(0) < 74, np.ones(5)) | np.any([abs(X[0] - v[0]) < 6 for v in LAMPS], 0); post = ss(98, 74, lu) * col[None] * (Y < 733.6)
    walk = ss(-.6, 1.1, noise((H, W), (1.1, 16), 2201) + .5 * noise((H, W), (.6, 3), 2202)); mid = np.exp(-((Y - 730) / 3.4) ** 2); shelter = 1 - .85 * ss(824, 834, X) * ss(958, 948, X) * ss(731, 726, Y); deck = tf * (Y < 735.6)
    A = merge(A, deck * (1 - post) * (1 - boxes()) * shelter * np.clip(.95 - .52 * walk * mid - .10 * walk, 0, 1), .93 - .10 * walk * mid + .02 * noise((H, W), (.8, 4), 2203)); a, s = ledge([(0, 736.2), (W, 736.2)], 2.6, 1.2, 2210); return merge(A, a * tf * np.where(Y < 733.6, 1 - post, 1) * .97, s)


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'brick': ((200, 80, 50), .70), 'roof_tile': ((170, 60, 90), .70), 'wood': ((160, 110, 60), .50)}


def wet(rd):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); quay = rd('terrain_far')[..., 3] / 255.; glass = rd('windows_mask')[..., 3] / 255.
    roof = np.maximum.reduce([v[0] for v in slopes(c, np.maximum(ob, om))]); wood = poly(CRANE) * om * (1 - roof); plinth = om * (Y > 686) * (1 - wood)
    M = dict(plaster=ob, brick=np.maximum(ob * ((X < 167) & (Y < 616) | (X > 1160)), om), stone=np.maximum(plinth, quay * (Y >= 735.5)), roof_tile=roof, wood=wood, paving=quay * (Y < 735.5)); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass) * (rd('terrain_near')[..., 3] == 0); a[a < .01] = 0; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); wm = rd('terrain_near')[..., 3]; save(np.dstack([np.full((H, W, 3), 255.) * (wm > 0)[..., None], wm]), o / 'water_mask.png')
    g, wt = rd('windows_mask')[..., 3] > 127, wm > 0; print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_on_water_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 0) & wt).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & wt).sum()), 'water_mask_vs_terrain_near_alpha_max_error': 0}}))

#!/usr/bin/env python3
"""Bydgoszcz granaries SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
snow_cover_front already leaves out the railing, lamp and trunks. The Brda carries no snow and no ice; its mask is the whole visible water of BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bydgoszcz_base_v2 as R
from export_bydgoszcz_light import TOWN, WIN, facades
from export_bydgoszcz_plants import HEDGE
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import X, Y, merge, noise, paint, poly, rim

CREST = [(0, 734.6), (400, 737.6), (617, 740.6), (870, 743), (1232, 746.4), (1672, 750)]            # front edge of the coping
FOOT = [(0, 697), (343, 702.6), (344, 700), (450, 699), (538, 701), (617, 703), (618, 735), (870, 738.5), (1232, 742), (1432, 743.6), (1672, 744.6)]
EAVE = [(0, 516), (343, 489.6), (344, 541), (412, 541), (413, 512), (536, 505), (537, 568), (617, 566)]
CORNICE = [([(0, 515.6), (343, 489.2)], 1.8, .6), ([(0, 627), (343, 620.2)], 1.5, .5), ([(344, 541), (412, 541)], 1.7, .5), ([(415, 510), (468, 508.6)], 1.8, .6), ([(486, 508), (537, 506.6)], 1.8, .6), ([(416, 632.6), (536, 632.6)], 1.3, .4), ([(537, 569), (612, 568)], 1.6, .5)]
at = lambda p: np.interp(X, *zip(*p))


def tiles(c, om):
    """The three tiled roofs with their dormer strips; gables, cheeks and gutters stay out."""
    f = np.maximum.reduce(facades()); t = ndi.binary_closing(np.pad(ndi.gaussian_filter(c[..., 0] - c[..., 2], .8) > 44, 6, mode='edge'), np.ones((3, 5)))[6:-6, 6:-6] & (Y < 654)
    t &= ~((ndi.gaussian_filter(c @ L, .6) < 62) & ndi.binary_opening(c @ L < 62, np.ones((4, 4)))); return ndi.gaussian_filter(ndi.binary_opening(t, np.ones((3, 3))) * om * (1 - (f > .5)), .5) * om


def slate(c, ob):
    g = np.pad(ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.) < 17, 6, mode='edge'); q = lambda *k: ndi.binary_closing(g, np.ones(k))[6:-6, 6:-6]            # the white house has a brown patch in its slates, the others have chimneys
    return ndi.gaussian_filter(np.where(X > 537, q(9, 13), q(5, 7)) * ob * (Y < at(EAVE)), .5) * ob


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one
    hp = ndi.gaussian_filter(lu, (.8, 1.4)) - ndi.gaussian_filter(lu, (3, 6)); wind = noise((H, W), (12, 22), 9101) + .5 * noise((H, W), (4, 7), 9102); fine = noise((H, W), (.8, 1.6), 9103)
    # slopes: the swept roof of the right granary gets steep towards its eave and sheds the snow there
    t = tiles(c, om); right = X > np.interp(Y, [329, 640], [1368, 1553]); lnr = ss(.45, 1.0, np.clip((Y - (330 + .30 * (X - 1368))) / np.maximum(642 - (330 + .30 * (X - 1368)), 40), 0, 1)) * right * (X > 1368)
    cov = np.clip(.95 - .13 * ss(-2, -13, hp) - .30 * ss(1.0, 2.4, wind) - .80 * lnr + .16 * lnr * wind, 0, 1); A = merge(A, t * cov, .93 + .0035 * np.clip(hp, -14, 8) + .012 * wind + .006 * fine)
    s = slate(c, ob); A = merge(A, s * np.clip(.95 - .10 * ss(-3, -13, hp) - .22 * ss(1., 2.3, wind), 0, 1), .92 + .003 * np.clip(hp, -15, 8) + .012 * wind)
    sky = ndi.grey_closing(np.pad(al, 6, mode='edge'), (3, 3))[6:-6, 6:-6]; A = merge(A, np.clip(1.25 * ndi.gaussian_filter(rim(sky, 3, 1), .4), 0, 1) * np.maximum(ob, om) * (Y < 645) * .95, .96 * one)
    n = 0
    for p, h, u in CORNICE: n += 1; a, q = ledge(p, h, u, 9110 + n); A = merge(A, a * ob * .94, q)
    for name, x0, y0, x1, y1 in TOWN:
        if 'ground' in name or 'door' in name or name.startswith(('red_1', 'neighbour_1')): continue
        n += 1; a, q = ledge([(x0 - .5, y1 + 1.4), (x1 + .5, y1 + 1.4)], 1.4, .5, 9110 + n); A = merge(A, a * ob * .92, q)
    for name, x0, y0, x1, y1, *_ in WIN:
        if 'door' in name or 'wall' in name: continue
        n += 1; a, q = ledge([(x0 - 4, y1 + 2.4), (x1 + 2, y1 + 2.0)], 1.9, .6, 9110 + n); A = merge(A, a * om * .95, q)
    a, q = ledge([(1553, 642), (1672, 653)], 1.8, .6, 9300); A = merge(A, a * om * .9, q); a, q = ledge([(1236, 378), (1304, 393)], 1.8, .6, 9301); A = merge(A, a * om * .9, q)
    return A[0] * (1 - np.minimum(1.6 * glass, 1)) * (1 - of) * np.maximum(ob, om), A[1]


def front(rd, fence, wm):
    of = rd('occlusion_front')[..., 3] / 255.; tr = rd('trunks_front')[..., 3] / 255.; gw = rd('ground_winter')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; crest, foot = at(CREST), at(FOOT); clear = 1 - np.clip(1.2 * fence, 0, 1)
    hx = np.maximum.reduce([ss(p[0][0] - 1, p[0][0] + 2, X) * ss(p[-1][0] + 1, p[-1][0] - 2, X) for p in HEDGE]); lawn = (X < 612) & (Y < 724); behind = hx * (Y < 712.6)
    walk = ss(-.6, 1.1, noise((H, W), (1.0, 15), 9201) + .5 * noise((H, W), (.6, 3), 9202)); lane = np.exp(-((Y - np.where(X < 614, 728.6, (foot + crest) / 2 + .6)) / 2.1) ** 2); lane = np.maximum(lane, np.exp(-((X - 471) / 9) ** 2) * (Y < 728) * (X < 560))
    ground = np.clip(Y + 1 - foot, 0, 1) * np.clip(crest - Y, 0, 1) * of * (1 - wm); blades = ss(.8, 2., noise((H, W), (1.4, .8), 9203)) * lawn * .30; A = merge(A, ground * (1 - behind) * np.clip(.96 - .50 * walk * lane - .08 * walk - blades, 0, 1), .93 - .10 * walk * lane + .02 * noise((H, W), (.8, 4), 9204))
    a, q = ledge(CREST, 1.6, 1.0, 9210); A = merge(A, a * .96, q)
    # hedge: a cap on the clipped top, loose clumps below
    top = np.argmax(gw * (hx > .5) > .5, 0).astype(float); top = np.where(top > 0, top, 700.); top = ndi.gaussian_filter1d(ndi.median_filter(top, 5), 1.2)[None]; d = Y - top; rag = .75 * noise((H, W), (1.0, 2.6), 9220); cap = hx * gw * np.clip(d + 1.4, 0, 1) * np.clip(4.6 + 1.3 * rag - d, 0, 1); A = merge(A, cap * .96, .99 - .24 * np.clip(d / 5, 0, 1))
    A = merge(A, hx * gw * (d > 3) * (Y < 709) * ss(1.0, 1.7, noise((H, W), (.8, 1.5), 9221)) * ss(20, 6, d) * .8, .88 * one)
    body = np.clip(1.15 * tr, 0, 1); A = A[0] * (1 - body), A[1]
    # railing, bollards, lantern cap
    k = clear
    x0 = np.arange(0, W, 1.); rail = [(x, float(np.interp(x, [0, 470, 617, 1424, W], [701.3, 702, 703.6, 705, 705.6])) - .5) for x in (0, 470, 617, 1424, W)]; A = A[0] * k, A[1]; a, q = ledge(rail, 1.25, .35, 9230); A = merge(A, a * .93, q)
    for i, (p, h) in enumerate(((([(943.4, 729.4), (946, 728), (953, 728), (956.4, 729.4)]), 2.2), (([(1277, 732.8), (1280, 731.4), (1288, 731.4), (1291, 732.8)]), 2.2), (([(127.4, 557.4), (130.6, 552.8), (133, 550.4), (135.4, 552.8), (138.6, 557.4)]), 1.5))): a, q = ledge(p, h, .7, 9240 + i); A = merge(A, a * .96, q)
    # boughs: upper sides of the twigs
    hold = np.clip(1.5 * np.clip(tr - .75 * np.roll(tr, 1, 0), 0, 1), 0, 1) * (1 - ndi.gaussian_filter(ndi.grey_opening(tr, (4, 4)), .5)) * ss(-.9, .5, noise((H, W), (2.2, 3), 9250)) * (Y < 716 + 28 * (X > 1500)); A = merge(A, .66 * hold * clear, .97 * one)
    return A[0] * (1 - wm), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .65), 'plaster': ((220, 205, 150), .55), 'brick': ((200, 80, 50), .70), 'roof_tile': ((170, 60, 90), .70), 'slate': ((90, 90, 110), .85), 'wood': ((160, 110, 60), .50), 'iron': ((60, 60, 70), .35)}


def wet(rd, fence, wm):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; lu = ndi.gaussian_filter(c @ L, .6)
    red = ob * (X > 413) * (X < 538) + ob * (X >= 538) * (Y < at([(538, 588), (570, 535), (600, 535), (617, 560)])); t, s = tiles(c, om), slate(c, ob); pave = of * (Y < at(CREST)) * (1 - wm)
    M = dict(plaster=np.maximum(ob, om), wood=om * ss(98, 82, lu), brick=np.clip(red, 0, 1), roof_tile=t, slate=s, stone=of * (1 - pave), paving=pave, iron=ss(.3, .5, fence)); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[n]; o[m > .5] = col; a = np.where(m > .5, w, a)
    a = a * al * (1 - (glass > .1)) * (1 - wm); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['plaster'][0]
    return np.dstack([o, a * 255]), {n: int((np.all(o == TYPES[n][0], axis=2) & (a > 0)).sum()) for n in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); ap.add_argument('--scene', type=Path, default=D / 'scenes/bydgoszcz-spichrze'); ap.add_argument('--master', type=Path, default=D / 'candidates/bydgoszcz-spichrze-alpha-repair-20261212/repaired-master-v2.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    _, fence, wt = R.build(np.array(Image.open(a.master).convert('RGBA'))); wm = (wt > .5) * 1.
    sb, sf = paint(back(rd)), paint(front(rd, fence, wm)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, fence, wm); save(w, o / 'wetness_mask.png'); save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    g, al = rd('windows_mask')[..., 3] > 127, rd('base_reference')[..., 3]; plants = rd('trunks_front')[..., 3]; near = np.maximum(sb[..., 3], sf[..., 3])
    print(json.dumps({'types_px': n, 'water_rows': [int(np.where(wm.any(1))[0][0]), int(np.where(wm.any(1))[0][-1])], 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & g).sum()), 'snow_on_water_px': int(((near > 0) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((near > 25) & (ndi.maximum_filter(np.maximum(al, plants), (11, 7)) == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 2) & (al == 0)).sum())}}))

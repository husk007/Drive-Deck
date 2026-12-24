#!/usr/bin/env python3
"""Bielsko-Biala, town hall BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

After photos of the hall published by slaskie.travel, visiton.pl and whitemad.pl (looked at only):
1. Second-floor windows with relief panels over the pedimented storey on every wing, corner pavilion and the tower base; the frieze is gone.
2. Central part with five equal arched bays, five round windows and giant pilasters; the invented inscription is gone.
3. Flat cornice with a parapet, obelisks and an aedicule with a statue in a niche instead of the wide curved pediment; roof closed behind it.
4. Rusticated piers under the balcony instead of columns, arched windows instead of blind niches, light doors.
5. Whiter plaster, olive-grey stone, dark lower helm and gallery of the tower; a vane instead of a cross, which also gives 50 px of clearance.
6. Shrubs taken out of BASE (they come back in ground_<season>); three lantern posts; far row of a hedge and a house. True alpha, spill removed.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, STAT_L, cut, lum, matte, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/bielsko-biala-ratusz-local-intake-3da1c4292a7f0518/master.png'
STATUE = REPO / 'assets/wallpapers/candidates/bialystok-palac-branickich-local-intake-bb5c599a3584ba3d/master.png'
HOUSE, HEDGE = REPO / 'assets/wallpapers/scenes/opole-ratusz/terrain_far.png', REPO / 'assets/wallpapers/scenes/mszczonow-kosciol/terrain_far.png'
ln = lambda p: np.interp(X, *zip(*p))
# facets of the upper storeys: dentil foot, foot of the old architrave, sill, first-floor panes (left, right), row of their top
FACETS = {
    'left_front': dict(x=(479, 778), top=[(475, 491), (780, 511)], start=[(475, 519), (780, 538)], sill=[(475, 655.5), (780, 668)], win=[(515, 549.5), (611, 644.5), (724.5, 755)], wt=[(515, 580.5), (755, 596)], pad=(5, 6), row=42, panels=[(492.5, 14), (572, 15), (590, 0), (668, 14), (706.5, 12), (770, 0)]),
    'right_wing': dict(x=(1166, 1304), top=[(1165, 550), (1310, 564)], start=[(1165, 582), (1310, 592)], sill=[(1165, 691.5), (1310, 696)], win=[(1164, 1175), (1212.5, 1232.5), (1269.5, 1288.5)], wt=[(1165, 627), (1290, 636.5)], pad=(4, 6), row=35, panels=[(1194, 11), (1251.5, 11)]),
    'tower_base': dict(x=(1357, 1417), top=[(1357, 559.5), (1430, 565)], start=[(1357, 585), (1430, 588)], sill=[(1357, 696.5), (1430, 699)], win=[(1376, 1394.5)], wt=[(1376, 637), (1395, 638)], pad=(4, 6), row=35, panels=[(1365.5, 9), (1407.5, 9)]),
    'pavilion_side': dict(x=(340, 440), top=[(340, 544.5), (441, 490.5)], start=[(340, 562), (441, 521)], sill=[(340, 683.5), (398, 664.5), (441, 660)], win=[(362.5, 371.5), (407.5, 416)], wt=[(362.5, 608), (416, 588)], pad=(8, 3), row=40, panels=[(388.5, 7), (430, 7)]),
    'side': dict(x=(66, 329), top=[(66, 671), (135, 636), (187, 611), (329, 545)], start=[(66, 682), (117, 658), (152, 648), (206, 623), (262, 599), (329, 569)], sill=[(66, 757), (125, 742), (140, 740), (329, 690)], win=[(73.7, 77.5), (85.7, 90), (101, 104.5), (119, 122), (154, 157), (175, 177.5), (209, 212), (236, 239.5), (266, 270.5), (299, 302.5)], wt=[(74, 711), (120, 695), (156, 685), (210, 665), (238, 654), (268, 645), (300, 635)], pad=(5, 1.5), row=30, panels=[(224, 4), (254, 5), (285, 5), (318, 5)])}
STRETCH = [((440, 479), [(441, 486), (450, 481.5), (477, 491)], [(441, 519), (450, 516), (477, 519)], [(441, 655), (477, 655)]), ((1311, 1357), [(1311, 562), (1340, 556.5), (1357, 559.5)], [(1311, 590), (1340, 586), (1357, 586)], [(1311, 694), (1357, 694)]), ((1417, 1434), [(1417, 564), (1434, 566)], [(1417, 588), (1434, 589)], [(1417, 696), (1434, 696)]),
           ((329, 340), [(329, 549), (340, 544)], [(329, 575), (340, 570)], [(329, 686), (340, 683)]), ((133, 142), [(133, 637), (142, 632)], [(133, 656), (142, 652)], [(133, 738), (142, 736)]), ((178, 191), [(178, 615), (191, 609)], [(178, 634), (191, 630)], [(178, 726), (191, 722)])]
YT = lambda x: 475.5 + (x - 830) * .0928                                # top of the flat cornice of the central part
AX, BODY = 983, 51                                                      # axis and half width of the aedicule
LAMPS, LAMP_H = [(262, 908), (1200, 902), (1607, 896)], 158
BED_L, BED_R = (345, 836), (1172, 1575)
BEDTOP = ([0, 344, 345, 361, 362, 414, 415, 449, 450, 809, 810, 836], [999, 999, 875, 875, 879, 879, 875, 875, 879, 875, 871, 871]), ([1172, 1221, 1222, 1247, 1248, 1559, 1560, 1575], [869.5, 869.5, 865.5, 865.5, 869, 865.5, 862, 862])
FOOT = ([0, 60, 61, 325, 344, 345, 836, 837, 850, 1160, 1171, 1172, 1575, 1576, 1671], [878.5, 878.5, 877.5, 885, 885, 877, 873, 885.5, 885.5, 882, 880, 868, 863.5, 871.5, 871])
EXTRA = {}


def remap(c, xs, ys): return np.dstack([ndi.map_coordinates(c[..., i], [ys - .5, xs - .5], order=1, mode='nearest') for i in range(3)])


def relief(c, n):
    """Arabesque of the old frieze turned upright, as light and shade."""
    x0, x1, y0, y1 = [(508, 556, 497, 511), (608, 652, 505, 519), (722, 764, 515, 529)][n % 3]; g = lum(c)[y0:y1, x0:x1, 0]; g = g - ndi.gaussian_filter(g, 9); return cv2.rotate(g.astype(np.float32), cv2.ROTATE_90_CLOCKWISE)


def storeys(c0):
    """The pedimented storey is moved down inside each facet, a storey of smaller windows is set above it."""
    c = c0.copy(); xs, ys = X + .5, Y + .5; frames = np.zeros((H, W), np.float32)
    for (a, b), t, s, e in STRETCH: t, s, e = ln(t), ln(s), ln(e); k = np.clip((ys - t) / (e - t), 0, 1); v = remap(c0, xs, s + k * (e - s)); z = (X >= a) & (X < b) & (ys > t) & (ys < e); c[z] = v[z]
    for n, (key, f) in enumerate(FACETS.items()):
        a, b = f['x']; t, s, e, wt = ln(f['top']), ln(f['start']), ln(f['sill']), ln(f['wt']); far = key == 'side'; h = e - t; d = t + .345 * h; z = (X >= a) & (X < b)
        k = np.clip((ys - d) / (e - d), 0, 1); low = remap(c0, xs, s + k * (e - s)); sel = z & (ys >= d) & (ys < e); c[sel] = low[sel]
        tone = np.median(c0[(X > a) & (X < b) & (Y > s + 4) & (Y < e - 6) & (lum(c0)[..., 0] > np.percentile(lum(c0)[(X > a) & (X < b) & (Y > s + 4) & (Y < e - 6)], 62))], 0); wall = tone * (1 + .012 * noise(9, 700 + n) + .010 * noise(1.1, 710 + n))[..., None]
        p = (ys - t) / (d - t); rowh = .25; j = np.abs((p / rowh + .5) % 1 - .5) * rowh * (d - t); wall = wall * (1 - .07 * np.clip(1.1 - j, 0, 1))[..., None]; sel = z & (ys >= t) & (ys < d); c[sel] = wall[sel]
        stone = np.array([188, 164, 126.]) * (tone.mean() / 208) ** 1.0; hw = f['row'] * (1 if not far else (e - t) / (690 - 545.)); top = t + .085 * (d - t); bot = d - 5.5 * (1 if not far else .7); q = (d - t) / 52.
        for xl, xr in f['win']:
            pl, pr = f['pad']; m = (X + .5 > xl - pl - 1.5 * q) & (X + .5 < xr + pr + 1.2 * q) & z & (ys > top - 1.5 * q) & (ys < bot + 1.6 * q); c[m] = (stone * (1 + .03 * noise(1.2, 720)[..., None]))[m]; inner = (X + .5 > xl - pl + 1) & (X + .5 < xr + pr - 1.5) & z & (ys > top + 1.5 * q) & (ys < bot - .8 * q)
            span = bot - top - 2.3 * q; r = (ys - top - 1.5 * q); to, tn = .33 * (e - wt), .33 * span; src = np.where(r < 4.5 * q, wt - 4 * q + r, np.where(r < span - 3.5 * q, wt + to - tn + r - 2 * q, e - 1.0 - (span - r))); v = remap(c0, xs, src); keep = inner & (X + .5 > xl - pl * .9); c[keep] = v[keep]
            hd = m & (ys < top); c[hd] = np.minimum(c[hd] * 1.10, 250); sl = (X + .5 > xl - pl - 3 * q) & (X + .5 < xr + pr + 2.6 * q) & z & (ys > bot + .6 * q) & (ys < bot + 2.8 * q); c[sl] = stone * 1.12; sh = (X + .5 > xl - pl - 3 * q) & (X + .5 < xr + pr + 2.6 * q) & z & (ys >= bot + 2.8 * q) & (ys < bot + 4 * q); c[sh] = c[sh] * .72
        for i, (px, pw) in enumerate(f['panels']):
            if not pw: continue
            u = (X + .5 - px) / (pw / 2); w = (ys - (top + 1.5 * q)) / (bot - top - 3 * q); m = z & (abs(u) < 1) & (w > 0) & (w < 1); c[m] = np.minimum(c[m] * 1.05, 250); ed = m & ((abs(u) > 1 - 1.8 / pw) | (w < .035) | (w > .965)); c[ed] = c[ed] * (.80 if not far else .88)
            g = relief(c0, i); gh, gw = g.shape; v = ndi.map_coordinates(g, [np.clip(w, 0, 1) * (gh - 1), np.clip((u * .92 + 1) / 2, 0, 1) * (gw - 1)], order=1); inn = m & ~ed & (abs(u) < .86); gold = np.array([1.0, .93, .70]); c[inn] = np.clip(c[inn] + (v[..., None] * [1.0, 1.05, 1.35] * (.85 if not far else .5))[inn], 60, 250)
        st = z & (ys >= d - 2.6 * q) & (ys < d + .6 * q); c[st] = np.where((ys < d - .9 * q)[..., None], tone * 1.04, tone * .66)[st]
    for x0, x1 in ((684, 691),): t, d = ln(FACETS['left_front']['top']), ln(FACETS['left_front']['sill']); z = (X >= x0) & (X < x1) & (ys > t - 2) & (ys < d - 40); c[z] = remap(c0, xs, 575 + (ys % 40))[z]      # downpipe
    return c


def bays(c0, c):
    s = c0.copy(); r, g, b = s[..., 0], s[..., 1], s[..., 2]; flag = (r - g > 34) & (r - b > 26) & (X > 890) & (X < 1075) & (Y > 600) & (Y < 676); l = lum(s); s = np.where(ndi.binary_dilation(flag, iterations=1)[..., None], l * [.92, .96, 1.04], s)
    z = (X > 888) & (X < 1072) & (Y > 590) & (Y < 678); c = np.where(z[..., None] & flag[..., None], s, c); sl = .0745
    m = (X >= 893) & (X < 1066) & (Y + .5 > 503.5 + (X - 893) * .083) & (Y + .5 < 522 + (X - 893) * .071); t = (X - 893) % 14; xs = 884 + np.where(t < 7, t, 14 - t); v = remap(s, xs + .5, Y + .5 - (X - xs) * .077); c = np.where(m[..., None], v, c)      # invented lettering
    # outer bays: arched window with its round window, taken from the neighbouring bay of the master
    for x0, x1, sx, cx, dy, y0, y1 in ((820.5, 868, .95, 914, -5.0, 529, 662), (1100, 1139.5, .775, 1046.5, 5.2, 542, 672.5)):
        mx = (x0 + x1) / 2; u = cx + (X + .5 - mx) / sx; yy = Y + .5 - dy - (X + .5 - mx) * .02; yy = np.where(yy > 612, 612 + (yy - 612) * 1.0, yy); v = remap(s, u, yy); m = (X + .5 >= x0) & (X + .5 < x1) & (Y >= y0 + (X - x0) * .07) & (Y < y1 + (X - x0) * .02); c = np.where(m[..., None], v, c); m = (X >= x0) & (X < x1) & (Y >= y1 - 2 + (X - x0) * .02) & (Y < y1 + 2 + (X - x0) * .02); c = np.where(m[..., None], np.array([222, 204, 172.]) * np.where(Y < y1 + .6 + (X - x0) * .02, 1, .62)[..., None], c)
    for x0, w in ((941.5, 12.5), (1007.5, 12)):                                                 # giant pilasters between the bays
        u = 868.5 + (X + .5 - x0) / w * 16; yy = Y + .5 - (x0 - 868) * np.interp(Y, [520, 665], [.080, .028]); v = remap(s, u, yy); m = (X + .5 >= x0) & (X + .5 < x0 + w) & (Y >= 527 + (x0 - 885) * .071) & (Y < 664 + (x0 - 890) * .05); c = np.where(m[..., None], v * 1.02, c); e = (abs(X + .5 - x0 - w - .6) < .9) & (Y >= 530 + (x0 - 885) * .071) & (Y < 664 + (x0 - 890) * .05); c = np.where(e[..., None], c * .74, c)
    return c


def ground_floor(c0, c):
    s = c0.copy()
    for x0, x1, y0, y1, d in ((868, 893.5, 727, 868, 0), (945, 971.5, 729, 868, 13), (1018.5, 1045, 731, 868, 5), (1087, 1114, 733, 868, 19)):      # rusticated piers under the consoles
        u = 794 + (X - x0 + d) % 26 + .5; yy = Y + .5 - (x0 - 794) * .016; w = np.abs((yy - 840) % 22 - 11); yy = np.where(yy > 840, 840 + 11 - w, yy); v = remap(s, u, yy); f = (X + .5 - x0) / (x1 - x0); v = v * (1.04 - .16 * np.clip((f - .72) / .28, 0, 1))[..., None]; m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1); c = np.where(m[..., None], v, c); e = (X >= x1) & (X < x1 + 3) & (Y >= y0 + 8) & (Y < y1 - 1); c = np.where(e[..., None], c * .70, c); k = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y0 + 5); c = np.where(k[..., None], c * (.62 + .07 * (Y - y0))[..., None], c)
    for x0, x1, dy, sc in ((826, 868, -1.5, .74), (1107, 1138.5, 1.0, .58)):                            # arched windows in place of the blind niches
        mx = (x0 + x1) / 2; u = 534.6 + (X + .5 - mx) / sc; yy = Y + .5 - dy; v = remap(s, u, yy); hw = (x1 - x0) / 2; z = (abs(X + .5 - mx) < hw) & (Y >= 716) & (Y < 842); t = remap(s, 795 + (X - x0) % 25 + .5, Y + .5 - (x0 - 795) * .016); c = np.where(z[..., None], t, c)
        q = 21.4 * sc; m = (abs(X + .5 - mx) < np.where(yy > 815, 26.5 * sc, q)) & (yy > 727) & (yy < 842); m &= (yy > 750) | (np.hypot((X + .5 - mx) / q, (yy - 750) / 22.6) < 1); c = np.where(m[..., None], v, c); ring = (yy < 750) & (yy > 720) & (abs(np.hypot((X + .5 - mx) / q, (yy - 750) / 22.6) - 1.07) < .06); c = np.where(ring[..., None], c * .80, c)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; dz = np.maximum.reduce([poly(p, 0) for p in ([(889, 868), (889, 765), (893, 750), (905, 738), (920, 738), (932, 756), (932, 868)], [(965, 868), (965, 768), (968, 752), (980, 740), (994, 740), (1004, 757), (1004, 868)], [(1038, 868), (1038, 768), (1041, 753), (1052, 741), (1064, 741), (1073, 758), (1073, 868)])])
    k = np.clip((r / np.maximum(b, 1) - 1.38) / .35, 0, 1) * dz * (lum(c)[..., 0] < 135); k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), .6); l = lum(c)[..., 0]; return mix(c, (np.clip(78 + 1.55 * l, 80, 226))[..., None] * np.array([1.05, .93, .76]), k)


def attic(c0, f, c, al):
    slate = (poly([(826, 367), (928, 381), (928, 392), (905, 409), (870, 419), (822, 436)], 0) > .99) & ~((X > 898) & (X < 926) & (Y > 388)); stn = c[430:470, 900:940]
    yt = YT(X); hip = 1060 + (Y - 381) * .60; hole = (X >= 819) & (X < 1134) & (Y < yt) & (Y > 384) & (Y > 367 + (X - 826) * .133) & (X < hip); old = (X >= 819) & (X < 1134) & (Y < yt + .5) & (Y > 300)
    keep_roof = slate
    o = f.copy(); done = keep_roof.copy(); need = hole & ~done
    for dx, dy in [(0, 23), (0, 46), (-26, 24), (-52, 48)] + [(dx, dy) for dx in (-84, -112, -140, -168, -196, -224, -252) for dy in range(-dx // 9, -dx // 9 + 100, 12)]:
        xs, ys = np.clip(X + dx, 0, W - 1).astype(int), np.clip(Y - dy, 0, H - 1).astype(int); m = need & slate[ys, xs]; o[m] = f[ys, xs][m]; need &= ~m
    idx = ndi.distance_transform_edt(need, return_distances=False, return_indices=True); o[need] = o[idx[0], idx[1]][need]; n = (need * 1.); o = np.where(hole[..., None] & ~keep_roof[..., None], o * (1 + .03 * noise(6, 730))[..., None] * (1 - .13 * np.clip((Y - 420) / 70, 0, 1))[..., None], o)
    o = o * (1 - .38 * np.clip(1 - abs(hip - 2.4 - X) / 1.8, 0, 1) * (Y > 384))[..., None] + (16 * np.clip(1 - abs(hip - 5.6 - X) / 1.6, 0, 1) * (Y > 384))[..., None]; c = np.where(hole[..., None], o, c); a2 = np.where(hole, np.clip(hip - X, 0, 1), al); above = old & ~hole & (X >= 930) & (Y > 300); a2 = np.where(old & ~hole & (X >= hip) & (Y > 381), 0, a2)
    urn = old & (X > 943) & (X < 1034) & (Y < 372 + (X - 826) * .133 + 3) & (Y > 318)                       # crown of the old pediment over the ridge
    s = f.copy(); sx = np.clip(np.where(X < 989, X - 62, X - 108), 0, W - 1).astype(int); ridge = 372 + (X - 943) * .085                                     # ridge and cresting continue behind it
    dy = np.round((X - sx) * .133).astype(int); v = s[np.clip(Y - dy, 0, H - 1).astype(int), sx]; va = al[np.clip(Y - dy, 0, H - 1).astype(int), sx]; c = np.where(urn[..., None], v, c); a2 = np.where(urn, va, a2); al = a2
    # corner obelisks stay as they are
    P = lambda u, v: (AX + u, YT(AX + u) - v); quad = lambda u0, u1, v0, v1: [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]; T = dict(hi=(249, 243, 228), lt=(236, 226, 205), md=(214, 200, 172), sh=(170, 152, 122), dk=(112, 98, 78), gold=(196, 170, 112))
    it = [('p', quad(118, 184, -5, 0), T['lt']), ('p', quad(118, 184, -6, -5), T['sh']), ('p', quad(150, 180.5, 0, 24), T['lt']), ('p', quad(150, 181.5, 0, 4), T['md']), ('p', quad(150, 181.5, 4, 5), T['dk']), ('p', quad(176, 180.5, 5, 24), T['sh']), ('p', quad(-164, 152, 0, 16), T['md']), ('p', quad(-164, 152, 0, 3), T['sh']), ('p', quad(-164, 152, 13.2, 16.6), T['lt']), ('p', quad(-164, 152, 12.2, 13.2), T['dk']), ('p', quad(-164, 152, 16, 17), T['hi'])]
    for u in np.arange(-158, 146, 13.): it += [('p', quad(u, u + 10, 4.6, 11), T['lt']), ('p', quad(u, u + 10, 10.2, 11), T['sh'])]
    c, al = sticker(c, al, 816, 440, 1168, 512, it, seed=731)
    ob = f[362:436, 779:817]; oa = np.where(poly([(796.5, 361), (802, 366), (803, 378), (809, 402), (811.5, 408), (809, 420), (806, 425), (815, 430), (816.5, 436), (781, 436), (782, 430), (788, 425), (785, 418), (785, 408), (789, 400), (793, 375), (792, 366)], .4) > 0, 1, 0)[362:436, 779:817] * poly([(796.5, 361), (802, 366), (803, 378), (809, 402), (811.5, 408), (809, 420), (806, 425), (815, 430), (816.5, 436), (781, 436), (782, 430), (788, 425), (785, 418), (785, 408), (789, 400), (793, 375), (792, 366)], .4)[362:436, 779:817]
    def put(c, al, im, a, x, foot, k):
        h, w = a.shape; u, v = (X + .5 - x) / k + w / 2, (Y + .5 - foot) / k + h; m = ndi.map_coordinates(a, [v - .5, u - .5], order=1, cval=0); q = np.dstack([ndi.map_coordinates(im[..., i], [v - .5, u - .5], order=1, mode='nearest') for i in range(3)]); return mix(c, q, m), np.maximum(al, m)
    for u in (-81, 78): it = [('p', quad(u - 12, u + 12, 0, 21), T['md']), ('p', quad(u - 13, u + 13, 18.6, 21.6), T['lt']), ('p', quad(u - 13, u + 13, 17.6, 18.6), T['dk']), ('p', quad(u - 8, u + 8, 5, 15), T['lt']), ('p', quad(u + 9, u + 12, 0, 17.6), T['sh'])]; c, al = sticker(c, al, AX + u - 16, 440, AX + u + 16, 510, it, seed=732); c, al = put(c, al, ob, oa.astype(np.float32), AX + u, YT(AX + u) - 20.5, .66)
    B = BODY; it = [('p', quad(-B, B, 0, 64), T['md'])]                                               # storey of the aedicule
    for s0 in (-1, 1):
        arc = [P(s0 * (B + 1 + 17 * (1 - np.sin(t))), 17 + 38 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 14)]; it += [('p', [P(s0 * B, 17), P(s0 * (B + 19), 17)] + arc + [P(s0 * B, 56)], T['lt'])]; cx, cy = P(s0 * (B + 10), 25); it += [('e', (cx - 7, cy - 7, cx + 7, cy + 7), T['sh']), ('e', (cx - 5.6, cy - 5.8, cx + 5.6, cy + 5.4), T['lt']), ('e', (cx - 3, cy - 3, cx + 3, cy + 3), T['dk']), ('e', (cx - 1.8, cy - 2, cx + 1.8, cy + 1.6), T['hi'])]
        w0 = s0 * 33.5; it += [('p', quad(w0 - 8.5, w0 + 8.5, 19, 50), T['sh']), ('p', quad(w0 - 7.5, w0 + 7.5, 20, 49), T['hi']), ('p', quad(w0 - 5.5, w0 + 5.5, 22, 46), T['dk'])]
    for u in (-B, -23.5, 16.5, B - 7): it += [('p', quad(u, u + 7, 16, 57), T['hi']), ('p', quad(u + 5.4, u + 7, 16, 57), T['sh']), ('p', quad(u - .8, u + 7.8, 53, 57.5), T['gold']), ('p', quad(u - .8, u + 7.8, 15.6, 19), T['md'])]
    n = [P(-13, 17)] + [P(-13 * np.cos(t), 45 + 13 * np.sin(t)) for t in np.linspace(0, np.pi, 24)] + [P(13, 17)]; m = [P(-10.6, 17)] + [P(-10.6 * np.cos(t), 45 + 10.6 * np.sin(t)) for t in np.linspace(0, np.pi, 24)] + [P(10.6, 17)]; it += [('p', n, T['lt']), ('p', m, (150, 132, 102)), ('p', [P(2, 17)] + [P(10.6 * np.cos(t), 45 + 10.6 * np.sin(t)) for t in np.linspace(0, np.pi / 2, 14)][:0] + [P(2, 55), P(8, 51), P(10.6, 45), P(10.6, 17)], (188, 171, 140))]
    it += [('p', quad(-B - 2, B + 2, 58, 65), T['md']), ('p', quad(-B - 4, B + 4, 62.4, 66), T['hi']), ('p', quad(-B - 3, B + 3, 61.4, 62.4), T['dk']), ('p', quad(-B - 1, B + 1, 13.6, 17), T['lt']), ('p', quad(-B - 1, B + 1, 12.4, 13.6), T['dk']), ('p', quad(-B - 2, B + 2, 0, 3), T['sh'])]
    for u in np.arange(-B, B, 6.): it += [('p', quad(u, u + 2.6, 59, 61.4), T['hi'])]
    c, al = sticker(c, al, AX - B - 24, 408, AX + B + 24, 510, it, seed=734)
    for s0 in (-1, 1): m = np.zeros((H, W), np.float32); u = 912 + (X + .5 - AX - s0 * 33.5) / 5.5 * 15; yy = 668 - (YT(X) - 22 - Y - .5) / 24 * 58; v = remap(c0, u, yy); m = poly(quad(s0 * 33.5 - 5.5, s0 * 33.5 + 5.5, 22, 46), .2); c = mix(c, lum(v) * [.97, 1, 1.02], m)
    st = np.asarray(Image.open(STATUE).convert('RGB')).astype(np.float32); so, sa = cut(st, STAT_L, 'green'); sa = np.where(Y > 588, 0, sa); so, sa = so[470:594, 194:270], sa[470:594, 194:270]; g = lum(so); g = ndi.gaussian_filter(g, (1.3, 1.3, 0)); so = np.clip(g * .78 + 88, 120, 250) * np.array([1.0, .98, .94]); sa = ndi.gaussian_filter(sa, 1.0); sh = put(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), so, sa, AX + 2.6, YT(AX) - 16.6, .32)[1]; c = c * (1 - .35 * sh)[..., None]; c, al = put(c, al, so, sa.astype(np.float32), AX, YT(AX) - 17.5, .325)
    cr = poly([(934, 402), (934, 397), (944, 388), (958, 378), (965, 371), (964, 356), (972, 350), (977, 341), (973, 336), (979, 328), (983, 321), (988, 328), (993, 336), (989, 342), (996, 350), (1003, 356), (1005, 372), (1016, 381), (1026, 392), (1032, 403), (1031, 409), (1000, 405), (965, 401), (950, 404)], .4); im, a = f[318:412, 933:1034], cr[318:412, 933:1034] * (al[318:412, 933:1034] * 0 + 1); a0 = matte(c0)[1][318:412, 933:1034]; return put(c, al, im, (a * a0).astype(np.float32), AX + 1, YT(AX) - 57.5, .82)


def tower(f, c, al):
    z = poly([(1294, 292), (1294, 258), (1286, 256), (1284, 228), (1300, 212), (1300, 205), (1362, 205), (1364, 214), (1384, 228), (1384, 258), (1372, 260), (1398, 292), (1396, 304), (1331, 288), (1266, 312)], .8); t = np.maximum.reduce([z, poly([(1236, 246), (1276, 246), (1274, 312), (1236, 320)], .6), poly([(1396, 232), (1430, 232), (1436, 305), (1396, 302)], .6)]); l = lum(c); tip = np.clip((282 - Y) / 14, 0, 1) * (abs(X - 1331) > 60); t = t * (1 - .8 * tip); c = mix(c, l * .60 * np.array([.88, 1.0, .98]) + 4, .86 * t)
    ed = np.interp(X, [1240, 1331, 1436], [386, 361, 378]) + 14; tp = np.interp(X, [1240, 1331, 1436], [318, 290, 304]); g = np.clip((Y - tp) / 2, 0, 1) * np.clip((ed - Y) / 3, 0, 1) * (X > 1236) * (X < 1440); c = mix(c, c * np.array([.74, .66, .56]), .88 * g)
    gz = ((Y > 312) & (Y < 366) & (X > 1240) & (X < 1436)) | ((Y > 180) & (Y < 214) & (X > 1308) & (X < 1360)); pk = np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1] + 3) / 6, 0, 1); c = mix(c, lum(c) * np.array([.80, .76, .70]) * .8, np.where(gz, np.maximum(pk, (al < .97) * 1.), 0).astype(np.float32))      # openings: no pink left on the edges
    green = np.clip((c[..., 1] / np.maximum(c[..., 0], 1) - 1.30) / .25, 0, 1) * (Y < 420); c = mix(c, lum(c) * np.array([.80, 1.06, .96]), .9 * green)
    al = np.where((X > 1308) & (X < 1347) & (Y < 75), 0, al)
    G = (62, 66, 62); it = [('r', (1330.6, 50, 1332.2, 76), G), ('e', (1328.6, 66, 1334.2, 71.4), (84, 108, 92)), ('p', [(1331.4, 48), (1333, 52), (1331.4, 56), (1329.8, 52)], G), ('p', [(1332, 57), (1337.5, 55.6), (1342, 57.4), (1338, 59.2), (1341, 61.6), (1335.4, 61.4), (1332, 63)], (92, 92, 74)), ('p', [(1331, 58.6), (1326.6, 57.8), (1324.6, 60), (1327, 61.8), (1331, 61.6)], (92, 92, 74))]; return sticker(c, al, 1322, 46, 1345, 78, it, seed=740)


def tones(c, own):
    """White plaster, olive-grey sandstone; roof, glass, doors and copper keep their colour."""
    l = lum(c)[..., 0]; r, g, b = c[..., 0], c[..., 1], c[..., 2]; warm = np.clip((r - b - 10) / 22, 0, 1) * np.clip((g / np.maximum(r, 1) - .60) / .08, 0, 1) * own; pale = np.clip((l - 168) / 44, 0, 1); low = (Y > np.interp(X, [60, 187, 330, 445, 600, 780, 868, 870, 1125, 1126, 1165, 1310, 1340, 1440], [778, 750, 716, 690, 694, 699, 700, 703, 712, 708, 711, 720, 721, 726]))
    stone = np.dstack([l * 1.035 + 1, l * .985, l * .845]); plaster = np.dstack([l * 1.03 + 6, l * 1.01 + 7, l * .955 + 7]); v = stone * (1 - pale[..., None]) + plaster * pale[..., None]; v = np.where(low[..., None], stone * 1.0 + 3, v); return mix(c, np.clip(v, 0, 250), .92 * warm)


def shrubs(c0, al, x0, x1, y0, y1):
    z = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & (al > .6); r, g, b = c0[..., 0], c0[..., 1], c0[..., 2]; k = (((g > .92 * r) & (g > 1.22 * b + 4)) | ((b < .52 * r) & (g > .70 * r))) & (lum(c0)[..., 0] < 128) & z
    k = (cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.6) > .46) & z; lab, n = ndi.label(k); sz = np.bincount(lab.ravel()); return ndi.binary_fill_holes(k & (sz[lab] > 60))      # dense leaves only: basement windows between the shrubs stay in BASE


def beds(c0, c, al, al0):
    m = shrubs(c0, al0, 366, 818, 850, 884) | shrubs(c0, al0, 1184, 1558, 842, 872); m &= Y < np.where(X < 900, np.interp(X, *BEDTOP[0]), np.interp(X, *BEDTOP[1])) + 1; EXTRA['shrubs'] = m; EXTRA['shrub_rgb'] = c0
    for x0, x1, y0, y1, yb in ((362, 812, 844, 850.5, 880), (1178, 1440, 840, 846, 871)):                                   # plinth goes on behind the shrubs
        z = (X >= x0) & (X < x1) & (Y >= y1) & (Y < yb); h = y1 - y0; q = (Y - y1) % (2 * h); yy = np.where(q < h, y1 - q, y0 + (q - h)); v = remap(c, X + .5, yy) * (1 - .22 * np.clip((Y - y1) / 26, 0, 1))[..., None]; c = np.where(z[..., None], v, c); al = np.where(z & (X < 1438), 1, al)
    al = np.where((X > 1438) & (Y > 838) & (Y < np.interp(X, *BEDTOP[1])) & (X < 1576), 0, al); soil = np.array([70, 58, 46.]) * (1 + .10 * noise(1, 745))[..., None]
    for bt, (x0, x1) in zip(BEDTOP, (BED_L, BED_R)): t = np.interp(X, *bt); z = (X >= x0 + 17) & (X < x1 - 16) & (Y < t) & (Y >= t - 3.5) & ~((X > 412) & (X < 451)) & ~((X > 1220) & (X < 1249)); c = np.where(z[..., None], soil, c); al = np.where(z, 1, al); EXTRA.setdefault('soil', np.zeros((H, W), bool)); EXTRA['soil'] |= z
    red = np.zeros((H, W), np.float32)
    for bt, (x0, x1), bot in zip(BEDTOP, (BED_L, BED_R), (([345, 836], [898, 889]), ([1172, 1575], [880.5, 876.5]))): t = np.interp(X, *bt); red = np.maximum(red, ((X >= x0) & (X < x1) & (Y >= t + 2.5) & (Y < np.interp(X, *bot))).astype(np.float32))
    return mix(c, lum(c) * np.array([1.16, .95, .88]), .8 * cv2.GaussianBlur(red, (0, 0), .4)), al


def lamp(c, al, x, f, seed):
    """Cast-iron post with three lanterns, as in the photos of the square."""
    t = f - LAMP_H; dk, md, lt = (28, 31, 32), (46, 51, 52), (96, 103, 103); it = []; r = lambda y0, y1, w: it.extend([('r', (x - w, y0, x + w, y1), dk), ('r', (x - w * .7, y0, x - w * .05, y1), md), ('r', (x - w * .55, y0, x - w * .30, y1), lt)])
    r(f - 5, f, 7); r(f - 9, f - 5, 5.6); r(f - 30, f - 9, 4.2); r(f - 33, f - 30, 5.4); r(f - 52, f - 33, 3); r(f - 54.5, f - 52, 4.2); r(t + 34, f - 54.5, 1.9); r(t + 66, t + 69, 3.6); r(t + 47, t + 50, 3.4)
    for s in (-1, 1): it += [('p', [(x, t + 60), (x + s * 8, t + 58.6), (x + s * 14.4, t + 54), (x + s * 15.4, t + 47), (x + s * 13.6, t + 47), (x + s * 12.4, t + 52.6), (x + s * 7, t + 56.4), (x, t + 57.4)], dk)]
    for gx, gt in lanterns(x, f): it += [('p', [(gx - 7.4, gt + 9), (gx + 7.4, gt + 9), (gx + 4.6, gt + 28), (gx - 4.6, gt + 28)], dk), ('p', [(gx - 6.2, gt + 10.4), (gx - .4, gt + 10.4), (gx - .4, gt + 26.8), (gx - 4, gt + 26.8)], (208, 211, 206)), ('p', [(gx + .4, gt + 10.4), (gx + 6.2, gt + 10.4), (gx + 4, gt + 26.8), (gx + .4, gt + 26.8)], (182, 187, 186)), ('p', [(gx - 8.8, gt + 9.4), (gx + 8.8, gt + 9.4), (gx + 4, gt + 3.4), (gx - 4, gt + 3.4)], dk), ('p', [(gx - 6, gt + 8.2), (gx - 3, gt + 8.2), (gx - 2.2, gt + 4.2), (gx - 3.6, gt + 4.2)], lt), ('r', (gx - 2.4, gt + 1, gx + 2.4, gt + 3.6), md), ('p', [(gx - 1.2, gt + 1), (gx + 1.2, gt + 1), (gx + .3, gt - 4), (gx - .3, gt - 4)], dk), ('r', (gx - 3.6, gt + 28, gx + 3.6, gt + 30), dk)]
    return sticker(c, al, x - 25, t - 6, x + 25, f + 1, it, seed=seed)


def lanterns(x, f): t = f - LAMP_H; return [(x - 14.6, t + 17), (x + 14.6, t + 17), (x, t + 4)]


def glass(k): return [[(gx - 6.2, gt + 10.4), (gx + 6.2, gt + 10.4), (gx + 4, gt + 26.8), (gx - 4, gt + 26.8)] for gx, gt in lanterns(*LAMPS[k])]


def far(c, al, own):
    """A clipped hedge along the edge of the square and a town house on the right, both from our own accepted scenes, smaller and hazier."""
    e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    h = np.asarray(Image.open(HOUSE).convert('RGBA')).astype(np.float32); u, v = 1601 + (X + .5 - 1616) / .74, 846 + (Y + .5 - 869) / .74; ok = u > 1604; u = np.minimum(u, 1670); q = np.dstack([ndi.map_coordinates(h[..., i], [v - .5, u - .5], order=1, cval=0) for i in range(4)]); a = np.where(ok, q[..., 3] / 255, 0); g = lum(q[..., :3]); e = mix(e, (g * .5 + q[..., :3] * .5) * np.array([.90, .92, .95]) + 18, a); z = np.maximum(z, a)
    d = np.asarray(Image.open(HEDGE).convert('RGBA')).astype(np.float32); ys, xs = np.nonzero((d[..., 3] > 250) & (d[..., 1] > d[..., 2] * 1.2) & (d[..., 1] > d[..., 0])); y0 = int(np.percentile(ys, 4)); sel = xs[(ys > y0) & (ys < y0 + 14)]; x0 = int(np.median(sel[sel < W // 2])) - 60; tex = d[y0:y0 + 34, x0:x0 + 120, :3]; tx = np.concatenate([tex, tex[:, ::-1]], 1); hh, ww = tx.shape[:2]
    for a0, a1, top, bot in ((0, 70, 858, 879), (1430, 1672, 849, 872.5)): t = top + 1.0 * noise(3, 751); a = np.clip(Y + .5 - t, 0, 1) * (X >= a0) * (X < a1) * (Y < bot); v = np.dstack([ndi.map_coordinates(tx[..., i], [np.clip((Y - top) / (bot - top), 0, 1) * (hh - 1), (X * 1.25) % (ww - 1)], order=1) for i in range(3)]); e = mix(e, v * .92 + 10, a); z = np.maximum(z, a)
    m = (z > 0) & (al < 1); o = np.maximum(al, z); c = np.where(m[..., None], (c * al[..., None] + e * ((1 - al) * z)[..., None]) / np.maximum(al + (1 - al) * z, 1e-4)[..., None], c); al2 = np.where(m, al + (1 - al) * z, al); return c, al2, np.where(m & (al < .5), 1, own)


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c0); al = np.where(Y > 884, 1, al); inner = (X > 1166) & (X < 1436) & (Y > 700) | (X > 345) & (X < 1440) & (Y > 560); al = np.where(inner & (X < 1428), 1, al); f = np.where((inner & (X < 1428))[..., None], c0, f)
    al0 = al.copy(); dots = np.zeros((H, W), np.uint8)                                                                                                    # stray ornaments the master scattered over plain walls
    for x0, y0, x1, y1 in ((574, 528, 594, 644), (667, 600, 676, 622), (1192, 585, 1200, 660), (1250, 650, 1256, 662), (380, 548, 387, 562), (428, 540, 434, 620), (382, 612, 387, 634), (1361, 654, 1366, 662), (1412, 655, 1417, 666), (311, 646, 317, 662), (1010, 586, 1020, 600), (222, 672, 226, 690), (248, 664, 252, 682), (279, 650, 283, 670)): dots[y0:y1, x0:x1] = 1
    l = lum(f)[..., 0]; d = ((ndi.gaussian_filter(l, 7) - l > 9) & (dots > 0)).astype(np.uint8); d = cv2.dilate(d, np.ones((3, 3), np.uint8)) & dots; f = np.where(dots[..., None] > 0, cv2.inpaint(f.clip(0, 255).astype(np.uint8), d, 3, cv2.INPAINT_TELEA).astype(np.float32), f)
    c = storeys(f); c = bays(f, c); c = ground_floor(f, c); c, al = attic(c0, f, c, al); c, al = beds(f, c, al, al0)
    for x0, y0, x1, y1 in ((452, 342, 622, 392), (814, 322, 1062, 378)):                                                                   # iron cresting: dark metal, crisp gaps
        z = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & (al < .97); k = np.clip((al - .14) / .36, 0, 1); al = np.where(z, k, al); c = np.where(z[..., None], np.array([50, 56, 58.]) + .10 * lum(c), c)
    foot = np.interp(X, *FOOT); own = np.where((Y >= foot), 3, 2); c = tones(c, ((own == 2) & (Y < 846) & ~EXTRA['soil']).astype(np.float32) * np.where(X > 0, 1, 1)); c = mix(c, lum(c) * np.array([1.03, .985, .86]) * .95, ((own == 2) & (Y >= 846) & ~EXTRA['soil']).astype(np.float32) * .9); c, al = tower(f, c, al)
    own = np.where(EXTRA['soil'] | ((X >= 1441) & (Y > 838)), 3, own); c, al, own = far(c, al, own)
    for i, (x, y) in enumerate(LAMPS):
        sh = np.clip(1 - ((X - x - 6) / 15) ** 2 - ((Y - y + .5) / 2.8) ** 2, 0, 1); c = c * (1 - .45 * sh)[..., None]; e = np.zeros((H, W, 3), np.float32); z = np.zeros((H, W), np.float32); e, z = lamp(e, z, x, y, 760 + i); c = mix(c, e, z); al = np.maximum(al, z); own = np.where(z > .4, 3, own)
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; return m, own.astype(np.uint8), EXTRA


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

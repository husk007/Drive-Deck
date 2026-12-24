#!/usr/bin/env python3
"""Lublin Krakowska Gate LIGHT: panes without bars, floodlight on the brick shaft, the white storeys, the helmet and the gatehouse, warm light inside the passage and lantern, a softly lit clock, weak light on the houses, pools on the square; registered to BASE V2.

There is no lamp in the frame, so lamps_mask.png is waived. The arrangement of the light is the project's own (see lighting.json).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_torun_light import Q, panes
from export_wroclaw_light import H, L, W, X, Y, area, ss

R = lambda n, v, x0, x1, a, c, s=0., e=0.: Q(n, v, x0, x1, a, a + s, c, c + e)          # s, e: slope of head and sill over the width
arch = lambda x0, y0, x1, y1, rise: [(x0, y1), (x0, y0 + rise)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + rise * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x1, y1)]
# measured on 4x and 5x crops: id, evening level, outline inside the frame
UPPER = [R('l_top1', .72, 54, 82, 575, 622), R('l_top2', 0, 142, 170, 579, 625.5), R('l_top3', .70, 230, 258, 582, 628.5), R('l_top4', 0, 318, 346, 587.5, 632), R('l_mid1', 0, 53, 82, 678, 733.5), R('l_mid2', .76, 141, 170, 679.5, 734), R('l_mid3', .74, 229, 258, 681, 734.5), R('l_mid4', 0, 317.5, 347.5, 683, 736),
         R('r_top1', 0, 770, 786, 701, 747, -.3, -.4), R('r_top2', .70, 826, 844, 697.5, 745.5, -.6, -.4), R('r_top3', .72, 889.5, 909, 693.5, 743, -.6, -.4), R('r_top4', 0, 980.5, 1003, 687.5, 739, -.7, -.5), R('r_top5', .74, 1060.5, 1085, 681.5, 737, -.8, -.5), R('r_top6', 0, 1146, 1173, 676.5, 734, -.8, -.5), R('r_top7', .76, 1306, 1334, 665, 726.5, -1, -.8), R('r_top8', 0, 1377, 1406.5, 661, 723.5, -1, -.8), R('s_top1', .72, 1503.5, 1516, 664, 725, 2.2, 1.4), R('s_top2', 0, 1543, 1553.5, 672, 728, 2, 1.4),
         R('r_low3', .74, 890, 909, 797, 842.5, -.3, -.2), R('r_low4', 0, 982, 1003, 796, 843, -.4, 0), R('r_low5', .76, 1061, 1085, 793.5, 843.5, -.4, 0), R('r_low6', .76, 1146.5, 1173, 791, 844.5, -.4, 0), R('r_low7', 0, 1304.5, 1333, 789, 844.5, -.4, .2), R('r_low8', .78, 1377.5, 1406, 788, 845.5, -.5, .2), R('s_low1', 0, 1504.5, 1516, 789, 845, .8, .6), R('s_low2', .74, 1543, 1553, 792.5, 845, .8, .6),
         R('dormer1', .62, 1340, 1361.5, 573.5, 597, -1, -.8), R('dormer2', 0, 1488, 1497.5, 563, 588.5, 1, 1.4), R('dormer3', 0, 1531.5, 1540, 579, 601, 1, 1.4)]
ARCHED = [('l_low1', 0, (49.5, 791.5, 82, 855), 9), ('l_low2', .76, (137.5, 791, 170, 853.5), 9), ('l_low3', 0, (226, 790.5, 258.5, 851), 9), ('l_low4', .76, (316.5, 790, 347, 849.5), 9)]
TOWER = [('t_oct1', .70, (461.5, 233, 474, 265), 6), ('t_oct2', .74, (520.5, 233, 535, 263), 7)]
DOOR_LIGHT = R('r_door', .74, 826, 845, 800, 812, -.2, -.1)
WIN = UPPER + [DOOR_LIGHT] + [(n, v, arch(*b, r)) for n, v, b, r in ARCHED + TOWER]
CLOCK = (529, 285.3, 18.2, 18.2)
ARCH = [(552.5, 880), (552.5, 803), (555, 788), (563, 772), (575, 761), (590, 754.5), (608, 751.5), (625, 753.5), (640, 760), (651, 771), (658, 785), (661, 800), (661.5, 880)]
FOOTX = ([0, 170, 404, 435, 530, 553, 661, 794, 830, 1100, 1240, 1470, 1575, 1671], [884, 880, 875, 878, 877, 874, 872, 874, 866, 873, 875, 880, 877, 853])
# planes of the gate: silhouettes of shaft with white storeys and of the brick gatehouse in front of it
GATEHOUSE = [(404, 548), (414, 550), (424, 541), (497, 541), (503, 552), (504, 578), (512, 572), (512, 566), (534, 566), (536, 576), (544, 568), (566, 570), (567, 556), (585, 545), (612, 545), (625, 556), (625, 585), (636, 584), (636, 575), (656, 575), (660, 586), (664, 577), (686, 577), (685, 560), (700, 550), (732, 550), (748, 560), (748, 700), (796, 882), (404, 882)]
LANTERN = [[(488, 148), (490, 138), (493, 135.5), (497, 140), (497.5, 166), (488, 167)], [(504, 140), (508, 136), (512, 138), (515, 145), (515, 167), (504, 166)], [(521.5, 145), (524, 142), (524.5, 168), (521.5, 168)]]


def windows(c, plants):
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, p in WIN:
        a = area(p); s = np.s_[max(int(min(q[1] for q in p)) - 1, 0):int(max(q[1] for q in p)) + 2, max(int(min(q[0] for q in p)) - 1, 0):min(int(max(q[0] for q in p)) + 2, W)]
        if len(p) == 4: d = panes(c[..., 0] - c[..., 2], p, *((34, 16) if n[0] == 'l' else (58, 38)))[s]                                   # brown bars against grey-blue glass and curtains
        else: d = a[s] * ss(34, 17, ndi.gaussian_filter(c[..., 0] - c[..., 2], .45)[s])
        own = ndi.gaussian_filter(d, .35) * a[s]; lab, _ = ndi.label(own > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; own = own * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 5)), np.ones((3, 3)))
        m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level); per[n] = dict(level=level, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def zones(main):
    """One owner per pixel: gatehouse, then everything of the tower above it, then the houses."""
    gate = area(GATEHOUSE); left = ss(404.5, 402.5, X) * (Y > 516); tower = ((X > 368) & (X < 646) & (Y < 600)) * (1 - gate) * np.where(X < 412, ss(1, -1, Y - np.interp(X, [368, 380, 395, 412], [518, 521, 526, 531])), 1); house = 1 - np.maximum(gate, tower); return {k: v * main for k, v in dict(gate=gate, tower=tower, house=house).items()}


def flood(c, main):
    lu = c @ L; z = zones(main); rise = lambda y0, d, lo, hi: lo + (hi - lo) * np.exp(-np.clip(y0 - Y, 0, None) / d)
    inner = area(ARCH) * main; foot = np.interp(X, *FOOTX); side = np.interp(X, [404, 416, 455, 490, 503, 507], [.52, .72, 1, .92, .72, .94]) * np.interp(X, [696, 701, 722, 740, 749], [1, .80, 1.02, .88, .70])      # the round turrets turn away from the light
    gate = (rise(872, 150, .36, .78) * side) * (1 - inner) * (.62 + .38 * ss(874, 850, Y))
    eaves = np.interp(X, [408, 432, 496, 562, 594], [240, 216, 206, 216, 238]); roofs = np.interp(X, [412, 424, 457, 500, 501, 559, 560, 587, 640], [322, 307, 296, 318, 400, 400, 323, 315, 338]); shaft = np.interp(X, [368, 372, 424, 640, 646], [440, 434, 391, 418, 418])
    west = np.where(Y < roofs, X < 496.5, X < np.interp(Y, [306, 320, 366, 380, 430], [424, 428, 428, 421, 424])); west = ndi.gaussian_filter(west * 1., (0, .6))
    h = np.clip(585 - Y, 0, None); tow = np.where(Y < eaves, .32 + .20 * np.exp(-(eaves - Y) / 90), .64 + .10 * np.exp(-h / 90) + .10 * ss(shaft + 1, shaft - 1, Y) - .05 * np.clip((400 - Y) / 190, 0, 1)) * (1 - .30 * west); under = 1 - .30 * np.exp(-np.clip(Y - shaft, 0, None) / 7) * (Y > shaft)      # shadow under the cornice
    facade = Y > np.interp(X, [0, 404, 405, 748, 940, 1220, 1470, 1590, 1671], [512, 536, 536, 662, 646, 621, 601, 630, 745]); near = .30 * np.exp(-np.clip(404 - X, 0, None) / 130) * (X < 404) + .30 * np.exp(-np.clip(X - 750, 0, None) / 150) * (X > 748)
    house = np.where(facade, rise(870, 120, .16, .34) + near * ss(560, 800, Y), .05)
    e = gate * z['gate'] + tow * under * z['tower'] + house * z['house']; v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); return np.clip(e * np.clip(1 + .020 * v, .78, 1.16), 0, .93) * main, z, inner


def build(base, pl, paving):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = (c @ L)[..., None]; w, lit, per = windows(c, None); f, z, inner = flood(c, pl['main']); foot = np.interp(X, *FOOTX)
    rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .8)[..., None]; pale = ss(52, 26, rb) * ss(110, 165, ndi.gaussian_filter(lu[..., 0], .8))[..., None]
    brick = c * [1.42, 1.20, .74] + [14, 8, 2]; white = lu * np.array([1.22, 1.03, .72]) + [8, 5, 0]; fl = brick * (1 - pale) + white * pale; fl = fl * np.minimum(1, 248 / np.maximum(fl[..., :1], 1)); fl[..., 1] = np.minimum(fl[..., 1], .90 * fl[..., 0])
    gold = area([(497, 30), (511, 30), (511, 82), (497, 82)]) * pl['main']; f = np.maximum(f * (1 - gold), .72 * gold)
    # the passage is lit from its vault: strongest behind the crown, the far street stays dimmer
    deep = np.exp(-((X - 618) / 46) ** 2 - ((Y - 800) / 62) ** 2); inn = inner * (.34 + .46 * deep); lift = 1.55 * (lu / 110 + .02) ** -.42; inrgb = c * lift * [1.18, .92, .56] + [20, 11, 3]; inrgb[..., 1] = np.minimum(inrgb[..., 1], .74 * inrgb[..., 0]); inrgb[..., 2] = np.minimum(inrgb[..., 2], .50 * inrgb[..., 0]); rear = area(ARCH) * pl['back'] * .46; rearrgb = c * [1.32, 1.04, .66] + [10, 6, 0]
    lan = np.maximum.reduce([area(p) for p in LANTERN]) * pl['main']; lan = ndi.gaussian_filter(lan, .5) * .72; lanrgb = np.array([236, 170, 92]) * (.55 + .45 * np.clip(lu / 60, 0, 1))
    cx, cy, rx, ry = CLOCK; dial = np.clip((1 - np.hypot((X - cx) / rx, (Y - cy) / ry)) * rx + .5, 0, 1) * pl['main'] * .86; dialrgb = np.minimum(lu * np.array([1.22, 1.13, .90]), 250)
    glim = .42 * np.exp(-((X - 607) / 95) ** 2 - (np.clip(Y - foot, 0, None) / 40) ** 2) + .34 * np.exp(-np.clip(Y - foot, 0, None) / 26) * (ss(380, 440, X) * ss(850, 780, X) + .42 * ss(440, 300, X) + .42 * ss(780, 900, X)); mouth = .55 * np.exp(-((X - 607) / 50) ** 2) * ss(900, 868, Y); gr = (1 - np.exp(-1.25 * (glim + mouth))) * paving
    town = ((X > 925) & (Y < 640)) * pl['back'] * .30 * ss(610, 470, Y) + .22 * pl['back'] * (X > 1560)
    frame = np.clip(1.9 * ndi.gaussian_filter(ndi.grey_dilation(lit, (3, 3)), .8), 0, 1) * ss(60, 30, lu[..., 0]); f = f * (1 - .4 * frame)
    parts = [(dial, dialrgb), (lan, lanrgb), (inn, inrgb), (f * (1 - inner), fl), (rear, rearrgb), (town, c * [1.24, 1.02, .70] + [8, 4, 0]), (gr, c * [1.30, 1.03, .68] + [12, 6, 0])]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + (col * np.minimum(1, 248 / np.maximum(col.max(2, keepdims=True), 1)) * (a * (1 - tot))[..., None]); tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .95) * (1 - .85 * w) * al; a[a < .012] = 0
    g = ndi.gaussian_filter; wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .22 * g(lan, 4) + .16 * g(dial, 7) + .10 * g(inn, 12); fh = .04 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 206, 142]) / s, ga * 255]); return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/lublin-brama-krakowska')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))

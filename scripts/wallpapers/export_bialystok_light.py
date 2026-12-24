#!/usr/bin/env python3
"""Bialystok, Branicki Palace LIGHT: panes without bars, warm floodlight rising along the garden front, brighter porticoes, dim roofs and lit cupolas, spill on the gravel, reflection in the basin, soft glow; registered to BASE V3.

There is no lamp in the frame, so lamps_mask.png is waived. The part of light_on_surfaces inside water_mask is a reflection and can be split off with that mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_torun_light import Q, panes
from export_wroclaw_light import H, L, W, X, Y, area, ss
from repair_bialystok_base_v3 import DRUMS, ROOF

arch = lambda x0, y0, x1, y1, rise: [(x0, y1), (x0, y0 + rise)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + rise * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x1, y1)]
# measured on 4.5x crops: columns x0, x1; rows top, bottom; evening levels
COLS = [('a', 572, 589.8), ('b', 626.2, 644), ('c', 696, 713.3), ('d', 742.7, 760.2), ('e', 803.6, 821), ('f', 846.5, 864.2), ('g', 890.2, 908), ('h', 948.7, 966), ('i', 994.7, 1012), ('j', 1060.5, 1077.7), ('k', 1113.6, 1131)]
UP = dict(a=(387, 410.2), b=(387, 410.2), c=(391, 414.2), d=(391, 414.2), e=(382, 405.3), f=(381.8, 405.5), g=(381.8, 405.5), h=(391.5, 414.6), i=(391.8, 414.8), j=(389, 411.6), k=(389, 411.6))
MID = dict(a=(445.5, 487), b=(445.5, 487), c=(447.8, 488.5), d=(447.8, 488.5), e=(441.3, 471), g=(441.4, 471), h=(448.2, 488.6), i=(448.2, 488.6), j=(446.4, 487.6), k=(446.4, 487.6))
LOW = dict(a=(521.8, 556.7), b=(521.8, 556.7), c=(522, 556.7), d=(522, 556.7), h=(522.2, 556.5), i=(522.2, 556.5), j=(522, 556.4), k=(522, 556.4))
LV = dict(u=dict(b=.62, d=.6, f=.66, h=.62, j=.64), m=dict(a=.74, c=.76, d=.74, e=.8, g=.8, h=.76, k=.74), l=dict(b=.7, d=.72, i=.72, k=.7))
WIN = [Q(f'{r}_{n}', LV[r].get(n, 0), x0, x1, t[n][0], t[n][0], t[n][1], t[n][1]) for r, t in (('u', UP), ('m', MID), ('l', LOW)) for n, x0, x1 in COLS if n in t]
WIN += [('m_f', .82, arch(844, 432.6, 866.3, 471, 11)), Q('l_e', .7, 799.3, 813.6, 529, 529, 556.7, 556.7), Q('l_g', .7, 890, 904.8, 528.5, 528.5, 556.5, 556.5), Q('p_left', .66, 442.6, 448, 532.4, 532.4, 558, 558), Q('p_right1', .66, 1210.4, 1221, 530.7, 530.7, 558.3, 558.3), Q('p_right2', .66, 1269, 1278.3, 530.7, 530.7, 557, 557)]
ARCHES = [arch(792, 510, 824.4, 573.5, 15), arch(834.5, 510.5, 876.7, 574, 17), arch(886, 510.5, 919.5, 573.5, 15), arch(410, 515.6, 455.6, 575, 14), arch(474, 517.5, 521, 575, 14), arch(1178.5, 517, 1193, 574, 9), arch(1208.5, 517, 1259, 574, 14), arch(1266.5, 517.5, 1311.5, 574, 14)]
MIDS = (808, 855.5, 903, 433, 497, 1184, 1234, 1289)
PEDIMENT = [[(774, 352), (856.5, 303), (939, 352)], [(778, 326), (792, 326), (792, 345), (778, 351)], [(917, 326), (932, 326), (932, 351), (917, 342)], [(768, 294), (782, 294), (782, 328), (768, 328)]]
# statues and cones standing before the front: their shaded side faces the viewer
BEFORE = [[(473, 626), (508, 517), (544, 626)], [(1047, 601), (1074, 519), (1102, 601)], [(423, 609), (423, 578), (420, 578), (420, 515), (455, 515), (455, 578), (450, 578), (450, 609)], [(691, 603), (691, 578), (689, 578), (689, 522), (716, 522), (716, 578), (714, 578), (714, 603)], [(1238, 605), (1238, 578), (1235, 578), (1235, 515), (1267, 515), (1267, 578), (1264, 578), (1264, 605)]]


def windows(c, front):
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, level, p in WIN:
        a = area(p); s = np.s_[max(int(min(q[1] for q in p)) - 1, 0):int(max(q[1] for q in p)) + 2, max(int(min(q[0] for q in p)) - 1, 0):min(int(max(q[0] for q in p)) + 2, W)]; q = lu[s]; med = np.median(q[a[s] > .8]); lim = np.clip(med + 26, 96, 162)
        d = panes(lu, p, lim + 26, lim + 4)[s] if len(p) == 4 else a[s] * ss(142, 112, q)
        own = ndi.gaussian_filter(np.maximum(d, .0), .3) * a[s] * (1 - front[s]); lab, _ = ndi.label(own > .35); sz = np.bincount(lab.ravel()); sz[0] = 0; own = own * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz >= 4)), np.ones((3, 3)))
        m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level); per[n] = dict(level=level, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def build(base, pl, water):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = (c @ L)[..., None]; w, lit, per = windows(c, pl['front']); main = pl['main']; h = np.clip(578 - Y, 0, None); g = ndi.gaussian_filter
    drum = np.maximum(area(DRUMS[0]), area(DRUMS[1])); roof = area(ROOF) * (1 - drum) * (Y < np.interp(X, [560, 690, 691, 1020, 1021, 1150], [343, 343, 348.5, 348.5, 345.5, 345.5])) * (1 - np.maximum.reduce([area(p) for p in PEDIMENT])); inner = np.maximum.reduce([area(p) for p in ARCHES]) * main
    # beams stand between the windows: light cones widen upwards; the recessed links are a little darker than wings and centre
    bays = np.array([528, 607, 682, 728, 776, 832, 880, 936, 982, 1024, 1095, 1172]); beam = np.maximum.reduce([np.exp(-((X - b) / (15 + .20 * h)) ** 2) for b in bays]); part = np.interp(X, [523, 688, 691, 777, 780, 933, 936, 1018, 1021, 1178], [1, .98, .84, .84, 1.06, 1.06, .84, .84, .98, 1])
    wall = (.31 + .27 * np.exp(-h / 120) + .24 * beam * np.exp(-h / 190)) * part; side = (.46 + .26 * np.exp(-h / 60)); e = np.where((X > 523.5) & (X < 1178.5), wall, side); crest = ((Y < np.interp(X, [523, 690, 776, 856, 936, 1020, 1178], [342, 342, 350, 304, 350, 345, 345]))) * (1 - roof) * (1 - drum); e = np.where(crest > .5, .34, e)
    e = e * (1 - roof) + .09 * roof; cup = drum * main * (Y < 344); e = np.where(cup > .3, .30 + .26 * ss(238, 330, Y), e); v = ndi.gaussian_filter1d(g(lu[..., 0], .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .020 * v, .78, 1.16), 0, .93) * main * (1 - inner)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 247 / np.maximum(q[..., :1], 1)))(c * k + b); fl = warm([1.16, .97, .66], [10, 5, 0]); fl = np.where(cup[..., None] > .3, c * [1.30, 1.22, .92] + [16, 13, 4], fl)
    mid = np.maximum.reduce([np.exp(-((X - x) / 24) ** 2 - ((Y - 532) / 34) ** 2) for x in MIDS]); door = area([(840, 529), (866, 529), (866, 574), (840, 574)]); inn = inner * (.46 + .36 * mid) * (1 - .5 * door); inrgb = c * (1.22 * (lu / 120 + .03) ** -.25) * [1.16, .94, .58] + [14, 8, 2]; inrgb[..., 1] = np.minimum(inrgb[..., 1], .82 * inrgb[..., 0])
    foot = np.where((X > 390) & (X < 1328), 578., 588.); d = np.clip(Y - foot, 0, None); near = pl['front'] * (1 - (water > .5)); flat = near * (Y > foot - 1); span = ss(330, 430, X) * ss(1390, 1290, X); before = np.maximum.reduce([area(p) for p in BEFORE]); obj = near * np.maximum(Y <= foot - 1, before); flat = flat * (1 - before); gr = (1 - np.exp(-1.2 * (.50 * np.exp(-d / 16) + .20 * np.exp(-d / 60)) * span)) * flat; rim = np.clip(g(main * 1., 1.6) * obj, 0, 1) * .35      # statues and cones before the front get only a lit edge
    hedge = pl['back'] * .30 * (np.exp(-np.clip(391 - X, 0, None) / 60) * (X < 391) + np.exp(-np.clip(X - 1327, 0, None) / 60) * (X > 1327))
    parts = [(inn, inrgb), (f, fl), (hedge, warm([1.24, 1.02, .68], [8, 4, 0])), (gr, warm([1.24, 1.02, .70], [10, 5, 0])), (rim, warm([1.4, 1.15, .78], [14, 8, 2]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    frame = np.clip(1.9 * g(ndi.grey_dilation(lit, (3, 3)), .8), 0, 1) * ss(60, 30, lu[..., 0]); a = np.minimum(tot, .95) * (1 - .4 * frame) * (1 - .85 * w) * al
    # lit front mirrored in the basin; the far shore is the foot of the palace
    pre = rgb * (1 - w)[..., None] + lit[..., None] * np.array([255., 205, 135]); wob = 2.2 * g(np.random.default_rng(9750).standard_normal((H, W)), (.8, 7)) * 6; my = 2 * 579 - Y + 3 * wob; mir = np.dstack([ndi.map_coordinates(g(pre[..., i] * main, (2.4, 1.2)), [my, X - .5 + wob], order=1) for i in range(3)]); lw = lu[..., 0]; rip = np.clip(1 + (g(lw, .5) - g(lw, (5, 14))) / 45, .6, 1.35); s = mir.max(2) / 255. * rip; ra = np.clip(.95 * s, 0, .62) * (water > .5); rc = mir / np.maximum(mir.max(2, keepdims=True), 1e-3) * 208
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; wt = (water > .5)[..., None]; rgb = np.where(wt, rc, rgb); a = np.where(wt[..., 0], ra, a); a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .12 * g(inn, 10); fh = .05 * g(f, 14) + .07 * g(f, 46); ga = 1 - (1 - wn) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 210, 150]) / s, ga * 255]); return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/bialystok-palac-branickich')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    from repair_bialystok_base_v2 import build as v2
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl, v2()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))

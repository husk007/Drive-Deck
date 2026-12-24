#!/usr/bin/env python3
"""Zabrze water tower LIGHT: windows of the plinth, dormer and cafe bay, glazed lift shaft with stairs, five park lamps, floodlight on the brick piers, pools of light, soft glow. Registered to BASE V2.

Small wall fittings at the foot of the upper piers are visible in the photo by Gabriel Wilk; the arrangement of the light itself is the project's own, because no openable night photo was found.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_zabrze_base_v2 as R

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# name, evening level, outline on the photo, luminance ramp that keeps bars and mullions dark
WIN = [('u_l1', .88, box(229, 866, 246, 909)), ('u_l2', 0, box(259, 862, 280, 905)), ('u_l3', .84, box(292, 857, 311, 901)), ('u_r1', .90, box(441, 856, 462, 900)), ('u_r2', .90, box(476, 860, 499, 904)), ('u_r3', 0, box(514, 862, 535, 905)),
       ('m_l1', 0, box(231, 957, 246, 1012)), ('m_l2', .86, box(258, 952, 281, 1009)), ('m_l3', .86, box(291, 950, 309, 1007)), ('m_r1', .82, box(442, 951, 458, 1006)), ('m_r2', .82, box(466, 951, 481, 1006)), ('m_r3', 0, box(494, 951, 509, 1007)), ('m_r4', .80, box(517, 951, 532, 1008)),
       ('g_l1', .78, box(229, 1051, 244, 1097)), ('g_l2', 0, box(261, 1050, 276, 1096)), ('g_l3', 0, box(294, 1049, 309, 1095)), ('g_r', .84, box(453, 1047, 474, 1094)), ('oculus', .80, [(514 + 11 * np.cos(a), 1057 + 9 * np.sin(a)) for a in np.linspace(0, 6.28, 24)]), ('door', .80, [(497, 1100), (503, 1092), (514, 1088), (525, 1093), (530, 1102), (530, 1157), (497, 1157)]),
       ('dormer', .70, [(238.5, 254), (296, 230), (296, 274.5), (239, 294)]), ('cafe_bay', .72, [(228, 452), (275, 440), (275, 499), (228, 511)]),
       ('bridge', .74, [(641, 391), (708, 372), (708, 541), (662, 551), (679, 534), (640, 466)]), ('shaft', .84, [(710, 344), (906, 288), (902, 860), (901.5, 1157), (708, 1157)]), ('annex', .80, [(640, 879), (706.5, 873), (706.5, 1157), (640, 1157)])]
GLASS = ('bridge', 'shaft', 'annex')
P = lambda p: [R.P(*q) for q in p]
CENTRES = [(x, f - h + 15 * h / 212.) for x, f, h in R.LAMPS]
FITTINGS = [(190, 660), (230, 827), (540, 822), (374, 622), (582, 655)]


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front = pl['main'], pl['front']; w, lit, per, gz = np.zeros((H, W)), np.zeros((H, W)), {}, np.zeros((H, W))
    for n, v, p in WIN:
        q = P(p); a = area(q) * main * (1 - front); gl = n in GLASS; red = c[..., 0] - c[..., 2]
        a = a * (ss(46, 74, lu) * (.16 + .80 * ss(100, 188, lu)) if gl else ss(48, 20, red));      # behind the glass the pale stairs and landings are lit, the rest stays dim
        w = np.maximum(w, a); lit = np.maximum(lit, a * v * (.7 if gl else 1)); gz = np.maximum(gz, area(q) if gl else 0); x, y = [z[0] for z in q], [z[1] for z in q]; per[n] = dict(level=v, bbox_xyxy=[int(np.floor(min(x))), int(min(y)) - 1, int(np.floor(max(x))), int(max(y)) + 2], mask_pixels=int((a > .5).sum()))
    lm = [area(R.glass(i)) * front * ss(110, 160, lu) for i in range(len(R.LAMPS))]; l = np.maximum.reduce(lm)
    brick = main * ss(14, 34, g(c[..., 0] - c[..., 2], .8)) * (1 - gz); hp = lu - g(lu, 1.6); py = (Y - R.OY) / R.S; px = (X - R.OX) / R.S                       # photo coordinates
    roofline = np.interp(px, [195, 345, 392, 463, 580, 640], [845, 815, 810, 806, 842, 850]); up = np.clip(roofline - py, 0, None); lo = np.clip(1157 - py, 0, None); soft = np.where((px < 196) | ((px > 345) & (px < 393)) | (px > 579), 80., 2.5); upper = np.clip((roofline - py + soft) / (2 * soft), 0, 1); upper = upper * upper * (3 - 2 * upper)      # piers run through, only the set-back walls end at the low roof
    e = upper * (.17 + .60 * np.exp(-up / 190)) + (1 - upper) * (.19 + .46 * np.exp(-lo / 90)); e = e * (.86 + .14 * np.cos((px - 368) / 46.)) * np.clip(1 + .016 * hp, .6, 1.3) * brick
    tank = main * (1 - brick) * (1 - gz); under = np.interp(px, [118, 372, 640, 690], [462, 392, 448, 540]); e = np.maximum(e, tank * np.where(py > under, .30 * np.exp(-np.clip(py - under, 0, None) / 300.) * ss(14, 40, lu), .05)); side = main * (px > 903) * (py > 257); e = np.maximum(e, side * .10); e = np.clip(e, 0, .86)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); wl = np.where((brick > .3)[..., None], warm([1.34, 1.06, .74], [10, 5, 1]), warm([1.25, 1.10, .84], [14, 10, 6]))
    pool = sum(np.exp(-(((X - x) / (.9 * h0 + 26)) ** 2 + ((Y - f) / (.085 * h0 + 5)) ** 2)) for x, f, h0 in R.LAMPS) + 1.0 * np.exp(-(((X - 662) / 230) ** 4 + ((Y - 852) / 14) ** 2)) + 1.2 * np.exp(-(((X - 990) / 120) ** 4 + ((Y - 852) / 17) ** 2)); post = front * (Y < R.HB - 1); near = np.maximum.reduce([(abs(X - x) < 3 + .05 * h0) * (Y < f + 1) * (Y > f - h0 * .9) * 1. for x, f, h0 in R.LAMPS]) * ss(112, 92, lu); post = np.maximum(post, near * front)
    gr = front * (1 - post) * (1 - np.exp(-(.72 * pool + .04))) + post * .24 * (1 - ss(0, 1, l)); hedge = ex['hedge'] * np.clip(sum(.30 * np.exp(-((X - x) / (.6 * h0 + 20)) ** 2) for x, f, h0 in R.LAMPS), 0, .4)
    parts = [(e, wl), (hedge, warm([1.35, 1.25, .8], [6, 4, 2])), (gr, warm([1.20, 1.05, .74], [10, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14) + .05 * g(lit, 40); lg = sum(.34 * np.exp(-np.hypot(X - x, Y - y) / (1.5 + 8 * h0 / 226)) + .085 * np.exp(-np.hypot(X - x, Y - y) / (7 + 34 * h0 / 226)) for (x, y), (_, _, h0) in zip(CENTRES, R.LAMPS)); fh = .05 * g(e, 9) + .06 * g(e, 36); ft = sum(.42 * np.exp(-np.hypot(X - R.P(x, y)[0], Y - R.P(x, y)[1]) / 2.4) for x, y in FITTINGS)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)) * (1 - np.clip(ft, 0, .6)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg + ft, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 200, 136] + (lg + ft)[..., None] * [255, 216, 154]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/zabrze-wieza-cisnien')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; assert not [1 for i, p in enumerate(b) for q in b[:i] if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]], 'window boxes must not overlap'
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'lamp_{i + 1}': dict(center_xy=[round(CENTRES[i][0], 1), round(CENTRES[i][1], 1)], foot_xy=list(R.LAMPS[i][:2]), mask_pixels=int((m > .5).sum())) for i, m in enumerate(lm)}, 'wall_fittings': [[round(v, 1) for v in R.P(*q)] for q in FITTINGS], 'surface_alpha_max': int(sf[..., 3].max())}))

#!/usr/bin/env python3
"""Sopot pier LIGHT: windows of the pavilion, lighthouse, spa house and villas, promenade lamps, tall pier lamp, soft floodlight, reflections of the lamps on the sea. Registered to BASE V2.

Globe lamps follow photos of the pier and the spa square (reference only). The arrangement of the light itself is the project's own, because no openable night photo of this view was found.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_sopot_base_v2 as R

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
arch = lambda x0, x1, y0, y1, r=.5: [(x0, y1)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), y0 + (x1 - x0) * r - (x1 - x0) * r * np.sin(t)) for t in np.linspace(0, np.pi, 16)] + [(x1, y1)]
# name, evening level, outline in the frame
WIN = [(f'pav_l{i}', v, arch(a, b, 549, 583, .22)) for i, (a, b, v) in enumerate([(683, 708, .84), (715, 739, .88), (745, 771, .90), (777, 804, .86), (811, 823, .80)])] + [(f'pav_m{i}', v, arch(a, b, 547, 583, .4)) for i, (a, b, v) in enumerate([(858, 880, .86), (885, 906, .90), (910, 933, .88), (937, 954, .84)])]
WIN += [('hall_l', .92, arch(973, 1012, 532, 583)), ('door_l', .86, arch(1025, 1039, 540, 583)), ('door', .94, arch(1044, 1076, 536, 591, .35)), ('door_r', .86, arch(1082, 1097, 540, 583)), ('hall_r', .92, arch(1112, 1156, 530, 583)), ('lunette', .80, arch(1043, 1075, 496, 515)), ('eye_l', 0, arch(734, 754, 517, 527, .4)), ('eye_m', .70, arch(908, 935, 514, 524, .35)), ('eye_r', 0, arch(1241, 1274, 508, 519, .3))]
WIN += [(f'pav_r{i}', v, arch(a, b, 543, 582, .4)) for i, (a, b, v) in enumerate([(1181, 1206, .90), (1212, 1238, .88), (1244, 1268, .90), (1275, 1301, .86), (1306, 1335, .88)])] + [('pav_side', .66, box(1348, 543, 1395, 583))]
WIN += [('gallery_1', .90, arch(832, 855, 330, 351)), ('gallery_2', .90, arch(862, 871, 330, 349)), ('gallery_3', .84, arch(873, 888, 329, 351)), ('shaft_1', .70, arch(840, 850, 385, 404)), ('turret_1', .74, arch(829, 839, 476, 493)), ('turret_2', .74, arch(847, 854, 477, 493))]
BEACON = (856.3, 238.)                                                    # open cupola under the dark cap
HOTEL = [(1158, 384), (1366, 384), (1392, 362), (1480, 362), (1524, 392), (1672, 376), (1672, 478), (1575, 516), (1462, 517), (1400, 545), (1398, 526), (1322, 486), (1212, 494), (1166, 470)]


def small(c, back):
    """Blue panes of the spa house and the villas, grouped into window boxes."""
    lu = c @ L; pane = (c[..., 2] > c[..., 0] - 6) & (lu < 128) & (back > .5) & ((area(HOTEL) > .5) | ((X < 676) & (Y > 503) & (Y < 583))); clr = area([(1404, 322), (1504, 322), (1504, 345), (1404, 345)]) > .5; pane |= clr & (lu < 130) & (c[..., 2] > c[..., 0] - 4)
    lab, _ = ndi.label(ndi.binary_closing(pane, np.ones((3, 4)))); out = []
    for b in ndi.find_objects(lab):
        h, w = b[0].stop - b[0].start, b[1].stop - b[1].start
        if pane[b].sum() >= 14 and h >= 5 and w >= 3 and h < 48 and w < 40: out.append([b[1].start, b[0].start, b[1].stop, b[0].stop])
    hit = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]; go = True
    while go:
        go = False
        for i in range(len(out)):
            j = next((j for j in range(i + 1, len(out)) if hit(out[i], out[j])), None)
            if j is not None: p, q = out[i], out.pop(j); out[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]; go = True; break
    rng = np.random.default_rng(91); return pane, [((f'spa_{i}' if b[0] > 1158 else f'villa_{i}'), float(round(rng.uniform(.62, .88), 2)) if rng.random() < (.62 if b[0] > 1158 else .5) else 0., b) for i, b in enumerate(sorted(out))]


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; back, main, front = (pl[k] for k in ('back', 'main', 'front')); w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, v, p in WIN:
        a = area(p) * main * (1 - front) * ss(196, 146, lu); w = np.maximum(w, a); lit = np.maximum(lit, a * v); x, y = [q[0] for q in p], [q[1] for q in p]; per[n] = dict(level=v, bbox_xyxy=[int(np.floor(min(x))), int(min(y)) - 1, int(np.floor(max(x))), int(max(y)) + 1], mask_pixels=int((a > .5).sum()))
    pane, sm = small(c, back); soft = np.clip(g(ndi.binary_closing(pane, np.ones((2, 2))) * 1., .45) * 1.25, 0, .95)
    for n, v, (x0, y0, x1, y1) in sm: a = np.zeros((H, W)); a[y0:y1, x0:x1] = soft[y0:y1, x0:x1]; a = a * back; w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[x0, y0, x1, y1], mask_pixels=int((a > .5).sum()))
    G = R.globes(); lm = [np.clip(r - .35 - np.hypot(X + .5 - x, Y + .5 - y) + .5, 0, 1) * front * ss(130, 172, lu) for x, y, r in G]; l = np.maximum.reduce(lm)
    red = c[..., 0] - c[..., 2]; hp = np.clip(1 + .014 * (lu - g(lu, 1.6)), .6, 1.3); roof = ss(48, 64, g(red, .8)); tower = main * area([(816, 180), (896, 180), (896, 594), (822, 594)]); pav = main * (1 - tower)
    e = tower * (.30 + .46 * np.exp(-np.clip(590 - Y, 0, None) / 90.) + .30 * np.exp(-np.abs(Y - 372) / 40.)) * (1 - .35 * ss(866, 872, X)) * (1 - .5 * ss(330, 250, Y)); e = np.maximum(e, pav * (.40 * np.exp(-np.clip(592 - Y, 0, None) / 46.) + .06) * (1 - .55 * roof)); hot = back * area(HOTEL); e = np.maximum(e, hot * (1 - .75 * roof) * (.13 + .30 * np.exp(-np.clip(520 - Y, 0, None) / 60.))); e = np.maximum(e, back * area([(106, 366), (144, 366), (144, 480), (106, 480)]) * .30); e = np.clip(e * hp, 0, .84)
    warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b); wl = warm([1.12, .98, .74], [6, 3, 0])
    pool = sum(np.exp(-(((X - x) / 58) ** 2 + ((Y - 607) / 15.) ** 2)) for x, _, _ in R.LAMPS); land = front * (1 - ex['sea']) * (1 - ex['deck']); gr = land * (1 - np.exp(-(.62 * pool + .10 * np.exp(-((Y - 612) / 26.) ** 2))))
    bx, by, _ = G[-1]; d = np.hypot(X - bx, (Y - by) * .62); deck = ex['deck'] * front * (ex['lamp'] <= .02) * np.clip(1.0 * np.exp(-d / 260.), 0, .8) * ss(30, 78, lu) * (1 - .82 * ss(590, 700, Y)); post = (ex['lamp'] > .02) * .30
    # sea: broken columns of light below every lamp and window front
    rip = ss(-.2, 1.6, (lu - g(lu, (3, 9))) / 7.); sh = np.clip((Y - 700) / 60., 0, 1); col = sum(.34 * np.exp(-((X - x) / (3.5 + .035 * np.clip(Y - 690, 0, None) * 2)) ** 2) for x, _, _ in R.LAMPS) + .10 * np.exp(-((X - 1030) / 210.) ** 4); big = .75 * np.exp(-((X - bx + 20) / (16 + .05 * np.clip(Y - 700, 0, None))) ** 2) * ss(735, 860, Y); sea = ex['sea'] * front * np.clip((col * np.exp(-np.clip(Y - 700, 0, None) / 95.) + big * .6) * (.25 + 1.3 * rip) * (.45 + .55 * sh), 0, .7)
    parts = [(e, wl), (gr, warm([1.18, 1.03, .72], [10, 6, 0])), (deck, warm([1.10, .93, .64], [10, 5, 0])), (post, warm([1.0, .92, .74], [2, 1, 0])), (sea, np.broadcast_to(np.array([236., 186., 112.]), c.shape))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: a = np.nan_to_num(a); rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .08 * g(lit, 14) + .05 * g(lit, 40); lg = sum((.42 * np.exp(-np.hypot(X - x, Y - y) / (1.2 + .55 * r)) + .10 * np.exp(-np.hypot(X - x, Y - y) / (5 + 3.0 * r))) for x, y, r in G); fh = .05 * g(e, 9) + .06 * g(e, 36); ft = .75 * np.exp(-np.hypot(X - BEACON[0], Y - BEACON[1]) / 3.6) + .16 * np.exp(-np.hypot(X - BEACON[0], Y - BEACON[1]) / 22.)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)) * (1 - np.clip(ft, 0, .85)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg + ft, 1e-6)[..., None]
    glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 200, 136] + (lg + ft)[..., None] * [255, 220, 162]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/sopot-molo')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(i, j) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]]; assert not bad, [(list(per)[i], list(per)[j]) for i, j in bad]
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    names = [f'promenade_{i // 2 + 1}_{"lr"[i % 2]}' for i in range(2 * len(R.LAMPS))] + ['pier']
    print(json.dumps({'windows': per, 'lamps': {n: dict(center_xy=[round(q[0], 1), round(q[1], 1)], mask_pixels=int((m > .5).sum())) for n, q, m in zip(names, R.globes(), lm)}, 'beacon_xy': list(BEACON), 'surface_alpha_max': int(sf[..., 3].max())}))

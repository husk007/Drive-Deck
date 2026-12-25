#!/usr/bin/env python3
"""Opole town hall LIGHT: panes without bars found by colour in every storey, warm floodlight on the tower and the walls, lit arcades, a weak beam on the monument, light on the paving, soft glow. Registered to BASE V2.

The arrangement is the project's own (no openable night photo of this side was found): tower brightest, arcades warm, wings weaker towards the eaves, spire dark. No lamp stands in the frame, so there is no lamps_mask.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_wroclaw_light import H, L, W, X, Y, area, ss
import repair_opole_base_v2 as R

# openings of the arcades: x0, x1, crown row, foot row at x0 and x1
FRONT = [(266, 292, 786.5, 858, 858), (304, 331, 784, 859, 859), (345.5, 373.5, 781.5, 860, 860), (388, 420, 780, 861, 861), (441, 480, 777.5, 862, 862), (496.5, 534, 775, 863, 863), (554, 602, 773, 864, 864), (622.5, 666.5, 771, 865, 865), (687, 727, 768.5, 866, 866), (747.5, 794.5, 766, 866, 866), (811, 858, 763, 866, 866), (1033.5, 1087, 757, 868, 868), (1114, 1176, 754, 871, 871), (1208, 1277.5, 750, 874, 874)]
SIDE = [(1374.5, 1401.5, 753, 879, 878), (1410.5, 1437.5, 759, 877.5, 876.5), (1439, 1464.5, 763, 876, 874.5), (1466, 1488.5, 766, 874.5, 873.5), (1494.5, 1517, 770, 872.5, 870.5), (1518, 1538.5, 774, 870, 868), (1539.5, 1552.5, 777, 867.5, 866)]
arch = lambda x0, x1, top, f0, f1: [(x0, f0)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * np.cos(t), top + (x1 - x0) * .52 * (1 - np.sin(t))) for t in np.linspace(0, np.pi, 24)] + [(x1, f1)]
ARCHES = [arch(*a) for a in FRONT + SIDE]
WOOD = [(1073.5, 1087, 774, 832), (1155.5, 1175, 772, 832), (1244.5, 1277, 770, 833)]                      # casements behind the last three front arches
# side face: past the deep reveals only a narrow strip of glass is seen; two rows measured, the upper one repeated with its storey
STRIP = [(1380.5, 1384.8, 513, 566), (1413.5, 1417.4, 536, 583), (1441.4, 1444.8, 551, 595), (1467.4, 1470.6, 564, 606), (1497.4, 1500.4, 580, 620), (1519.4, 1522.4, 593, 630), (1540.4, 1542.6, 603, 640)]
STRIP_LOW = [(1380.5, 1384.8, 640, 703), (1413.5, 1417.4, 651, 711), (1441.4, 1444.8, 659, 717), (1467.4, 1470.6, 669, 724), (1497.4, 1500.4, 679, 730), (1519.4, 1522.4, 685, 735), (1540.4, 1542.6, 691, 738)]
level = lambda i, p, seed: round(.58 + .22 * ((i * 7919 + seed) % 97) / 97, 2) if ((i * 104729 + 31 * seed) % 1009) / 1009 < p else 0


def windows(c, pl):
    """Glass is neutral or bluish and darker than the painted bars; walls, reveals and pipes are warm or lie outside the window size."""
    lu = c @ L; g = lambda v: ndi.gaussian_filter(v, .45); warm = g(c[..., 0] - c[..., 2]); hall = (pl['main'] > 0) & (Y > 260) & (Y < 742) & (X < 1300) & ~((X > 420) & (X < 645) & (Y < np.where(X < 534, 600, 455))); pipes = (abs(X - 537) < 6) | (abs(X - 872) < 5) 
    dark = (warm < 17) & (lu < 168); tw = (X > 433) & (X < 533.5); dark = np.where(tw, (warm < 40) & (lu < 105) & (Y > 600), dark); m = np.zeros((H, W)); per = {}; lit = np.zeros((H, W)); n = 0
    far = (pl['back'] > 0) & (Y > 636) & (Y < 790) & (lu < 112) & (warm < 24)
    for zone, d, p, tag in ((hall, dark & hall & ~pipes, .40, 'hall'), (far, far, .5, 'far')):
        d = ndi.binary_opening(d, np.ones((2, 2))) if tag == 'far' else ndi.binary_opening(d, np.ones((3, 1))); lab, k = ndi.label(ndi.binary_closing(np.pad(d, 9), np.ones((7, 7)))[9:-9, 9:-9]); obj = ndi.find_objects(lab)
        for i, s in enumerate(obj):
            h, w = s[0].stop - s[0].start, s[1].stop - s[1].start; own = d & (lab == i + 1); fill = own.sum() / (h * w)
            if not ((12 if tag == 'far' else 15) <= h <= 76 and (4 if s[1].start < 433 else 6) <= w <= 42 and h > w * .95 and fill > .28 and own.sum() > (24 if tag == 'hall' else 40)): continue
            if s[1].start > 960 and s[1].stop < 1004 and s[0].start > 630: continue                       # half hidden behind the rider's cloak
            v = level(n, p, 5 if tag == 'hall' else 11); own[s[0].stop - (3 if h > 24 else 2):] = 0; a = np.clip(1.5 * ndi.gaussian_filter(own[s].astype(float), .4), 0, 1) * own[s]; m[s] = np.maximum(m[s], a); lit[s] = np.maximum(lit[s], a * v); per[f'{tag}_{n + 1}'] = dict(level=v, bbox_xyxy=[s[1].start, s[0].start, s[1].stop, s[0].stop], mask_pixels=int((a > .5).sum())); n += 1      # last rows are the shadow of the sill
    for i, (x0, x1, y0, y1) in enumerate(WOOD):
        s = np.s_[y0:y1, int(x0):int(x1)]; a = np.zeros((H, W)); a[s] = ss(84, 66, lu[s]) * (abs(Y[s] - (y0 + 21)) > 2.2) * ss(27, 17, g(c[..., 0] - c[..., 2]))[s]; a = a * pl['main'] * area(ARCHES[11 + i]); m = np.maximum(m, a); lit = np.maximum(lit, .72 * a); per[f'arcade_{i + 1}'] = dict(level=.72, bbox_xyxy=[int(x0), y0, int(x1), y1], mask_pixels=int((a > .5).sum()))
    for x0, x1, y0, y1, k in [q + (0,) for q in STRIP_LOW] + [q + (k,) for k in (0, 1, 2) for q in STRIP]:
        q = k * (R.line(R.TALL, 'A', x0) - R.line(R.TALL, 'B', x0)); y0, y1 = y0 - q, y1 - q; sl = .42 * (x1 - x0); a = area([(x0, y0), (x1, y0 + sl), (x1, y1 + sl), (x0, y1)]) * ss(172, 148, lu); v = level(n, .36, 5); m = np.maximum(m, a); lit = np.maximum(lit, a * v); per[f'side_{n + 1}'] = dict(level=v, bbox_xyxy=[int(x0) - 1, int(y0) - 1, int(x1) + 2, int(y1 + sl) + 2], mask_pixels=int((a > .5).sum())); n += 1
    keep = pl['main'] + pl['back']; return m * keep, lit * keep, per


def build(base, pl):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; w, lit, per = windows(c, pl); inner = np.maximum.reduce([area(p) for p in ARCHES]) * pl['main']; foot = np.interp(X, *R.FOOT); g = ndi.gaussian_filter
    top = np.where(X < 433.5, R.line(R.LOW, 'B', X) - (R.line(R.LOW, 'A', X) - R.line(R.LOW, 'B', X)), R.line(R.TALL, 'B', X) - 2 * (R.line(R.TALL, 'A', X) - R.line(R.TALL, 'B', X))); h = np.clip((foot - Y) / np.maximum(foot - top, 1), 0, 1.2)
    # walls: beams from the paving, one between every two arches, weaker towards the eaves; side face in half shade
    beam = 1 + .16 * np.cos((np.interp(X, [f[0] for f in FRONT[:11]] + [933] + [f[0] for f in FRONT[11:]] + [1300, 1362], np.arange(17.))) * 2 * np.pi) * ss(1., .2, h)
    wall = (.22 + .50 * np.exp(-(h / .52) ** 1.5)) * beam * np.where(X > 1362, np.interp(X, [1362, 1565], [.62, .42]), 1)
    tw = pl['main'] * (((X < 660) & (X > 420) & (Y < np.where(X < 535, 600, np.minimum(top, 600))))); climb = .34 + .44 * np.exp(-((Y - 330) / 135) ** 2) + .20 * np.exp(-((Y - 235) / 55) ** 2) + .12 * np.exp(-((Y - 165) / 40) ** 2); right = np.where(Y > 270 + .30 * (X - 535), X > 535.5, X > 556); tower = climb * np.where(right, .74, 1.) * ss(108, 124, Y)
    e = np.where(tw > 0, tower, wall) * (1 - .92 * inner); v = ndi.gaussian_filter1d(g(lu, .7), 1.2, axis=0, order=1); f = np.clip(e * np.clip(1 + .02 * v, .76, 1.18), 0, .92) * pl['main']; f *= 1 - .8 * ((X > 420) & (X < 660) & (Y < 119))
    far = pl['back'] * (.12 + .34 * np.exp(-np.clip(foot - Y, 0, None) / 70)); warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b)
    # arcades: lamps hang under the vaults, brightest behind the crown of each arch
    mid = np.maximum.reduce([np.exp(-((X - (a[0] + a[1]) / 2) / (.42 * (a[1] - a[0]) + 3)) ** 2 - ((Y - a[2] - 18) / 42) ** 2) for a in FRONT + SIDE]); inn = inner * (.42 + .44 * mid) * np.where(X > 1362, .72, 1.) * (1 - .6 * ss(64, 40, g(lu, 1))); ir = c * (1.32 * (np.maximum(lu, 4) / 110)[..., None] ** -.34) * [1.18, .93, .57] + [16, 9, 2]; ir[..., 1] = np.minimum(ir[..., 1], .80 * ir[..., 0]); ir[..., 2] = np.minimum(ir[..., 2], .56 * ir[..., 0])
    # monument: narrow beam from the planters; paving: light out of the arcades and off the walls, shadow behind the plinth and planters
    front = pl['front']; mon = front * (Y < 884) * (X > 845) * (X < 1046) * (Y < foot + 14); ml = mon * (.30 + .18 * np.exp(-((Y - 800) / 60) ** 2)) * np.where(X < 933, 1.15, .82); d = np.clip(Y - foot, 0, None)
    mouth = sum(np.exp(-((X - (a[0] + a[1]) / 2 - .10 * d * np.sign((a[0] + a[1]) / 2 - 760)) / (.5 * (a[1] - a[0]) + 5 + .5 * d)) ** 2) * (.6 if a[0] > 1362 else 1) for a in FRONT + SIDE); hall = ss(60, 420, X + 1.6 * (Y - 860)) * ss(1720, 1560, X); gr = front * (1 - np.clip(mon, 0, 1)) * (1 - np.exp(-(.62 * mouth * np.exp(-d / 26) + .40 * np.exp(-d / 48) + .10) * hall)); obj = front * (Y < foot); gr = np.where(obj > 0, .22 * obj * (1 - mon), gr)
    wl = warm([1.20, 1.0, .64], [10, 6, 0]); wl[..., 1] = np.minimum(wl[..., 1], .87 * wl[..., 0]); parts = [(inn, ir), (f, wl), (far, warm([1.24, 1.02, .68], [8, 4, 0])), (ml, warm([1.42, 1.25, .92], [14, 10, 4])), (gr, warm([1.30, 1.05, .67], [12, 6, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + np.clip(col, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .85 * w) * al; a[a < .012] = 0
    wn = .12 * g(lit, 3) + .05 * g(lit, 11) + .14 * g(inn, 9) + .06 * g(inn, 26); fh = .05 * g(f, 14) + .05 * g(f, 42); ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 204, 136] + fh[..., None] * [255, 208, 146]) / s, ga * 255])
    return w, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/opole-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, per, sf, gl = build(rd('base_reference'), pl)
    for n, v in dict(windows_mask=np.dstack([np.full((H, W, 3), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))

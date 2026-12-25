#!/usr/bin/env python3
"""Tarnow, Town Hall BASE V2. The generated master of 2026-12-06 had a wrong tower, attic and doorway, so town hall, houses, benches and most of the paving come from an openly licensed photograph (repair_tarnow_hall.py).

Photo: MOs810, "Tarnow, Ratusz, 2023", CC BY 4.0, https://commons.wikimedia.org/wiki/File:Tarn%C3%B3w,_Ratusz,_2023.jpg
Our own master of 2026-12-06: arcaded houses at the left edge and the house at the right edge, outside the photo.
Paving at both edges is continued on the measured grid of slabs, stripes and joints of the real square, with the tone of the photo; the concrete planter in front is used three times, where the photo has three.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_tarnow_hall as T
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

C = T.PHOTO.parents[1]
SRC = C / 'tarnow-ratusz-local-intake-c0ddd8da986366f0/master.png'
HALL = [(1030, 1700), (1031, 1674), (1036, 1480), (1043, 1290), (1035, 1263), (1051, 1250), (1053, 1096), (1036, 1082), (1036, 60), (2332, 60), (2332, 985), (2304, 1000), (2307, 1192), (2324, 1212), (2311, 1236), (2312, 1400), (2316, 1600), (2316, 1720), (1030, 1720)]
VERGE = [(560, 1000), (2990, 1000), (2994, 1104), (2951, 1190), (2895, 1290), (2895, 1700), (560, 1700)]
FOOT2 = [(0, 1636), (1030, 1636), (1030.5, 1673), (1240, 1676), (1393, 1666), (1545, 1674), (1622, 1667), (1655, 1692), (1750, 1702), (1900, 1714), (1955, 1720), (2130, 1715), (2316, 1708), (2316.5, 1655), (2372, 1657), (2560, 1666), (2900, 1676), (3344, 1686)]                      # where the square meets the walls, twice the frame size
FOOT = [(x / 2, y / 2) for x, y in FOOT2]
foot = np.interp(np.arange(W) + .5, *zip(*FOOT)).astype(np.float32)[None] * np.ones((H, 1), np.float32)
LAMPS = {'corner': [(1945.5, 1479), (1977, 1479), (1968.5, 1516), (1951.5, 1516)], 'right': [(2334.5, 1518), (2363, 1518), (2356, 1546), (2341, 1546)], 'left': [(994, 1500), (1014, 1500), (1010, 1523), (998, 1523)]}
IRON = {'corner': (1934, 1462, 1990, 1596), 'right': (2311, 1498, 2368, 1574), 'left': (988, 1482, 1040, 1566)}
GLASS = {k: [(x / 2, y / 2) for x, y in v] for k, v in LAMPS.items()}
HEADS = {k: tuple(np.mean(v, 0)) for k, v in GLASS.items()}
# house fronts of the master: corners there and in the frame
LEFT, RIGHT = ([(0, 600), (296, 652), (296, 832), (0, 832)], [(-3, 587), (293, 638), (293, 818), (-3, 818)]), ([(1366, 690), (1529, 686), (1529, 831), (1366, 831)], [(1446, 652), (1673, 641), (1673, 845), (1446, 840)])
# concrete planters: middle of the foot, scale of the one in front
PLANTER = [(1566, 1786), (1580, 1779), (1597, 1764), (1607, 1748), (1612, 1737), (1626, 1732), (1672, 1729.5), (1722, 1732), (1737, 1738), (1741, 1752), (1751, 1767), (1764, 1779), (1777, 1786), (1770, 1793), (1735, 1798), (1672, 1801), (1610, 1798), (1572, 1793)]
POTS = {'left': (455., 852., .80), 'middle': (579., 863.5, .82), 'right': (836., 899.5, 1.)}


def grid():
    """Ground plane from the two directions of the town hall walls: image = G (u, v, 1)."""
    a, b = np.array([-872.33, 1568.46]), np.array([3760.71, 1647.05]); f = 1750 * .64504 * 2; Ki = np.linalg.inv(np.array([[f, 0, 2 * (960 * .64504 + 231.8)], [0, f, 2 * (720 * .64504 + 310.8)], [0, 0, 1]])); n = lambda v: np.linalg.norm(Ki @ np.array([*v, 1.])); return np.column_stack([np.array([*a, 1]) / n(a), np.array([*b, 1]) / n(b), np.array([1952, 1716., 1])])


def slabs(tone):
    """Granite slabs of the square on their measured grid: joints every .0445 across, stripes every .04 along, the wide stripe at u = -.31."""
    y0 = 812; kx, ky = 3, 6; ys, xs = np.mgrid[0:(H - y0) * ky, 0:W * kx].astype(np.float64); xs, ys = (xs + .5) / kx * 2, (y0 + (ys + .5) / ky) * 2; M = np.linalg.inv(grid()); q = M[2, 0] * xs + M[2, 1] * ys + M[2, 2]; u, v = (M[0, 0] * xs + M[0, 1] * ys + M[0, 2]) / q, (M[1, 0] * xs + M[1, 1] * ys + M[1, 2]) / q
    u = u - .043 * (v + .35); v = v - .13 * (u + .3); far = np.clip(1.6 - np.abs(q / q[-1].mean()) / 6, .0, 1); h = lambda *a: (np.sin(sum(np.floor(i) * w for i, w in zip(a, (127.1, 311.7, 74.7)))) * 43758.5453) % 1
    cu, cv = np.where(u > -.305, (u + .262) / .0445, (u + .36) / .041), (v + .665) / .04; fu, fv = cu - np.floor(cu), cv - np.floor(cv); s = cv * 3; fs = s - np.floor(s); g = 1 + .050 * (h(cu, s) - .5) + .03 * (h(cu * 2, s) - .5); o = np.ones(u.shape + (3,)) * tone * g[..., None]
    line = lambda d, w: np.clip(1.15 - np.abs(d) / w, 0, 1)
    near = lambda f: np.minimum(f, 1 - f); o *= (1 - .42 * line(near(fu) * .0445, .0011) - .13 * line(near(fs) * .0133, .0007) - .10 * line(near((cu * 2) % 1) * .022, .0007))[..., None]
    st = line(near(fv) * .04, .0026) * (np.abs(u + .31) > .013); pick = h(np.floor(cu), np.round(cv), 1. * (cv * 0 + 3)); col = np.where((pick < .45)[..., None], [.66, .56, .53], np.where((pick < .75)[..., None], [.62, .64, .66], [.93, .88, .80])); o = o * (1 - st[..., None]) + o * col * st[..., None]; big = line(u + .31, .0042); o = o * (1 - big[..., None]) + o * np.array([.76, .69, .65]) * big[..., None]
    o = o.reshape(H - y0, ky, W, kx, 3).mean((1, 3)); r = np.zeros((H, W, 3), np.float32); r[y0:] = o; return r


def row(m, ma, src, dst):
    M = cv2.getPerspectiveTransform(np.float32(src), np.float32(dst)); k = 3; D = np.diag([k, k, 1.]) @ M; q = np.dstack([m * ma[..., None], ma]).astype(np.float32); q = cv2.warpPerspective(q, D, (W * k, H * k), flags=cv2.INTER_CUBIC).reshape(H, k, W, k, 4).mean((1, 3)); a = q[..., 3].clip(0, 1); return q[..., :3] / np.maximum(q[..., 3:], 1e-3), a


def over(c, al, t, a): n = a + al * (1 - a); return np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c), n


def half(c, a): q = np.dstack([c * a[..., None], a]).astype(np.float32).reshape(H, 2, W, 2, 4).mean((1, 3)); return q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]


def build():
    c2, a2 = T.build(); X2, Y2 = T.X2, T.Y2
    # roof of the white house runs out of the photo: its last columns repeat along the slope
    for y0, y1 in ((1080, 1300),): d = np.clip(X2 - (2950 - (Y2 - 1105) * .165), 0, None) * ((Y2 > y0) & (Y2 < y1) & (X2 < 3010)); q = np.dstack([c2, a2]); q = T.take(q, X2 - 1.9 * d, Y2 + .26 * 1.9 * d * .55); c2, a2 = np.where((d > 0)[..., None], q[..., :3], c2), np.where(d > 0, q[..., 3], a2)
    iron = np.zeros(a2.shape, bool); dark = T.lum(c2)[..., 0] < 104
    for k, (x0, y0, x1, y1) in IRON.items(): iron[y0:y1, x0:x1] |= dark[y0:y1, x0:x1]
    iron &= ~((X2 > 2311) & (Y2 > 1498) & (Y2 < 1514) & (X2 < 2337)); glass2 = np.maximum.reduce([T.pp(q, .4) for q in LAMPS.values()]); lamp2 = np.maximum(ndi.binary_opening(iron, np.ones((2, 2))) * 1., glass2).astype(np.float32); c2 = mix(c2, (T.lum(c2) * .35 + 120) * np.array([1., 1., .95], np.float32), glass2 * (T.lum(c2)[..., 0] > 60) * .7)
    hm = np.maximum(T.pp(HALL), lamp2 * ((X2 < 1040) | (X2 > 2311))); hall, ha = half(c2, a2 * hm); lamp = half(c2, lamp2)[1]; bm = T.pp(VERGE) * (1 - T.pp([(0, 0), (583.5, 0), (583.5, 1882), (0, 1882)])); bc = c2.copy(); hole = lamp2 * ((X2 < 1040) | (X2 > 2311)) > .02
    i = ndi.distance_transform_edt(ndi.binary_dilation(hole, iterations=2), return_distances=False, return_indices=True); bc = np.where(ndi.binary_dilation(hole, iterations=2)[..., None], c2[i[0], i[1]], c2); back, ba = half(bc, a2 * bm)
    # houses outside the photo, from our own master
    m, ma = matte(np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)); m = m.copy(); m[822:833] = m[821:822]; mb = ma * (Y < 832.5)
    lf, la = row(m, mb * (X < 296.5), *LEFT); rt, ra = row(m, mb * (X > 1365.5), *RIGHT)
    calm = lambda v, t: (lum(v) * .30 + v * .70) * t; lf, rt = calm(lf, np.array([.98, .98, .97])), calm(rt, np.array([.98, .98, .97]))
    c, al = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); c, al = over(c, al, back, ba); c, al = over(c, al, rt, ra); c, al = over(c, al, lf, la * (X < 293)); own = np.where(al > 0, 1, 0)
    c, al = over(c, al, hall, ha); own = np.where((ha > .3) | (ha > 0) & (own == 0), 2, own)
    # square
    cn = c2 * np.array([1.10, 1.0, .885], np.float32); cn = (T.lum(cn) * .55 + cn * .45) * np.array([1.012, 1.0, .965], np.float32); ph = half(cn, np.ones_like(a2))[0]; ref = np.median(cn[1770:1870, 1900:2300].reshape(-1, 3), 0); ref = (ref @ T.LUM) * np.array([1.018, 1.0, .955], np.float32); gm = (T.ss(858, 864, Y) * (X > 640) * (X < 1420)).astype(np.float32); lo = cv2.GaussianBlur(ph * gm[..., None], (0, 0), 16) / np.maximum(cv2.GaussianBlur(gm, (0, 0), 16), .02)[..., None]; g = slabs(ref) * (1 + .022 * noise(.8, 1201) + .02 * noise(9, 1202))[..., None]
    le = np.interp(Y, [830, 846, 860, 941], [540, 552, 622, 700]); w = T.ss(0, 46, X - le) * T.ss(1424, 1388, X); w = np.where(Y < 851, np.where((X > 1165) & (X < 1449), T.ss(1449, 1420, X), w), w); flat = T.ss(846, 872, Y)[..., None] * .9; ph = ph * (1 - flat + flat * np.clip(ref / np.maximum(lo, 30), .7, 1.5))
    q = g * (1 - w[..., None]) + ph * w[..., None]; cob = np.clip(np.minimum((X - 512) / 14, (640 - X) / 14), 0, 1) * np.clip((849 - Y) / 3, 0, 1) * (Y > foot); q = mix(q, np.array([138, 132, 122]) * (1 + .11 * noise(.9, 1203)[..., None]), cob * (1 - w))
    st = np.clip(Y + .5 - foot, 0, 1); con = np.exp(-np.clip(Y - foot, 0, None) / 2.2) * np.where(own.max(0)[None] == 2, .16, .22); q = q * (1 - con * (1 - .7 * w))[..., None]; c = mix(c, q, st); al = np.maximum(al, st); own = np.where(st > .5, 3, own)
    # planters, each with its shadow on the paving
    s = np.dstack([ph * 0 + half(cn, np.ones_like(a2))[0], poly([(x / 2, y / 2) for x, y in PLANTER], .3)]); pot = np.zeros((H, W), np.float32); soil = np.zeros((H, W), np.float32)
    for n, (x, y, k) in POTS.items():
        if n == 'right': t = s
        else: f = -1 if n == 'left' else 1; z = s.copy(); z[..., :3] *= z[..., 3:]; z = cv2.GaussianBlur(z, (0, 0), .35); z = cv2.remap(z, np.float32(836 + f * (X - x) / k), np.float32(899.5 + (Y - y) / k), cv2.INTER_CUBIC); t = np.dstack([z[..., :3] / np.maximum(z[..., 3:], 1e-3), z[..., 3].clip(0, 1)])
        sh = np.exp(-((X - x) / (58 * k)) ** 6 - ((Y - y) / (3.6 * k)) ** 2) * .42 * (t[..., 3] < .5) * (n != 'right'); c = c * (1 - sh * st)[..., None]; t = np.dstack([lum(t[..., :3]) * .55 + t[..., :3] * .45, t[..., 3]]); tone = np.array([1.0, .97, .92]); c, _ = over(c, al, t[..., :3] * tone, t[..., 3]); pot = np.maximum(pot, t[..., 3]); e = np.clip(1.25 - ((X - x) / (30.5 * k)) ** 2 - ((Y - (y - 31.6 * k)) / (3.0 * k)) ** 2, 0, 1); soil = np.maximum(soil, np.clip(e * 3, 0, 1)); own = np.where(t[..., 3] > .4, 3, own); al = np.maximum(al, t[..., 3])
    c = mix(c, np.array([86, 74, 60]) * (1 + .16 * noise(.9, 1207)[..., None]), soil * .9)
    al = np.where(Y > 700, 1, al); al = np.where(al < .06, 0, np.where(al > .96, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); own[(al > 0) & (own == 0)] = 1; c = np.clip(c, 3, 236); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    bench = np.maximum.reduce([poly([(x / 2, y / 2) for x, y in p]) for p in (BENCH_A, BENCH_B)]) > .5; step = poly([(x / 2, y / 2) for x, y in STEP]) > .5; street = (own == 3) & (pot < .5) & ~bench & ~step
    return m, own.astype(np.uint8), dict(street=street, pot=pot * (own == 3), soil=soil, bench=bench & (own == 3) & (pot < .5), step=step & (own == 3), lamp=lamp, photo=w * (own == 3))


BENCH_A = [(1250, 1697), (1290, 1694), (1462, 1714), (1462, 1726), (1450, 1754), (1360, 1746), (1262, 1732), (1250, 1710)]
BENCH_B = [(1529, 1727), (1560, 1723), (1614, 1728), (1604, 1750), (1590, 1767), (1545, 1764), (1529, 1738)]
STEP = [(1230, 1672), (1300, 1664), (1350, 1668), (1393, 1664), (1622, 1665), (1656, 1674), (1656, 1692), (1550, 1706), (1350, 1697), (1348, 1682), (1240, 1684)]

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['street']] = [150, 150, 150]; v[ex['pot'] > .5] = [230, 80, 230]; v[ex['bench']] = [250, 240, 60]; v[ex['soil'] > .5] = [90, 60, 30]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

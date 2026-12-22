#!/usr/bin/env python3
"""Mszczonow BASE V3: deterministic repairs on the registered six-niches V2 master.

Only pixels of the project's own illustrations are used (no photograph pixels, no new generation):
1. street fence: bars, spear heads and rails are lifted off the picture (template measured on the intact
   bars of the same fence) and set back at an even pitch; crooked and doubled bars disappear
2. behind the fence: wall, plinth and pillar continued under the former bars; rear churchyard gets a lawn
   (donor: Skierniewice illustration) and a trimmed evergreen hedge (donor: Grodzisk illustration)
3. facade corners: urns replaced by the slender turned pinnacles seen on the reference photographs;
   marble tone and left-to-right shading are measured on the replaced urn
4. outbuildings: smeared dark fragments on the plain rear walls removed
Writes plate.png (picture without the street fence bars, key sky), yard.png (RGBA) and bars.png (RGBA).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_grodzisk_base_v5 import poly, put, KEY, L

H, W = 941, 1672
YY, XX = np.mgrid[0:H, 0:W]
key = lambda c: np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1]) / 246, 0, 1)
# measured bar centres; pitch evened out inside each segment (end bars stay where they were)
LEFT = [168.52, 181.13, 193.48, 206.44, 219.04, 231.06, 243.86, 256.02, 268.11, 280.09, 291.99, 304.03, 315.96, 327.98, 340, 352.05, 364.04, 376.28, 388.76, 401.23, 407.5, 419.92, 432.2, 444.96, 457.08, 469.86, 482.12, 495.01, 507.61, 520.3, 534.04, 546.98, 560, 572.7]
RIGHT = [1102.99, 1115.55, 1128.33, 1141.05, 1153.99, 1166.77, 1179.51, 1192.06, 1204.7, 1217.49, 1229.96, 1242.83, 1254.97, 1267.19, 1279.16, 1289, 1291.11, 1301, 1303.3, 1312.5, 1315.86, 1327, 1339.2, 1351.3, 1363.09, 1374.97, 1387.06, 1399.09, 1411.21, 1423.24, 1435.81, 1447.98, 1460.14, 1472.17, 1484.46, 1496.84, 1509.55]
SMALL_L = [8.29, 18.9, 21, 29.2, 39.11, 49.88, 60, 63, 71.28, 81.86]
SMALL_R = [1591.5, 1597.06, 1607.09, 1617.05, 1627.1, 1632, 1636.61, 1641, 1650, 1653, 1656, 1662.95, 1671.5]
MAIN = dict(top=762, bot=862, rails=((779, 785), (846, 852)), good=(268.11, 280.09, 291.99, 304.03, 315.96, 327.98, 340, 352.05))
SMALL = dict(top=802, bot=865, rails=((818, 824), (855, 865)), good=(39.11, 71.28, 81.86))


def noise(seed, s, amp):
    g = ndi.gaussian_filter(np.random.default_rng(seed).normal(size=(H, W)), s); return (g * amp / g.std())[..., None]


def lift(c, cen, f, x0, x1):
    """picture without bars: gaps bridged along the row, rail rows along the column"""
    o = c.copy(); y0, y1 = f['top'], f['bot'] + 6
    m = np.zeros((H, W), bool); head = f['rails'][0][0]
    for x in cen:
        m[y0:head, max(int(x - 4.2), 0):int(x + 5.2)] = True
        m[head:y1, max(int(x - 3.8), 0):int(x + 4.8)] = True
    rail = np.zeros((H, W), bool)
    for a, b in f['rails']: rail[a:b, x0:x1] = True
    z = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1); m &= z
    X = np.arange(x0, x1)
    for y in range(y0, y1):
        g = ~m[y, x0:x1]
        if not g.any(): continue
        for i in range(3): o[y, x0:x1, i] = np.interp(X, X[g], c[y, x0:x1, i][g])
    for a, b in f['rails']:
        t = ((np.arange(a, b) - a + 1) / (b - a + 1))[:, None, None]
        up = o[a - 3:a, x0:x1].mean(0); dn = o[b:b + 2, x0:x1].mean(0)
        o[a:b, x0:x1] = up * (1 - t) + dn * t
    touched = m | (rail & z)
    return o, touched


def edge(p, e, d, y0, y1, n, depth, over=False):
    for y in range(y0, y1):
        x = e[y]; ins = np.arange(int(x) - 1, int(x) + n + 1) if d > 0 else np.arange(int(x) + 1, int(x) - n - 1, -1)
        far = int(x + d * (n + 1)); tone = np.median(p[y, min(far, far + d * depth):max(far, far + d * depth) + 1], 0)
        cov = np.clip(ins + 1 - x, 0, 1) if d > 0 else np.clip(x - ins, 0, 1)
        blend = np.clip((np.abs(ins + .5 - x) - n + 2) / 2, 0, 1)[:, None]
        out = p[y, int(x) - d * 6].copy() if over else KEY
        p[y, ins] = out * (1 - cov[:, None]) + cov[:, None] * (tone * (1 - blend) + p[y, ins] * blend)
        for k in range(1, 5): p[y, int(x) - 1 - k if d > 0 else int(x) + 1 + k] = out


def template(c, f, keyed):
    R = 7; T = []; C = []; lu = c @ L
    for x in f['good']:
        i = int(round(x - .5)); sl = (slice(f['top'], f['bot']), slice(i - R, i + R + 1)); q = c[sl]
        if keyed: a = 1 - key(q)
        else:
            bg = np.percentile(lu[sl], 75); a = np.clip((bg - lu[sl]) / (bg - 14), 0, 1)
        T.append(ndi.shift(a, (0, i + .5 - x), order=3, mode='nearest'))
    a = np.median(T, 0); r = np.zeros(a.shape[0]); mid = np.r_[0:2, -2:0] + (0 if keyed else 0)
    side = a[:, [0, 1, 2, -3, -2, -1]].min(1)
    for p, q in f['rails']: r[p - f['top']:q - f['top']] = np.clip((side[p - f['top']:q - f['top']] - .1) * 1.15, 0, 1)
    body = np.clip((a - .1) * 1.2, 0, 1); body[:, [0, 1, -2, -1]] = 0
    if keyed: body[846 - f['top']:] = body[846 - f['top'] - 6]  # no key below the lower rail
    for p, q in f['rails']:
        s = slice(p - f['top'], q - f['top']); core = np.clip((a[max(p - f['top'] - 4, 0)] - .1) * 1.2, 0, 1); core[:3] = 0; core[-3:] = 0; body[s] = core
    return body, r


def fence(f, body, r, cen, x0, x1, anchors=()):
    A = np.zeros((H, W)); R = body.shape[1] // 2
    end = f['bot'] - (2 if f is MAIN else 1)
    for n, x in enumerate(cen):
        i = int(round(x - .5)); s = np.clip(ndi.shift(body, (0, x - i - .5), order=1), 0, 1); s = np.clip(s * 1.12, 0, 1)
        a, b = max(i - R, 0), min(i + R + 1, W)
        if b <= a: continue
        ys = slice(f['top'], f['bot']); q = s[:, a - i + R:b - i + R].copy()
        q[end - f['top']:] = 0
        if n in anchors: q[end - f['top']:] = q[end - f['top'] - 8]
        A[ys, a:b] = np.maximum(A[ys, a:b], q)
        if n in anchors:
            A[f['bot']:f['bot'] + 4, a:b] = np.maximum(A[f['bot']:f['bot'] + 4, a:b], q[-1])
            A[f['bot'] + 3:f['bot'] + 5, a + R - 3:a + R + 4] = .85
    cov = np.clip(np.minimum(XX + 1 - x0, x1 - XX), 0, 1)
    rr = np.zeros(H); rr[f['top']:f['bot']] = r
    if f is SMALL: rr[f['bot']:] = 0
    return np.maximum(A, rr[:, None] * cov)


def hedge(don):
    """evergreen donor scaled to the rear of the yard, joined from varied crops with soft seams"""
    im = Image.fromarray(don).crop((1434, 772, 1667, 882)); s = .43
    im = np.array(im.resize((round(im.width * s), 47), Image.LANCZOS)).astype(float)
    rng = np.random.default_rng(21); inner = im[:, 14:98]; w = inner.shape[1]; out = np.zeros((H, W, 4))
    for x0, x1, seed in ((207, 482, 0), (1190, 1502, 5)):
        x = x0
        while x < x1:
            n = int(rng.integers(44, 66)); a = int(rng.integers(0, w - n)); t = inner[:, a:a + n]
            if rng.random() < .5: t = t[:, ::-1]
            n = min(n, x1 - x); t = t[:, :n]; r = np.clip((np.arange(n) + .5) / 9, 0, 1)[None, :, None] if x > x0 else 1
            y = 806 + int(rng.integers(0, 2)); d = out[y:y + 47, x:x + n]; d[:] = d * (1 - r) + t * r; x += n - 9 if n > 9 else n
    a = out[..., 3] / 255; rgb = out[..., :3]
    # calmer, slightly aerial green; low frequency variation hides the repeats
    lu = (rgb @ L)[..., None]; rgb = lu * .28 + rgb * .72; rgb = rgb * np.array([.92, 1.0, 1.18]) * .96 + np.array([10, 13, 12])
    rgb *= 1 + noise(8, (9, 14), .07); a = np.where(YY > 828, np.where((a > 0) | (YY < 851), np.maximum(a, (out[..., 3].max(0) > 0) * 1.), 0), a)
    hole = (a > 0) & (out[..., 3] < 20)
    if hole.any():
        idx = ndi.distance_transform_edt(out[..., 3] < 200, return_distances=False, return_indices=True); rgb[hole] = rgb[idx[0][hole], idx[1][hole]]
    return rgb, a


def pinnacle(c, cx, base):
    """turned pinnacle; half widths read from the reference photographs, shading measured on the old urn"""
    prof = np.array([(60, 3), (75, 15), (92, 24), (108, 23), (120, 17), (127, 20), (131, 33), (138, 33), (146, 23), (165, 20), (178, 27), (187, 38), (199, 37), (213, 25), (235, 20), (250, 26),
                     (258, 50), (273, 50), (283, 39), (330, 39), (341, 48), (368, 52), (388, 45), (400, 28), (406, 39), (416, 39), (425, 28), (440, 31), (452, 51), (466, 54), (474, 47), (500, 55), (525, 69), (540, 82), (550, 84)], float)
    S = 8; top, x0 = 404, int(cx) - 26; hgt = base - top; yy, xx = np.mgrid[0:hgt * S, 0:52 * S] / S
    t = 60 + yy / hgt * 490; hw = np.interp(t, prof[:, 0], prof[:, 1]) / 5 * 1.06
    u = (xx + .5 / S - (cx - x0)) / hw; ins = np.abs(u) <= 1
    dh = np.gradient(ndi.gaussian_filter1d(hw[:, 0], 3), 1 / S)[:, None]
    # urn bowl: mean tone over normalised width
    rows = c[446:452, int(cx) - 9:int(cx) + 10]; tone = np.median(rows, 0) * 1.05; uu = np.linspace(-1, 1, tone.shape[0])
    v = np.stack([np.interp(u, uu, ndi.gaussian_filter1d(tone[:, i], 1.5)) for i in range(3)], -1)
    sh = 1 + .10 * np.tanh(dh * 1.1) - .10 * np.clip(np.abs(u), 0, 1) ** 4
    sh -= .30 * ndi.gaussian_filter1d((np.clip(-dh, 0, 3) / 3), S * .5, axis=0) * (dh < 0)
    ang = np.arcsin(np.clip(u, -1, 1)); flute = np.cos(ang * 11)
    sh += .045 * flute * ((t > 338) & (t < 398)) + .05 * np.cos(ang * 7) * ((t > 478) & (t < 545)) + .09 * np.cos(ang * 5 + .6) * (t < 124)
    v = np.clip(v * sh[..., None], 0, 250); al = ins.astype(float)
    box = lambda q: q.reshape(hgt, S, 52, S, -1).mean((1, 3))
    A = box(al[..., None])[..., 0]; V = box(v * al[..., None]) / np.maximum(A, 1e-6)[..., None]
    o = c.copy(); z = (slice(430, base), slice(int(cx) - 22, int(cx) + 23)); o[z] = KEY
    o[top:base, x0:x0 + 52] = put(o[top:base, x0:x0 + 52], A, V); return o


def build(master, don, sk):
    c = master.copy(); T = {}
    kb, kr = template(c, MAIN, True); sb, sr = template(c, SMALL, False)
    pl, _ = lift(c, LEFT, MAIN, 163, 578); pl, _ = lift(pl, RIGHT, MAIN, 1100, 1516)
    pl, _ = lift(pl, SMALL_L, SMALL, 0, 89); pl, _ = lift(pl, SMALL_R, SMALL, 1591, W)
    # rear walls: plain plaster, vertical tone kept
    for a, b, y0 in ((0, 88, 800), (1592, W, 802)):
        z = (slice(y0, 862), slice(a, b)); q = pl[z]; clean = np.median(q, 1, keepdims=True); g = np.linspace(-1, 1, b - a)[None, :, None]
        ref = c[y0 - 4:y0, a:b].mean(0); ref = ndi.gaussian_filter1d(ref, 9, axis=0); hor = ref - ref.mean(0)
        f = np.clip((np.arange(y0, 862) - y0) / 5, 0, 1)[:, None, None]
        new = ndi.gaussian_filter1d(clean, 5, axis=0) + hor[None] * .8 + noise(3, 1, 1.2)[z]
        pl[z] = q * (1 - f) + new * f
    # open the yard: everything between the outbuilding, the church and the pillars below the sky
    yl = np.where(YY < 803, 483.6, np.where(YY < 813, 483.6 - (YY - 803) * .65, 471.6)); yr = np.where(YY < 803, 1191, np.where(YY < 813, 1191 + (YY - 803) * .75, 1203.4))
    clean_edge = lambda e, d, y0, y1, n, depth=2: edge(pl, e, d, y0, y1, n, depth)
    ground = 851
    openl = (XX >= 216) & (XX < yl - 1) & (YY >= 762) & (YY < 868) | (XX >= 208.5) & (XX < 222) & (YY >= 811) & (YY < 868)
    openr = (XX > yr) & (XX < 1498) & (YY >= 762) & (YY < 868)
    clear = (openl | openr) & (YY < ground); pl[clear] = KEY
    # silhouettes that carried bars: tone from just inside, straight covered edge
    q = pl[798:816, 204:224]; q[key(q) > .12] = KEY
    q = pl[762:803, 182:224]; q[key(q) > .55] = KEY  # impure key between the lifted bars
    for a, b, ref in ((486, 572, slice(746, 760)), (1103, 1189, slice(746, 760))):  # plain shafts: same courses as just above the fence
        t = np.concatenate([pl[ref, a:b][::-1], pl[ref, a:b], pl[ref, a:b][::-1]])[:41]; pl[762:803, a:b] = t
    for a, b, y1 in ((571, 578, 865), (1098, 1105, 865)):  # gate pillar arrises run straight down behind the end bars
        t = np.concatenate([pl[753:761, a:b][::-1], pl[753:761, a:b]]); pl[761:y1, a:b] = np.tile(t, (8, 1, 1))[:y1 - 761]
    # spreading pilaster feet beside the yellow strip, plain plinth course, plaster blot by the portal
    for q, wh in ((((513, 803), (540.5, 803), (536, 812.6), (519.5, 812.6)), (498, 508)), (((1135, 803), (1162.2, 803), (1155.7, 812.6), (1139.4, 812.6)), (1167, 1176))):
        x0, x1 = int(q[0][0]) - 4, int(q[1][0]) + 5; w = np.median(pl[803:813, wh[0]:wh[1]], 1, keepdims=True)
        z = poly((H, W), q)[803:813, x0:x1]; ye = np.broadcast_to(np.median(pl[790:801, x0:x1], 0), (10, x1 - x0, 3)); inner = np.median(pl[790:801, x0 + 10:x1 - 10], (0, 1))
        ye = np.where((ye[..., :1] - ye[..., 2:]) > 60, ye, inner); pl[803:813, x0:x1] = put(w + noise(9, 1, 1)[803:813, x0:x1], z, ye)
    m = np.clip(np.minimum(XX - 505, 536 - XX) / 5, 0, 1)[813:851, 500:540]; pl[813:851, 500:540] = put(pl[813:851, 500:540], m, pl[813:851, 532:572][:, ::-1])
    pl[802:813, 786:795] = pl[791:802, 786:795][::-1]
    pl[803:861, 568:575] = pl[803:861, 561:568][:, ::-1]; pl[803:861, 1101:1108] = pl[803:861, 1108:1115][:, ::-1]
    for e, d, y0, y1, n in ((yl[:, 0], 1, 762, 851, 6), (yr[:, 0], -1, 762, 851, 6), (np.full(H, 209.2), -1, 813, 851, 5)):
        clean_edge(e, d, y0, y1, n)
    t = np.median(pl[813:862, 184:201], 1, keepdims=True); pl[813:862, 181:208] = ndi.gaussian_filter1d(t, 2, axis=0) + noise(5, 1, 1.2)[813:862, 181:208]
    edge(pl, np.full(H, 180.6), -1, 762, 851, 6, 2, True); edge(pl, np.full(H, 180.6), -1, 851, 866, 6, 2); edge(pl, np.full(H, 1498.8), 1, 762, 866, 13, 3)
    q = pl[862:868, 1455:1500]; bad = ndi.binary_dilation(key(q) > .04, iterations=2); q[bad] = np.broadcast_to(np.median(pl[862:868, 1430:1452], 1, keepdims=True), q.shape)[bad]
    yard = np.zeros((H, W, 4)); hr, ha = hedge(don); yard[..., :3] = hr; yard[..., 3] = ha
    # lawn: donor grass foreshortened to the narrow strip seen above the coping
    g = Image.fromarray(sk[848:941, 60:720]).resize((416, 17), Image.LANCZOS); g = np.array(g).astype(float); g = np.hstack([g, g[:, ::-1], g, g[:, ::-1]])[:, :1400]
    gl = np.zeros((H, W, 3)); gl[849:866, 170:1570] = g; lu = (gl @ L)[..., None]; gl = (lu * .25 + gl * .75) * np.array([.86, .93, 1.0]) * .9
    gl *= (.60 + .40 * np.clip((YY - 850.5) / 5, 0, 1))[..., None]  # shade at the hedge foot
    apron = (XX > 470 - (YY - 851) * 1.3) & (XX < 1204 + (YY - 851) * 1.3)
    lawn = (YY >= ground) & (YY < 865) & (XX >= 181) & (XX < 1500) & ~(apron & (YY < 862))
    side = (XX < 575) | (XX >= 1101); lawn &= side
    e = np.clip(YY - 850, 0, 1)
    vis = lawn | (apron & (YY >= ground) & (YY < 862) & side & (XX > 440) & (XX < 1236))
    solid = lawn | ((YY >= 862) & (YY < 869) & (XX >= 181) & (XX < 1500) & side); gl[865:869] = gl[864]; yard[solid, :3] = gl[solid]; yard[solid, 3] = 1
    ap = apron & (YY >= ground - 4) & (YY < 862) & side & (XX > 440) & (XX < 1236); yard[ap, :3] = pl[np.clip(np.minimum(YY, 859 - (YY - 859).clip(0, 3)), 853, 859), XX][ap]; yard[ap, 3] = 1
    # pillar foot and coping stay in the plate, the yard itself leaves it
    keep = (XX < 181) | (XX > 1497)
    pl = np.where((vis & ~keep)[..., None], KEY, pl); hidden = vis & ~keep
    pl = pinnacle(pl, 518.7, 488); pl = pinnacle(pl, 1155.6, 488)
    ink = np.array([17, 19, 19.]); hl = 1 + .5 * np.clip(noise(6, .8, .35), -1, 1)
    even = lambda a, b, n: np.linspace(a, b, n)
    b1 = fence(MAIN, kb, kr, even(168.52, 572.7, 33), 165.2, 575.6, (6, 16, 26)); b2 = fence(MAIN, kb, kr, even(1102.99, 1509.55, 33), 1101, 1513.4, (6, 16, 26))
    s1 = fence(SMALL, sb, sr, even(8.29, 81.86, 8), -5, 88.5); s2 = fence(SMALL, sb, sr, even(1597.06, 1673.9, 8), 1591, W + 5)
    s1[:, 89:] = 0; s2[:, :1590] = 0
    B = np.maximum.reduce([b1, b2, s1, s2]); B = np.where(B < .04, 0, np.where(B > .96, 1, B))
    return pl, yard, np.dstack([np.broadcast_to(ink * hl, (H, W, 3)), B]), hidden


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('master', 'hedge', 'lawn', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); rd = lambda p, m: np.array(Image.open(p).convert(m))
    pl, yard, bars, _ = build(rd(a.master, 'RGB').astype(float), rd(a.hedge, 'RGBA'), rd(a.lawn, 'RGB'))
    u = lambda q: q.round().clip(0, 255).astype(np.uint8)
    Image.fromarray(u(pl)).save(a.out / 'plate.png')
    for n, q in (('yard', yard), ('bars', bars)):
        q = q.copy(); q[..., 3] *= 255; q[q[..., 3] < 1] = 0; Image.fromarray(u(q)).save(a.out / f'{n}.png')
    print(json.dumps({'yard_pixels': int((yard[..., 3] > 0).sum()), 'bar_pixels': int((bars[..., 3] > 0).sum())}))

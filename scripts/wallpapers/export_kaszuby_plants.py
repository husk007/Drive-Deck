#!/usr/bin/env python3
"""Kaszuby SPRING, SUMMER, AUTUMN, WINTER, registered to BASE V2. The project's own master, no outside pixels.

ground_<season>: trees and reeds of the headlands, turf of the slope, and the lupins of Jastrzebia Gora: young leaves in spring, flowers in summer, dry pods in autumn, single dry stems in winter.
crowns_<season>_back: woods and fields of the upland beyond the lake; no single trunk can be made out from here.
The lupins are modelled (florets, stems and palmate leaves, lit like BASE, 5x supersampled); every plant keeps its root point through the year.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import repair_kaszuby_base_v2 as R
from repair_kaszuby_base_v2 import H, L, W, X, Y, g, noise, over, ss

SEASONS = ('spring', 'summer', 'autumn', 'winter'); Q = 5
FLOWER = [((74, 62, 134), (124, 108, 176)), ((84, 62, 134), (138, 110, 174)), ((68, 66, 138), (116, 114, 180)), ((100, 68, 130), (156, 120, 170)), ((78, 58, 124), (128, 100, 166)), ((72, 60, 136), (120, 104, 178))]


def save(v, p): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True); return int((v[..., 3] > 25).sum())


def ell(im, x, y, a, b, ang, col, al=1.):
    """Shaded ellipse on a premultiplied float canvas: lighter towards the upper left."""
    r = int(max(a, b) + 2); x0, y0, x1, y1 = int(x) - r, int(y) - r, int(x) + r + 1, int(y) + r + 1; cx0, cy0, cx1, cy1 = max(x0, 0), max(y0, 0), min(x1, im.shape[1]), min(y1, im.shape[0])
    if cx1 <= cx0 or cy1 <= cy0: return
    yy, xx = np.mgrid[cy0:cy1, cx0:cx1].astype(np.float32); u, v = xx - x, yy - y; c, s = np.cos(ang), np.sin(ang); p, q = (u * c + v * s) / a, (-u * s + v * c) / b; d = np.sqrt(p * p + q * q); m = np.clip((1 - d) * min(a, b) * .8 + .3, 0, 1) * al; lit = 1 + .20 * np.clip(-(u + 1.4 * v) / (a + b), -1, 1) - .16 * d ** 3
    t = im[cy0:cy1, cx0:cx1]; t *= 1 - m[..., None]; t[..., :3] += np.asarray(col, np.float32) * (lit * m)[..., None]; t[..., 3] += m


def stem(im, pts, w, col):
    m = np.zeros(im.shape[:2], np.uint8); cv2.polylines(m, [np.round(np.array(pts) * 8).astype(np.int32)], False, 255, max(1, round(w)), cv2.LINE_AA, 3); m = m.astype(np.float32)[..., None] / 255; im *= 1 - m; im[..., :3] += np.array(col, np.float32) * m; im[..., 3:] += m


def spike(seed, mode):
    """One flowering stem 130 px tall (summer) or the same stem with dry pods (autumn, winter)."""
    r = np.random.default_rng(seed); h, w = 130 * Q, 46 * Q; im = np.zeros((h, w, 4), np.float32); lean, bow = r.normal(0, 7 if mode == 'old' else 2.4) * Q, r.normal(0, 4 if mode == 'old' else 2.) * Q; cx = lambda t: w / 2 + lean * t + bow * np.sin(np.pi * t); cy = lambda t: h - 2 - t * (h - 6 * Q); dry = mode != 'flower'; n = 60
    stem(im, [(cx(t), cy(t)) for t in np.linspace(0, .97, 20)], (1.1 if dry else 1.5) * Q, (118, 94, 62) if dry else (92, 112, 58)); lo, hi = r.uniform(.44, .54), .985; dark, light = (np.array(q, np.float32) for q in FLOWER[r.integers(len(FLOWER))]); items = []
    if dry:
        for i in range(r.integers(15, 24) if mode == 'pod' else r.integers(4, 9)): t = lo + (hi - lo - .04) * r.random(); sd = r.choice([-1, 1]); c = np.array([132, 106, 74]) * r.uniform(.66, 1.18); ell(im, cx(t) + sd * r.uniform(2.2, 4.2) * Q, cy(t) - r.uniform(0, 3) * Q, r.uniform(3.4, 5.4) * Q * (1.1 - .5 * t), 1.05 * Q, -sd * r.uniform(.6, 1.25), c)
        return im
    whorls = 17
    for k in range(whorls):
        f = k / (whorls - 1); t = lo + (hi - lo) * f ** .94; rad = (5.2 * (1 - f) ** .6 + 1.0) * Q * r.uniform(.82, 1.1) * (1 if k else .7); m = 7 if f < .75 else 5; a0 = r.random() * 6.28
        for j in range(m): an = a0 + j * 6.283 / m + r.normal(0, .22); items.append((np.sin(an), k, t, f, rad, np.cos(an)))
    for z, k, t, f, rad, c in sorted(items, key=lambda q: (q[0] > 0, -q[1] if q[0] > 0 else q[1])):
        s = (3.1 * (1 - f) ** .5 + 1.0) * Q * r.uniform(.75, 1.15); x, y = cx(t) + c * rad, cy(t) + (.9 * z - .2) * Q + r.normal(0, .8) * Q; young = ss(.70, 1., f); shade = (.58 + .42 * (z * .5 + .5)) * r.uniform(.80, 1.12) * (1 - .10 * c); d, l = dark * shade * 1.12, light * shade * 1.14; bud = np.array([104, 114, 100]) * shade; d, l = d * (1 - .55 * young) + bud * .55 * young, l * (1 - .6 * young) + bud * .6 * young
        ell(im, x + c * .5 * s, y + .50 * s, s * .78, s * .30, .75 * np.sign(c) * abs(c) ** .5, d * .82); ell(im, x + c * .1 * s, y, s * .70, s * .34, (.35 * c - .15) + r.normal(0, .25), (d + l) / 2); ell(im, x - .1 * s, y - .22 * s, s * .42, s * .24, r.normal(0, .5), l, .9)
        if r.random() < .30: ell(im, x, y - .05 * s, s * .20, s * .16, 0, l * .5 + np.array([206, 198, 214]) * .5 * shade, .7)
    im = np.dstack([g(im[..., i], 1.3) for i in range(4)])
    return im


def leaf(seed, col, wilt=0.):
    """Palmate lupin leaf seen at a slant, 46 px wide."""
    r = np.random.default_rng(seed); s = 48 * Q; im = np.zeros((round(s * .72), s, 4), np.float32); cx, cy = s / 2, s * .40; n = r.integers(9, 13); a0 = r.random(); tilt = r.uniform(.45, .8); stem(im, [(cx, cy), (cx + r.normal(0, 3) * Q, im.shape[0] - 1)], 1.1 * Q, np.array(col) * .72)
    for j in np.argsort(np.sin(a0 + np.arange(n) * 6.283 / n)):
        a = a0 + j * 6.283 / n; ln = s * .21 * r.uniform(.85, 1.1) * (1 - .3 * wilt * r.random()); dx, dy = np.cos(a), np.sin(a) * tilt + .25 * wilt; ang = np.arctan2(dy, dx); k = np.hypot(dx, dy); c = np.array(col, np.float32) * r.uniform(.84, 1.14) * (1.08 - .16 * np.sin(a)); ell(im, cx + dx * ln, cy + dy * ln, ln * k, s * .036 * (1 - .4 * wilt), ang, c); ell(im, cx + dx * ln, cy + dy * ln, ln * k * .86, s * .006, ang, c * 1.22, .6)
    return im


def field(r):
    """Root points of the lupins on the slope, far to near, with their size: 1 = 130 px flower stem."""
    q = np.random.default_rng(612); P = []; patch = noise((22, 90), 613)
    for y in np.arange(728, 1010, 3.0):
        t = np.clip((y - 740) / 200, -.1, 1.35); z = .30 + .62 * max(t, 0); step = 21 * z
        for x in np.arange(-20, W + 20, step):
            xx = x + q.normal(0, step * .6); yy = y + q.normal(0, 2.5); cr = r['crest'][int(np.clip(xx, 0, W - 1))]; p = patch[int(np.clip(yy, 0, H - 1)), int(np.clip(xx, 0, W - 1))]
            if yy > cr + 2 and q.random() < np.clip(.25 + .20 * p, .05, .60): P.append((yy, xx, z * q.uniform(.78, 1.16), int(q.integers(1 << 30))))
    return sorted(P)


def put(o, q, x, y): h, w = q.shape[:2]; x0, y0 = round(x), round(y); a, b, c, d = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H); s = q[b - y0:d - y0, a - x0:c - x0] if c > a and d > b else None; return s is not None and (np.multiply(o[b:d, a:c], 1 - s[..., 3:], out=o[b:d, a:c]), np.add(o[b:d, a:c], s, out=o[b:d, a:c]))


def lupins(P, season):
    o = np.zeros((H, W, 4), np.float32); green = dict(spring=[(112, 150, 66), (126, 160, 76), (98, 138, 60)], summer=[(86, 116, 58), (98, 126, 64), (76, 104, 54)], autumn=[(156, 136, 74), (138, 118, 70), (116, 118, 64), (142, 108, 66)])
    lv = [leaf(900 + i, c, .8 if season == 'autumn' else 0) for i, c in enumerate(green[season] * 4)] if season in green else []; st = {'summer': 'flower', 'autumn': 'pod', 'winter': 'old'}.get(season); sp = [spike(300 + i, st) for i in range(18)] if st else []; cache = {}
    def sized(kind, i, z, flip):
        k = (kind, i, round(z * 24), flip)
        if k not in cache: s = (lv if kind == 'l' else sp)[i]; f = k[2] / 24 / Q; v = cv2.resize(s, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); cache[k] = v[:, ::-1] if flip else v
        return cache[k]
    for y, x, z, seed in P:
        r = np.random.default_rng(seed); near = np.clip((y - 740) / 200, 0, 1); haze = .06 * (1 - near)
        if lv:
            for _ in range(r.integers(5, 9)):
                s = sized('l', int(r.integers(len(lv))), z * r.uniform(.55, .95) * (.62 if season == 'spring' else .8 if season == 'autumn' else 1), int(r.integers(2))); sh = r.uniform(.70, 1.04); up = r.uniform(.0, .34) * 130 * z * (.35 if season == 'spring' else 1); put(o, s * [sh, sh, sh, 1], x + r.normal(0, 15) * z - s.shape[1] / 2, y - up - s.shape[0])
        if sp:
            for _ in range(int(r.choice(4, p=(.52, .32, .12, .04))) if season == 'summer' else int(r.random() < (.40 if season == 'autumn' else .11))):
                i = int(r.integers(len(sp))); s = sized('s', i, z * r.uniform(.66, 1.0) * (.74 if season == 'winter' else 1), int(r.integers(2))); s = np.dstack([s[..., :3] * (1 - haze) + np.array([150, 170, 186]) * haze * s[..., 3:], s[..., 3]]); put(o, s, x + r.normal(0, 9) * z - s.shape[1] / 2, y - s.shape[0])
    a = o[..., 3]; return np.dstack([np.clip(o[..., :3] / np.maximum(a, 1e-3)[..., None], 0, 240), np.clip(a, 0, 1)])


def zones(r):
    F, N = r['far'][..., :3].astype(float), r['near'][..., :3].astype(float); up = r['occ']['back'] * (1 - r['occ']['main']); hd = r['land']; ex = lambda c: g(c[..., 1] - (c[..., 0] + c[..., 2]) / 2, (.8, 1.2)); z = dict(F=F, N=N)
    ef, en, lf, ln = ex(F), ex(N), g(F @ L, (.6, .8)), g(N @ L, (.6, .8)); haze = ss(470, 335, Y); z['field'] = up * r['fields']
    z['leafy_far'] = (up - z['field']).clip(0) * ss(66, 88, lf) * (1 - .5 * haze); z['pine_far'] = (up - z['field'] - z['leafy_far']).clip(0) * (1 - .5 * haze); wood = (hd - r['spit']).clip(0); z['leafy'] = wood * ss(50, 72, ln) * ss(9, 17, en); z['pine'] = wood - z['leafy']; z['reed'] = r['spit']; z['turf'] = r['front']; z['up'] = up; z['wood'] = wood; z['haze'] = haze; return z


def tint(c, col, keep, gain): l = (c @ L)[..., None]; col = np.asarray(col, float); return (c * keep + col / (col @ L)[..., None] * l * gain * (1 - keep)).clip(0, 236)


def mix(a, b, t): return np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]


def blend(parts): w = sum(p[0] for p in parts); return np.dstack([sum(p[0][..., None] * p[1] for p in parts) / np.maximum(w, 1e-4)[..., None], np.clip(w, 0, 1)])


def layers(z, P):
    u, u1, t = ss(-1, 1.2, noise((5, 7), 71)), ss(-1, 1.2, noise((3, 8), 74)), ss(-1, 1, noise((6, 14), 72)); C = lambda *q: np.broadcast_to(np.array(q, float), (H, W, 3)); out = {}
    leaf_ = dict(spring=((134, 168, 74), (156, 178, 98), .28, 1.18), summer=((94, 128, 58), (106, 136, 68), .60, 1.0), autumn=((190, 142, 56), (172, 98, 48), .16, 1.10), winter=((122, 110, 98), (106, 98, 92), .10, .90)); pine = dict(spring=((82, 108, 62), .55, 1.04), summer=((74, 98, 56), .8, 1.0), autumn=((80, 98, 60), .55, .98), winter=((72, 88, 72), .5, .94))
    fld = dict(spring=((134, 160, 74), 1.06), summer=((146, 154, 92), 1.02), autumn=((150, 124, 80), .98), winter=((140, 124, 98), .96)); reed = dict(spring=((146, 160, 80), 1.05), summer=((114, 132, 72), .94), autumn=((186, 150, 84), 1.08), winter=((176, 152, 110), 1.05)); turf = dict(spring=((110, 146, 60), (126, 158, 70), .22, 1.06), summer=((98, 130, 54), (134, 136, 70), .40, .96), autumn=((150, 134, 72), (164, 134, 78), .22, 1.0), winter=((142, 126, 90), (124, 114, 82), .20, .92))
    for s in SEASONS:
        a, b, k, n = leaf_[s]; b_ = blend([(z['leafy_far'] * .9, tint(z['F'], mix(a, b, u1), k, n)), (z['pine_far'] * .8, tint(z['F'], *pine[s])), (z['field'] * .85, tint(z['F'], fld[s][0], .2, fld[s][1]))])
        ta, tb, tk, tn = turf[s]; f = blend([(z['leafy'] * .95, tint(z['N'], mix(a, b, u), k, n)), (z['pine'] * .85, tint(z['N'], *pine[s])), (z['reed'] * .95, tint(z['N'], reed[s][0], .15, reed[s][1])), (z['turf'] * .96, tint(z['N'], mix(ta, tb, t), tk, tn))]); lu = lupins(P, s)
        shade = g(lu[..., 3], (4, 5)) * z['turf']; f[..., :3] *= 1 - .30 * shade[..., None] * (s != 'winter'); f = over(f, lu); b_[..., 3] *= 255; f[..., 3] *= 255; out[s] = (b_, f, lu)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-kaszuby')); ap.add_argument('--anchors', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); r = R.build(); z = zones(r); P = field(r); q = layers(z, P)
    n = {s: [save(b, a.out / f'crowns_{s}_back.png'), save(f, a.out / f'ground_{s}.png')] for s, (b, f, _) in q.items()}; an = []; bx = lambda m: (lambda k: [int(k[1].min()), int(k[0].min()), int(k[1].max()) + 1, int(k[0].max()) + 1])(np.nonzero(m))
    for k, kind, pl in (('leafy_far', 'drzewa liściaste na wysoczyźnie za jeziorem', 'back'), ('pine_far', 'drzewa iglaste na wysoczyźnie za jeziorem', 'back'), ('field', 'pola i łąki za jeziorem', 'back'), ('leafy', 'drzewa liściaste na cyplach', 'main'), ('pine', 'drzewa iglaste na cyplach', 'main'), ('reed', 'szuwar na niskim końcu lewego cypla', 'main'), ('turf', 'darń zbocza', 'front')): m = z[k] > .4; an.append(dict(id=k, kind=kind, plane=pl, bbox_xyxy=bx(m), pixels=int(m.sum())))
    m = q['summer'][2][..., 3] > .4; an.append(dict(id='lupins', kind='łan łubinu na zboczu', plane='front', bbox_xyxy=bx(m), pixels=int(m.sum()), root_points=len(P), method='modelowane kwiatostany i liście, stałe punkty korzeni'))
    if a.anchors: a.anchors.write_text(json.dumps(an, ensure_ascii=False))
    print(json.dumps(dict(px=n, plants=len(P), zones=an), ensure_ascii=False))

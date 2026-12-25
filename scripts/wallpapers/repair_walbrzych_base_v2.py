#!/usr/bin/env python3
"""Walbrzych, Ksiaz Castle BASE V2: local repair of our own master (magenta original of 2026-12-07). No generation, no photo pixels.

After small previews of photos of the same panorama on Wikimedia Commons (looked at only):
1. Whole picture reduced to 88% so that the castle takes about half of the width; the bare woods continued at both sides and below from other parts
   of the same master along lowest-difference seams (nearer trees larger).
2. Main tower: stone upper storey twice as tall, copper-green dome and lantern; copper-green caps on both side turrets; round tower slimmer.
3. Half-timbered gallery replaced by the stone corbel arcade of our own round tower; end bay of the pink wing shaded as the turned side of the building.
4. True alpha with see-through lanterns, spill removed. Hard ownership: far hills / castle with terraces / rock and bare woods.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/walbrzych-ksiaz-local-intake-7cc5cd5b93c378d2/master.png'
K, TX, TY = .88, 100., 22.                                                    # master -> scene
at = lambda x, y: (x * K + TX, y * K + TY)
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
rect = lambda x0, y0, x1, y1, f=.6: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f)
take = lambda c, sx, sy: cv2.remap(c.astype(np.float32), np.float32(sx * np.ones((H, W))), np.float32(sy * np.ones((H, W))), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
ST, SY0, SY1, SF = 44., 199., 241., None                                       # storey of the main tower made taller by ST px
PATINA = np.array([104, 138, 124], np.float32)
FEET = [(0, 470), (296, 470), (300, 592), (365, 592), (500, 592), (560, 626), (572, 642), (650, 672), (690, 660), (790, 634), (865, 650), (884, 660), (960, 668), (1000, 650), (1040, 604), (1060, 576), (1130, 572), (1165, 602), (1290, 602), (1312, 606), (1464, 606), (1466, 470), (1672, 470)]
CREST = [(-120, 592), (0, 594), (90, 586), (210, 594), (300, 588), (1464, 584), (1480, 598), (1560, 590), (1800, 594)]


def premul(c, a): return np.dstack([c * a[..., None], a]).astype(np.float32)
def straight(p): a = p[..., 3].clip(0, 1); return p[..., :3] / np.maximum(a, 1e-3)[..., None], a


def patina(c, m):
    """Dark sheet metal turned into weathered copper: own light and dark kept."""
    l = lum(c); t = PATINA * (.30 + .74 * (l / 105.).clip(0, 1.3)) * (1 + .05 * noise(2.2, 1201))[..., None] * np.array([1, 1, 1.]); return mix(c, t, m)


def castle(f, al):
    """All repairs of the building, in master coordinates."""
    c = f.copy(); a = al.copy()
    # gallery: corbel arcade of the round tower repeated along the stone wall, old timber windows kept under the dormers
    tile = c[361:388, 337:393].copy(); tile = tile * (np.array([118, 104, 82.]) / np.median(tile[18:].reshape(-1, 3), 0)) ** .6; n = tile.shape[1]; h = 31
    big = cv2.resize(tile, (n, h), interpolation=cv2.INTER_CUBIC); row = np.zeros_like(c); u = np.abs((np.arange(W) - 400) % (2 * n) - n).clip(0, n - 1); row[416:416 + h] = big[:, u]; band = rect(408, 417, 808.5, 446.5, .4)
    row = row * (1 + .05 * noise(5, 1202))[..., None]; c = mix(c, row, band); c = mix(c, np.array([62, 52, 44.]), rect(408, 415.4, 808.5, 418.2, .5) * .85); c = c * (1 - .28 * rect(408, 446, 808, 452, 1.4))[..., None]
    # half-timbered dormer fronts: cream panels to plain stone
    q = np.zeros((H, W), np.float32)
    for x in (429, 474, 543, 627, 709, 770): q = np.maximum(q, poly([(x, 374), (x + 24, 418), (x - 24, 418)], 1.))
    pale = ss(120, 165, lum(c)[..., 0]) * ss(60, 30, c[..., 0] - c[..., 2] - 20) * q; c = mix(c, lum(c) * np.array([.80, .72, .60]), pale)
    # copper helmets
    dark = ss(46, 24, c[..., 0] - c[..., 1]); dome = (rect(908, 60, 1016, 196, .6) * ss(200, 192, Y + 6 * np.cos((X - 961) / 9))); c = patina(c, np.maximum(dome, rect(338, 160, 386, 279, .6)) * dark); cone = poly([(460, 225), (464, 225), (480, 316), (486, 345), (438, 345), (446, 316)], .5); c = patina(c, cone * ss(312, 306, Y)); wall = np.array([118, 104, 84.]); s = cone * ss(308, 314, Y); c = mix(c, lum(c) * wall / 92., s * .9)
    red = np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1] + (c[..., 0] - c[..., 1]) - 8) / 14, 0, 1) * np.maximum(rect(938, 60, 984, 152, 0), rect(340, 160, 384, 275, 0)); c = mix(c, np.array([70, 84, 78.]), red)
    # upper storey of the main tower in stone
    drum = poly([(914, 191), (1008, 191), (1006, 246), (1002, 262), (921, 262), (916, 246)], .6) * dark; grain = take(f, X * .9 + 60, 296 + (Y * .9) % 50); grain = lum(grain) / 128.; g = lum(c); c = mix(c, (np.array([134, 118, 94.]) * (.24 + .86 * (g / 78.).clip(0, 1.15))) * (.66 + .34 * grain), drum)
    for x in (939.5, 967.5, 992.5): w = poly([(x - 7, 238), (x - 7, 216), (x, 207), (x + 7, 216), (x + 7, 238)], .5) * np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 2) / 14, 0, 1); c = mix(c, np.array([44, 42, 44.]), w); a = np.maximum(a, w)
    # salmon plaster a little deeper; the end bay belongs to the side that turns away
    r, gg, b = c[..., 0], c[..., 1], c[..., 2]; pink = ss(34, 58, r - gg) * ss(-14, 2, gg - b + 12) * ss(118, 150, r) * (X > 878) * (Y > 408) * (Y < 602); c = mix(c, c * np.array([.95, .82, .82]), pink * .8)
    side = poly([(1247.5, 408), (1306, 408), (1306, 604), (1247.5, 604)], .5); roof = poly([(1226, 334), (1330, 400), (1330, 412), (1247, 410), (1236, 376), (1231, 372)], .6); c = c * (1 - .27 * side - .22 * roof)[..., None]
    p = premul(c, a); m = (X > 895) & (X < 1034)
    # taller storey, everything above moved up
    y = np.where(Y < SY0 - ST, Y + ST, np.where(Y < SY1, SY0 + (Y - SY0 + ST) * (SY1 - SY0) / (SY1 - SY0 + ST), Y)); tall = take(p, X, y); p = np.where((m & (Y < 300))[..., None], tall, p)
    # round tower narrower towards the left
    k = .88; x0 = 431.; q = p.copy(); top = Y < 372; sel = (X < 432) & (Y < 600); mv = take(p, x0 + (X - x0) / k, Y); edge = np.interp(Y, [170, 280, 360, 372, 395, 402, 600], [372, 382, 429, 430, 411, 409, 409.]); tw = (np.interp(Y, [170, 280, 360, 372, 600], [372, 382, 429, 430, 411.]))
    return p, dict(tower_move=mv, k=k, x0=x0)


def seam(cost):
    """Lowest-cost top to bottom path."""
    e = cost.copy(); h, w = e.shape
    for i in range(1, h): e[i] += np.minimum(np.minimum(np.r_[1e9, e[i - 1, :-1]], e[i - 1]), np.r_[e[i - 1, 1:], 1e9])
    s = np.zeros(h, int); s[-1] = e[-1].argmin()
    for i in range(h - 2, -1, -1): lo = max(s[i + 1] - 1, 0); s[i] = lo + e[i, lo:s[i + 1] + 2].argmin()
    return s


def join(a, b, x0, x1, transpose=False):
    """b left of the seam, a right of it; seam inside x0..x1."""
    if transpose: return join(a.transpose(1, 0, 2), b.transpose(1, 0, 2), x0, x1).transpose(1, 0, 2)
    d = np.abs(cv2.GaussianBlur(a, (0, 0), 1.2) - cv2.GaussianBlur(b, (0, 0), 1.2)).sum(-1)[:, x0:x1]; l = lum(a[..., :3])[..., 0] + lum(b[..., :3])[..., 0]; g = np.abs(cv2.Sobel(l, cv2.CV_32F, 1, 0))[:, x0:x1]; s = seam(d + .05 * g + 2.) + x0
    m = np.clip(np.arange(a.shape[1])[None] - s[:, None] + .5, 0, 1).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .7)[..., None]; return a * m + b * (1 - m)


def scaled(p, k, tx, ty):
    """Area-averaged reduction or cubic enlargement of a premultiplied picture."""
    n = 3; M = np.float32([[k * n, 0, tx * n + (k * n - 1) / 2], [0, k * n, ty * n + (k * n - 1) / 2]]); return cv2.resize(cv2.warpAffine(p, M, (W * n, H * n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_AREA)


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c0); raw = premul(f, al); p, tw = castle(f, al)
    # the strip left of the slimmer tower: hills and trees from the neighbouring columns
    t = tw['tower_move']; tower_m = np.zeros((H, W), np.float32); bg = take(raw, X - 62, Y - 2); strip = (X >= 294) & (X < 340) & (Y < 600); p = np.where(strip[..., None], bg, p); lim = np.interp(Y, [170, 280, 356, 366, 394, 404, 600], [386, 387, 430, 430, 411, 409, 409.]); reg = (X < lim) & (X > 300) & (Y < 594)
    a = t[..., 3:4]; body = (X > 431 - (431 - 302.5) * tw['k']) | (Y < 372); a = a * body[..., None]; tt = t * body[..., None]; p = np.where(reg[..., None], tt + p * (1 - a) * ((X < 345) & (Y > 420))[..., None], p)
    s = scaled(p, K, TX, TY); r = scaled(raw, K, TX, TY); L, R_ = int(TX), int(TX + W * K)
    sh = lambda dx, dy: scaled(raw, K, TX + dx * K, TY + dy * K)
    # sides: far hills from the hills next to them, near woods from the opposite side
    s2 = join(join(s, sh(-1560, 0), L + 3, L + 62), join(s, sh(-206, 4), L + 3, L + 62), 545, 600, True)
    s2 = join(join(sh(1628, -4), s2, R_ - 62, R_ - 4), join(sh(188, 3), s2, R_ - 19, R_ - 3), 535, 590, True)
    k2 = 1.14; fg = scaled(raw, k2, -150 * k2, H - 941 * k2); o = join(fg, s2, 742, 846, True)
    c, al = straight(o); ex = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 12, 0, None) * (al > 0) * (Y < 560); c = c.copy(); c[..., 0] -= ex; c[..., 2] -= ex
    al = np.where(al < .06, 0, np.where(al > .96, 1, al)); al = np.where(Y > 560, 1, al); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0)
    feet = np.interp((X[0] - TX) / K, *zip(*[(x + i * 1e-3, y) for i, (x, y) in enumerate(FEET)])) * K + TY; crest = np.interp((X[0] - TX) / K, *zip(*CREST)) * K + TY; x = (X - TX) / K; y = (Y - TY) / K
    n = np.random.default_rng(1203); arc = np.zeros(W); u = -20.                       # outline of the nearest crowns instead of a straight line
    while u < W: r = n.uniform(13, 27); q = (X[0] - u) / r; arc = np.maximum(arc, np.where(np.abs(q) < 1, np.sqrt(np.clip(1 - q * q, 0, 1)) * r * .8 * n.uniform(.7, 1.1), 0)); u += r * n.uniform(.9, 1.3)
    crest = crest - arc; feet = feet - arc * np.clip(np.minimum(X[0] - 372, 545 - X[0]) / 12, 0, 1)
    arch = (x > 316) & (x < 1464) & (Y < feet[None]); green = (x > 1306) & (y < 541) | (x > 1296) & (x < 1312) & (y > 528); arch &= ~((x > 1306) & (y < 536)); own = np.where(arch, 2, np.where(Y < crest[None], 1, 3)); own = np.where((x > 1306) & (x < 1464) & (y < 541), np.where(y > np.interp(x, [1306, 1320, 1340, 1356, 1370, 1464], [500, 500, 503, 536, 541, 541]), 3, 1), own); own = np.where((x > 1296) & (x < 1464) & (y >= 541) & (y < 606), 2, own); own = np.where((x <= 317) & (x > 308) & (y < 376) | (x > 1300) & (x < 1318) & (y < 425), 2, own)
    pale = ndi.binary_dilation(ndi.binary_closing(lum(c)[..., 0] > 96, np.ones((3, 3))), iterations=1); own = np.where((own == 2) & (x > 1318) & (x < 1466) & (y < 566) & ~pale, 1, own)      # hills between the vases
    own = np.where(al > 0, own, 0); m = np.dstack([np.clip(c, 3, 240), al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; return m, own.astype(np.uint8), dict(feet=feet, crest=crest)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

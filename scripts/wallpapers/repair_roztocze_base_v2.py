#!/usr/bin/env python3
"""Roztocze, Stawy Echo in Zwierzyniec BASE V2: rebuilt from the project's own masters. No generation, no outside pixels.

1. Boardwalk of the Roztocze master (24.11.2026) cut out with real gaps between the rails and set right of the centre.
2. Horizon raised from row 430 to 250: the same deck now runs downhill to the beach, as in the inspected photo.
3. The straight wood behind the water becomes a low far wood, with taller pines on the right, cut from the same master.
4. A wide reed meadow with bushes between wood and pond: rows of reeds from the Mazury master, bushes from the Zulawy master.
5. Pond with a slanting far bank and a curved beach; grass lifted off the sand, continuous sand lies under it and under the deck.
Planes: back = wood, main = meadow with bushes, pond and beach, front = boardwalk.
"""
import argparse, glob, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import repair_mazury_base_v2 as M
from repair_mazury_base_v2 import H, L, W, X, Y, g, line, noise, over, ss

REPO = Path(__file__).resolve().parents[2]; CAND = REPO / 'assets/wallpapers/candidates'; SRC = CAND / 'region-roztocze-v1/source_master.png'; ZUL = CAND / 'region-zulawy-local-intake-cb1b50c32489728d/master.png'
HOR, DX = 250., 130
OUTER = [(80, 941), (120, 913), (160, 885), (200, 857), (240, 832), (280, 805), (320, 778), (360, 751), (400, 724), (440, 697), (480, 669), (500, 656), (520, 644), (540, 631), (560, 617), (580, 604), (600, 590), (620, 578), (640, 568), (650, 564), (668, 564), (671, 568), (671, 575), (669, 578), (669, 677), (983, 677), (983, 578), (981, 574), (981, 567), (984, 564), (1000, 564), (1020, 574), (1040, 584), (1060, 595), (1080, 607), (1100, 619), (1120, 631), (1140, 643), (1170, 661), (1210, 688), (1250, 716), (1290, 742), (1330, 769), (1370, 794), (1410, 822), (1450, 848), (1490, 876), (1530, 904), (1587, 943), (80, 943)]
HOLES = [[(629.5, 604), (647, 592.5), (647, 640), (629.5, 658)], [(629.5, 686), (647, 664.5), (647, 690.5), (629.5, 714.5)], [(548.5, 671), (600.5, 626.5), (600.5, 687), (548.5, 748)], [(548.5, 787), (600.5, 720), (600.5, 752), (548.5, 828)], [(371.5, 823), (504, 707), (504, 789), (371.5, 940)], [(422, 943), (504, 845), (504, 889), (467, 943)], [(234, 943), (289, 889), (289, 943)],
         [(1005, 591), (1024, 604), (1024, 657), (1005, 639)], [(1005, 666), (1024, 686), (1024, 716), (1005, 691)], [(1054, 627), (1109.5, 671), (1109.5, 746), (1054, 687)], [(1054, 722), (1085, 760), (1109.5, 788), (1109.5, 832), (1054, 755)], [(1154, 707), (1289.5, 823), (1289.5, 943), (1281, 943), (1154, 793)], [(1154, 849), (1234, 943), (1191, 943), (1154, 888)], [(1372, 891), (1431, 943), (1372, 943)]]
BUSHES = [(0, 402, 301, 0.37, 0), (1, 452, 298, 0.49, 0), (0, 520, 305, 0.41, 1), (1, 574, 302, 0.37, 1), (0, 640, 306, 0.49, 0), (1, 716, 304, 0.39, 0), (0, 776, 305, 0.27, 1), (1, 1212, 292, 0.51, 1), (0, 1392, 289, 0.24, 0), (1, 1448, 293, 0.46, 0), (0, 1500, 296, 0.41, 1), (1, 1604, 301, 0.56, 1)]      # crown, foot x, foot y, scale, mirrored


def poly(pts, n=8):
    im = Image.new('L', (W * n // 2, H * n // 2)); ImageDraw.Draw(im).polygon([(x * n / 2, y * n / 2) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32) / 255.


def boardwalk(c):
    """Rails, posts and deck: outline and gaps by hand, outer edge fitted to the pixels inside a narrow band."""
    out = poly(OUTER); hole = np.ones((H, W), np.float32)
    for q in HOLES: hole = hole * (1 - poly(q))
    p = out; b = p > .5; t = np.where(ndi.binary_erosion(b, iterations=3, border_value=1), 1, np.where(ndi.binary_dilation(b, iterations=3), np.where(b, 3, 2), 0)).astype(np.uint8); y0 = 555; m = t[y0:].copy(); cv2.setRNGSeed(1); cv2.grabCut(c[y0:].astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    k = np.zeros((H, W), np.float32); k[y0:] = (m == 1) | (m == 3); k = ndi.median_filter(k, 3); a = np.clip((g(k, .7) - .30) / .55, 0, 1); a = np.where(p > .995, np.maximum(a, ndi.binary_erosion(b, iterations=3, border_value=1)), a); a = a * hole; a[a < .03] = 0
    j = ndi.distance_transform_edt(~ndi.binary_erosion((k > .5) & (hole > .5), iterations=2, border_value=1), return_distances=False, return_indices=True); f = np.where(ndi.binary_dilation(a < .98, iterations=1)[..., None], c[j[0], j[1]], c); return a, f


def shift(v, dx, fill=0): o = np.full_like(v, fill); o[:, dx:] = v[:, :W - dx]; return o


def sand_field(c, seed, z=1.):
    """Clean beach of the master laid as many overlapping patches with ragged edges: no grass, no deck, no repeats in rows."""
    r = np.random.default_rng(seed); src = [c[622:733, 4:372], c[622:702, 1246:1668], c[626:716, 60:400]]; mean = np.median(np.concatenate([s.reshape(-1, 3) for s in src]), 0); out = np.zeros((H, W, 3), np.float32) + mean; n = noise((1.5, 3), seed)
    src = [cv2.resize(s - g(s, (22, 40, 0)) + mean, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC) for s in src]
    for y in range(-40, H, 26):
        for x in range(-200, W, 105):
            s = src[r.integers(3)]; s = s[:, ::-1] if r.random() < .5 else s; h, w = min(s.shape[0], 100), min(s.shape[1], 300); y1, x1 = r.integers(0, s.shape[0] - h + 1), r.integers(0, s.shape[1] - w + 1); q = s[y1:y1 + h, x1:x1 + w]; py, px = y + r.integers(-9, 9), x + r.integers(-50, 50); a0, b0, a1, b1 = max(py, 0), max(px, 0), min(py + h, H), min(px + w, W)
            if a1 <= a0 or b1 <= b0: continue
            q = q[a0 - py:a1 - py, b0 - px:b1 - px]; yy, xx = np.mgrid[a0 - py:a1 - py, b0 - px:b1 - px]; e = 1 - np.maximum(np.abs(yy / h * 2 - 1) ** 3, np.abs(xx / w * 2 - 1) ** 3); k = ss(.10, .42, e + .10 * n[a0:a1, b0:b1])[..., None]; out[a0:a1, b0:b1] = out[a0:a1, b0:b1] * (1 - k) + q * k
    return out


def grass(c, sand, deck):
    """Tufts on the beach: greener or darker than the sand, only where the master has them."""
    lu, ls = c @ L, sand @ L; e = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; e0 = np.median(e[640:700, 40:440]); zone = np.maximum.reduce([ss(715, 735, Y) * ss(300, 260, X - (Y - 800) * -.3) * (X < 420), ss(690, 704, Y) * ss(1400, 1425, X), ss(800, 825, Y) * (X > 360) * (X < 505), ss(840, 860, Y) * (X > 1150) * (X < 1440), ss(885, 900, Y) * (X < 300)]) * (1 - deck)
    q = np.clip((e - e0 - 5) / 11, 0, 1); near = ss(.05, .22, g(q, (5, 6))); a = np.maximum(q, np.clip((np.median(lu[640:700, 40:440]) - 34 - lu) / 26, 0, 1) * near) * zone; lab, _ = ndi.label(a > .3, np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; a = a * ndi.binary_dilation(n[lab] > 10); a[a < .05] = 0; return a


def key_crown(z, box):
    x0, y0, x1, y1 = box; q = z[y0:y1, x0:x1]; sky = np.median(z[y0 - 60:y0 - 10, x0:x1].reshape(-1, 3), 0); d = sky[2] - q[..., 2]; a = np.clip((d - 22) / 60, 0, 1); f = np.clip((q - (1 - a[..., None]) * sky) / np.maximum(a, .3)[..., None], 0, 235); f[..., 2] = np.minimum(f[..., 2], f[..., 1] * .72); h, w = a.shape; u = np.abs(np.linspace(-1, 1, w))[None]; v = np.linspace(0, 1, h)[:, None]; a = a * ss(1.04, .90, u + .55 * np.maximum(v - .55, 0) ** 2 * 4 * u); return np.dstack([f * a[..., None], a]).astype(np.float32)


def put(dst, q, x, y, z, flip=0):
    q = q[:, ::-1] if flip else q; q = cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = q.shape[:2]; al = np.clip(q[..., 3:], 0, 1); q = np.dstack([np.clip(q[..., :3] / np.maximum(al, .02), 0, 240), al]); X0, Y0 = round(x - w / 2), round(y - h); a0, b0, a1, b1 = max(Y0, 0), max(X0, 0), min(Y0 + h, H), min(X0 + w, W); dst[a0:a1, b0:b1] = over(dst[a0:a1, b0:b1], q[a0 - Y0:a1 - Y0, b0 - X0:b1 - X0])


def green(v): l = (v @ L)[..., None]; return v * .35 + np.array([.92, 1.12, .62]) * l * .65


def wood(c):
    """Far wood: strips of the master's own wood at the size their distance asks for."""
    key = np.median(c[:90].reshape(-1, 3), 0); m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = np.where(Y > 260, 1, 1 - np.clip((m - 2) / (key[0] - key[1] - 30), 0, 1)); solid = (al > .97) & (m < 2); j = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); q = np.where((((al < 1) | (m > 2)) & (Y < 300))[..., None], c[j[0], j[1]], c)
    top, bot = 100, 424; F = np.dstack([q[top:bot], al[top:bot]]).astype(np.float32); F[..., :3] *= F[..., 3:]; out = np.zeros((H, W, 4), np.float32); out[..., :3] = 90; x = X[0]
    for z, off, flip, foot, prof, haze in ((.115, 60, 0, np.full(W, 257.), 1.0 + .07 * line(60, 21), .46), (.15, 500, 1, 259.5 + .4 * line(80, 22), ss(1060, 760, x) * (.95 + .10 * line(50, 23)), .33), (.19, 200, 0, 261.5 + .4 * line(80, 24), ss(620, 260, x) * (.92 + .10 * line(44, 25)), .24),
                                           (.21, 260, 1, 262.5 + .5 * line(80, 26), ss(820, 1080, x) * (.94 + .09 * line(44, 27)), .22), (.30, 40, 0, 267.5 + .5 * line(80, 28), ss(1290, 1500, x) * (.95 + .08 * line(40, 29)), .12), (.40, 250, 0, 273. + .5 * line(80, 30), ss(1500, 1640, x) ** .7 * (1. + .07 * line(30, 31)), .05)):
        s = F[:, ::-1] if flip else F; h, w = max(4, round((bot - top) * z)), round(W * z); s = cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA); s = np.concatenate([s, s[:, ::-1]] * (W // w // 2 + 3), 1)[:, off:off + W]; f = foot[None]; yy = f - (f - Y - .5) / np.maximum(prof, .02)[None]; v = cv2.remap(s, X, (yy - f + h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = np.clip(v[..., 3:], 0, 1); rgb = v[..., :3] / np.maximum(a, 1e-3)
        a = a * np.clip(f - Y + .5, 0, 1)[..., None] * (prof > .08)[None, :, None]; t = (rgb @ L)[..., None]; rgb = (rgb * (1 - .4 * haze) + t * .4 * haze) * (1 - haze) + np.array([146, 163, 174]) * haze; out = over(out, np.dstack([rgb, a]))
    return out


def bank(x): return np.interp(x, [0, 200, 420, 700, 960, 1200, 1420, 1672], [311, 313, 318, 328, 340, 353, 364, 372]) + 1.6 * line(70, 51) + .8 * line(14, 54) + .4 * line(4, 52)


def meadow(ra, rf, crowns):
    """Reed meadow: rows of reeds on flat ground, from the wood to the water; height and width of the plants follow the distance."""
    r = np.random.default_rng(9); P = np.dstack([rf * ra[..., None], ra]).astype(np.float32); parts = [P[560:836, 2:250], P[540:840, 1400:1668], P[560:836, 2:250][:, ::-1], P[540:840, 1400:1668][:, ::-1]]; BH, BW = 300, 3600; band = np.zeros((BH, BW, 4), np.float32)
    for x in range(-60, BW, 46):
        q = parts[r.integers(4)]; h, w = q.shape[:2]; z = r.uniform(.72, 1.); q = cv2.resize(q, None, fx=1, fy=z); h = q.shape[0]; e = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 50, 0, 1)[None, :, None]; q = q * e; a0, a1 = max(x, 0), min(x + w, BW)
        if a1 > a0: s = q[:, a0 - x:a1 - x]; d = band[BH - h:, a0:a1]; band[BH - h:, a0:a1] = s + d * (1 - s[..., 3:])
    base = np.median((band[230:, :, :3] / np.maximum(band[230:, :, 3:], .2)).reshape(-1, 3), 0); fill = ss(170, 235, np.arange(BH, dtype=np.float32))[:, None, None]; band = np.concatenate([band[..., :3] + base * .9 * (1 - band[..., 3:]) * fill, np.maximum(band[..., 3:], band[..., 3:] + (1 - band[..., 3:]) * fill)], 2)
    fr = bank(X[0]); out = np.zeros((H, W, 4), np.float32); out[..., :3] = 90; ts = np.geomspace(.16, 1, 30); pyr = {1: band}
    for k in (2, 4, 8, 16, 32): pyr[k] = cv2.resize(band, (BW // k, max(4, BH // k)), interpolation=cv2.INTER_AREA)
    todo = sorted(BUSHES, key=lambda b: (b[2] - HOR) / (fr[min(b[1], W - 1)] - HOR)); bush = np.zeros((H, W, 4), np.float32)
    for i, t in enumerate(ts):
        while todo and (todo[0][2] - HOR) / (fr[todo[0][1]] - HOR) < t: b = todo.pop(0); s = np.zeros((H, W, 4), np.float32); put(s, crowns[b[0]], b[1], b[2], b[3], b[4]); s[..., :3] = green(s[..., :3]) * (1 - .10) + np.array([146, 163, 170]) * .10; out = over(out, s); bush = over(bush, s)
        d = (fr - HOR) * t; foot = HOR + d + (.10 * d * line(30, 100 + i) if i < 29 else 0); foot = np.minimum(foot, fr - (.8 if i < 29 else 0)); hh = d * .40 * (1 + .10 * line(24, 200 + i)); sc = hh / BH; k = max(q for q in pyr if q <= max(1, 1 / np.median(sc) * .75)); q = pyr[k]; u = np.cumsum(1 / (sc * 1.5)) + r.uniform(0, BW); v = BH - (foot[None] - Y - .5) / sc[None]
        s = cv2.remap(q, np.repeat(((u % (BW - 40)) / k)[None], H, 0).astype(np.float32), (v / k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = np.clip(s[..., 3:], 0, 1) * np.clip(foot[None] - Y + .5, 0, 1)[..., None]; rgb = s[..., :3] / np.maximum(a, .05); hz = .30 * (1 - t) ** 2.5; sh = .80 + .24 * ss(0, .5, (foot[None] - Y) / hh[None])[..., None]; rgb = rgb.clip(0, 225) * sh; ml = (rgb @ L)[..., None]; rgb = rgb * .55 + ml * np.array([1.06, 1.03, .66]) * .45; bush[..., 3:] *= 1 - a; out = over(out, np.dstack([rgb * (1 - hz) + np.array([150, 164, 160]) * hz, a]))
    z = 1 / np.maximum((Y - HOR) / np.maximum(fr - HOR, 1)[None], .1); tone_ = ss(-1.2, 1.2, cv2.remap(noise((9, 26), 53), ((X - 836) * .25 * z ** .5 + 836).astype(np.float32), (z * 80 % 900).astype(np.float32), cv2.INTER_LINEAR)); return out, tone_, fr, bush


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); zc = np.array(Image.open(ZUL).convert('RGB')).astype(np.float32); mc = np.array(Image.open(M.SRC).convert('RGB')).astype(np.float32); ra, rf = M.reeds(mc); lake = M.lake(mc, ra)
    da, df = boardwalk(c); far = wood(c); crowns = [key_crown(zc, (2, 346, 336, 476)), key_crown(zc, (432, 394, 672, 474))]
    mea, tone_, fr, bush = meadow(ra, rf, crowns)
    # pond
    w = np.zeros_like(lake); s = round(M.HOR - HOR); w[:H - s] = lake[s:]; w[H - s:] = lake[-1]; w = w * np.array([.95, 1., 1.02])
    # beach
    sf = sand_field(c, 5, .62), sand_field(c, 6, 1.); k = ss(560, 680, Y)[..., None]; clean = sf[0] * (1 - k) + sf[1] * k; tuft = grass(c, clean, da); keep = ss(706, 742, Y) * (1 - np.clip(g(np.maximum(ndi.binary_dilation(tuft > .05, iterations=4), ndi.binary_dilation(da > 0, iterations=3)) * 1., 2) * 2, 0, 1)); ok = ((ndi.binary_dilation((da > 0) | (tuft > .05), iterations=3) | (Y < 625)) < 1) * 1.; lo = g(c * ok[..., None], (22, 40, 0)) / np.maximum(g(ok, (22, 40)), .01)[..., None]; mean = np.median(c[640:700, 40:440].reshape(-1, 3), 0); own = c - lo + mean
    keep, own, tuft2, blade, a2, f2 = shift(keep, DX), shift(own, DX), shift(tuft, DX), shift(c, DX), shift(da, DX), shift(df, DX); keep = keep * ss(DX, DX + 40, X); sand = clean * (1 - keep[..., None]) + own * keep[..., None]; sand = sand * (1 + .025 * noise((16, 60), 55))[..., None]
    dy, ox = 16, 158; hid = g(ndi.binary_dilation(a2 > 0, iterations=6) * 1., 2) * (X < 520); up = np.roll(tuft2, 96, 0), np.roll(blade, 96, 0); tuft_ = tuft2 * (1 - hid) + up[0] * hid; blade_ = blade * (1 - hid[..., None]) + up[1] * hid[..., None]; k = ss(5, -5, X[dy:, :200] - 148 - 9 * line(5, 66)[dy:H, None]); tuft2[dy:, :200] = tuft2[dy:, :200] * (1 - k) + tuft_[:-dy, ox:ox + 200] * k; blade[dy:, :200] = blade[dy:, :200] * (1 - k[..., None]) + blade_[:-dy, ox:ox + 200] * k[..., None]      # tufts run on to the edge of the frame, joined along a ragged line
    shade = g(a2, (7, 9)) * (1 - a2) * ss(600, 700, Y); sand = sand * (1 - .20 * shade[..., None]); sand = M.tone(sand) * .35 + sand * .65
    sl = np.interp(X[0], [0, 200, 420, 700, 960, 1200, 1420, 1672], [494, 499, 507, 517, 524, 529, 536, 548]) + 2.6 * line(85, 56) + .9 * line(16, 62) + .45 * line(4, 57); d = Y - sl[None]; sc = (Y - HOR) / 420; sc = np.maximum(sc, .05); land = g(np.clip(d + .5 + .5 * noise((.6, 2), 58), 0, 1), .5) * (Y > 470)
    damp = ss(15, 0, d / sc + 3 * noise((3, 14), 59))[..., None]; sand = sand * (1 - .26 * damp * np.array([.92, 1, 1.05])); under = ss(-34, 1, d / sc + 4 * noise((3, 26), 60))[..., None] ** 1.8; bed = g(sand, (2, 3, 0)) * np.array([.86, .93, .90]); w = w * (1 - .55 * under) + bed * .55 * under; rim = np.exp(-((d + 1.6) / 1.1) ** 2)[..., None] * ss(-.6, 1.0, noise((2, 12), 61))[..., None]; w = w + 14 * rim
    near = w * (1 - land[..., None]) + sand * land[..., None]; na = np.clip(Y - fr[None] + 1.5, 0, 1); full = over(np.dstack([near, na]), mea)      # reeds stand in front of the water behind them
    rgba = lambda v, q: np.dstack([np.clip(v, 4, 246), np.where(q < .02, 0, q) * 255]).round().clip(0, 255).astype(np.uint8); clean0 = lambda v: np.where(v[..., 3:] == 0, 0, v).astype(np.uint8)
    F = clean0(rgba(far[..., :3], far[..., 3])); N = clean0(rgba(full[..., :3], full[..., 3])); A = clean0(rgba(f2, a2)); im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); im.alpha_composite(Image.fromarray(A)); B = clean0(np.array(im))
    return dict(base=B, far=F, near=N, arch=A, occ=dict(back=F[..., 3] / 255., main=N[..., 3] / 255., front=A[..., 3] / 255.), water=(land < .5) & (Y > fr[None] + .5) & (A[..., 3] < 128), land=land * (Y > 470), d=d, bank=fr, meadow=mea, meadow_tone=tone_, bush=bush, tuft=tuft2, blade=blade, sand=sand)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum()), 'boardwalk_px': int((r['arch'][..., 3] > 127).sum()), 'tuft_px': int((r['tuft'] > .3).sum())}))

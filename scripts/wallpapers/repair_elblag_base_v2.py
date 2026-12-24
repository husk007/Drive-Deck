#!/usr/bin/env python3
"""Elblag, Market Gate BASE V2: local repair of our own master (magenta original of 2026-12-05). No generation, no photo pixels.

1. Tower rebuilt from its own pieces at the real proportions (photo by Lukasz Witowski, looked at only): body 178 px wide instead of 289, roof steeper,
   wall quilted from our own brick, octagonal clock close to the cornice, tall niche running down to the ground, plain brick base with a ledge, 60 px above the finial.
2. Bare trees taken out of BASE; they come back as TRUNKS and seasonal crowns. Thicket, wall and pavement continue behind the narrower tower.
3. Passage: sky between the bars is transparent, the view behind the bars belongs to the far plane.
4. True alpha computed from the chroma key, spill removed. Hard ownership: thicket / gate and houses / street, lamps and bollards.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/elblag-brama-targowa-local-intake-ab62f9357b0e50f3/master.png'
CX, BODY, BASE, EAVE, FOOT, LEDGE = 846.5, 89., 97., 98., 838.5, 691.      # axis, half widths, ground line, top of the base
S = .646                                                                    # scale of the brickwork
CLOCK = (846.5, 338., 27.5); OCULUS = (846.5, 485., 14.5); NICHE = 42.
WINDOWS = {f'{n}_{s}': (CX + m * dx, y0, w, h) for n, dx, y0, w, h in (('clock', 40.5, 326, 15, 24), ('upper', 25.5, 402, 14, 26), ('pair1', 16.5, 535, 14, 28), ('pair2', 16.5, 597, 14, 28), ('pair3', 16.5, 649, 14, 28)) for s, m in (('l', -1), ('r', 1))}
SRCWIN = {'clock': ((779, 278, 312), (913.5, 278, 312)), 'upper': ((807, 341, 378), (887, 341, 378)), 'pair1': ((831, 471, 514), (863, 471, 514)), 'pair2': ((831, 540, 583), (863, 540, 583)), 'pair3': ((831, 613, 657), (863, 613, 657))}
GROUND = [(0, 941), (60, 941), (88, 934), (285, 934), (300, 913), (333, 913.5), (372, 903), (390, 902.5), (445, 884), (483, 873), (510, 859), (520, 849), (552, 838), (528, 826), (1046, 826), (1056, 829), (1216, 846.5), (1328, 858), (1423, 875), (1434, 879.5), (1528, 886.5), (1537, 884), (1672, 904), (1672, 941)]
LANTERN = [(181, 406), (204, 378), (214, 352), (223, 343), (233, 352), (243, 378), (265, 409), (247, 460), (242, 484), (240, 514), (220, 514), (204, 466)]
LAMPS = {'near': [(218, 480), (300, 480), (296, 460), (305, 452), (317, 460), (318, 480), (392, 480), (386, 514), (340, 529), (320, 530), (321, 870), (338, 876), (338, 941), (283, 941), (287, 875), (298, 830), (297, 530), (270, 527), (218, 514)], 'near_l': LANTERN, 'near_r': [(x + 151, y - 2) for x, y in LANTERN],
         'left': [(643, 706), (664, 706), (664, 738), (659, 745), (658, 815), (663, 818), (664, 876), (640, 876), (648, 818), (650, 745), (643, 738)],
         'right_far': [(1040, 706), (1058, 706), (1058, 735), (1052, 740), (1054, 846), (1043, 846), (1046, 740), (1040, 735)], 'right': [(1097, 686), (1117, 686), (1117, 720), (1110, 726), (1115, 856), (1098, 856), (1103, 726), (1097, 720)]}
GLASS = [[(192, 406), (254, 406), (241, 457), (208, 457)], [(343, 403), (405, 403), (393, 455), (360, 455)], [(647.5, 721), (660.5, 721), (657, 736.5), (650, 736.5)], [(1043.5, 722), (1055.5, 722), (1053, 734), (1046.5, 734)], [(1100.5, 701), (1113, 701), (1110, 717), (1103.5, 717)]]      # panes of the lanterns
BOLLARDS = [(606, 623, 860), (626, 642, 842), (640, 652, 828), (648, 664, 812)]


def matte(c):
    key = np.median(c[20:220, 440:690].reshape(-1, 3), 0); s = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; s0 = min(key[0], key[2]) - key[1]
    bg = s > .5 * s0; near = ndi.distance_transform_edt(~bg) < 4.5; al = np.where(near, 1 - np.clip((s - 6) / (s0 * .93 - 6), 0, 1), 1.); al = np.where(al < .06, 0, np.where(al > .95, 1, al))
    a = np.maximum(al, .12)[..., None]; f = np.where((al < 1)[..., None], np.clip((c - (1 - a) * key) / a, 0, 255), c); solid = (al >= 1) & (s < 14); i = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); n = c[i[0], i[1]]
    t = np.clip((.9 - al) / .5, 0, 1)[..., None]; f = f * (1 - t) + n * t; zone = ndi.distance_transform_edt(~bg) < 9; ex = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1] - 1, 0, None) * zone; f[..., 0] -= ex; f[..., 2] -= ex; return f, al


def piece(c, box, size, al=None):
    """Area-resampled piece of the master."""
    x0, y0, x1, y1 = box; p = np.dstack([c, np.ones((H, W), np.float32) if al is None else al]).astype(np.float32); p[..., :3] *= p[..., 3:]; k = 4
    gx, gy = np.meshgrid(x0 + (np.arange(size[0] * k) + .5) / k * (x1 - x0) / size[0] - .5, y0 + (np.arange(size[1] * k) + .5) / k * (y1 - y0) / size[1] - .5); q = np.dstack([ndi.map_coordinates(p[..., i], [gy, gx], order=1) for i in range(4)]).reshape(size[1], k, size[0], k, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); return q


def quilt(c, w, h, seed):
    """Brick wall of any size from our own plain wall: overlapping pieces matched on the courses, joined along the cheapest seam."""
    rng = np.random.default_rng(seed); src = [piece(c, b, (round((b[2] - b[0]) * S), round((b[3] - b[1]) * S)))[..., :3] for b in ((707, 384, 779, 430), (707, 462, 779, 632), (707, 645, 779, 688), (916, 384, 988, 430), (916, 462, 988, 632), (916, 645, 988, 688))]; m = np.concatenate([v.reshape(-1, 3) for v in src]).mean(0)
    src = [v - ndi.gaussian_filter(v, (14, 14, 0)) * .6 + m * .6 for v in src]; src = [np.maximum(v, m * .66) for v in src]; pw, ph, ox, oy = 30, 24, 8, 8; o = np.zeros((h + ph, w + pw, 3), np.float32); done = np.zeros(o.shape[:2], bool)
    def seam(e):
        d = e.copy()
        for i in range(1, len(d)): d[i] += np.minimum(d[i - 1], np.minimum(np.r_[1e9, d[i - 1][:-1]], np.r_[d[i - 1][1:], 1e9]))
        j = int(d[-1].argmin()); p = [j]
        for i in range(len(d) - 2, -1, -1): lo = max(j - 1, 0); j = lo + int(d[i][lo:j + 2].argmin()); p.append(j)
        return p[::-1]
    for y in range(0, h, ph - oy):
        for x in range(0, w, pw - ox):
            z = o[y:y + ph, x:x + pw]; k = done[y:y + ph, x:x + pw]; best = []
            for _ in range(220): v = src[rng.integers(len(src))]; a, b = rng.integers(0, v.shape[0] - ph + 1), rng.integers(0, v.shape[1] - pw + 1); q = v[a:a + ph, b:b + pw]; best.append(((((q - z) ** 2).sum(-1) * k).sum(), rng.random(), q))
            q = sorted(best, key=lambda t: t[:2])[rng.integers(0, 4)][2]; e = ((q - z) ** 2).sum(-1); t = np.ones((ph, pw), np.float32)
            if x: p = seam(e[:, :ox]); t *= np.array([[1. if j > p[i] else (.5 if j == p[i] else 0.) for j in range(pw)] for i in range(ph)])
            if y: p = seam(e[:oy].T); t *= np.array([[1. if i > p[j] else (.5 if i == p[j] else 0.) for j in range(pw)] for i in range(ph)])
            t = np.where(k, t, 1)[..., None]; o[y:y + ph, x:x + pw] = q * t + z * (1 - t); done[y:y + ph, x:x + pw] = True
    return o[:h, :w]


def put(f, al, q, x, y, m=None):
    """Lay a piece with its own alpha (and a soft mask) on the frame; x, y may be fractional to half a pixel."""
    x, y = int(round(x)), int(round(y)); h, w = q.shape[:2]; a = q[..., 3] * (1 if m is None else m); s = np.s_[y:y + h, x:x + w]; u = al[s]; o = a + u * (1 - a); f[s] = (q[..., :3] * a[..., None] + f[s] * (u * (1 - a))[..., None]) / np.maximum(o, 1e-3)[..., None]; al[s] = o


def octagon(r, k=1.): return [(CLOCK[0] + r * k / np.cos(np.pi / 8) * np.cos(np.pi / 8 + i * np.pi / 4), CLOCK[1] + r * k / np.cos(np.pi / 8) * np.sin(np.pi / 8 + i * np.pi / 4)) for i in range(8)]


def arch(x, top, w, foot, spring):
    """Pointed arch outline struck from two centres: axis, apex, half width, foot, height of the springing line."""
    h = spring - top; R = (w * w + h * h) / (2 * w); r = [(x + w - R + R * np.cos(u), spring - R * np.sin(u)) for u in np.linspace(np.arccos((R - w) / R), 0, 20)]; return [(2 * x - a, b) for a, b in r[::-1]] + r + [(x + w, foot), (x - w, foot)]


def tower(c, src, sal):
    """New tower on an empty layer: returns colour, alpha and the mask of the view behind the bars."""
    f, al = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); x0 = 744; wall = np.zeros((H, W, 3), np.float32); wall[276:842, x0:x0 + 206] = quilt(c, 206, 566, 7); inner = np.zeros((H, W, 3), np.float32); inner[440:842, 800:894] = quilt(c, 94, 402, 8)
    body = poly([(CX - BODY, 276), (CX + BODY, 276), (CX + BODY, 700), (CX - BODY, 700)], .35); base = poly([(CX - BASE, LEDGE), (CX + BASE, LEDGE), (CX + BASE, FOOT), (CX - BASE, FOOT)], .35); al = np.maximum(body, base); shade = 1 - .10 * np.exp(-np.clip(Y - 280, 0, None) / 7.) - .05 * np.clip((Y - 800) / 38, 0, 1) - .05 * np.clip((abs(X - CX) - 74) / 16, 0, 1); f = wall * (shade + .022 * noise(26, 71) + .018 * noise(9, 72))[..., None]
    f = f * (1 - .10 * (np.exp(-np.clip(Y - LEDGE, 0, None) / 2.5) * (Y > LEDGE + 2)))[..., None]
    # niche: recessed field with a moulded edge, open down to the ground
    out = arch(CX, 453, NICHE + 3.5, 860, 508); mid = arch(CX, 457.5, NICHE, 860, 508.5); inn = arch(CX, 462.5, NICHE - 4, 860, 509); a_o, a_m, a_i = (poly(p, .3) for p in (out, mid, inn)); ring = f * 1.10 + 6; joints = .5 + .5 * np.cos(np.where(Y < 512, np.arctan2(Y - 530, X - CX) * 62, Y * 1.9)); f = mix(f, ring * (1 - .16 * joints[..., None]), a_o * .85); f = mix(f, f * .66, np.clip(poly(arch(CX, 456.5, NICHE + .8, 860, 508.5), .3) - a_m, 0, 1)); f = mix(f, f * .86, a_m); f = mix(f, f * .60, np.clip(poly(arch(CX, 461.6, NICHE - 3.2, 860, 509), .3) - a_i, 0, 1))
    d = ndi.distance_transform_edt(a_i > .5); down = ndi.gaussian_filter(np.where(a_i > .5, np.exp(-d / 3.2), 0), .5); high = np.exp(-np.clip(Y - (463 + 50 * (abs(X - CX) / 38) ** 2.2), 0, None) / 9.); f = mix(f, inner * (.97 - .24 * down - .16 * high)[..., None], a_i)
    pil = np.maximum(poly([(CX - BASE - 1.5, LEDGE - 2.5), (CX - NICHE - 3, LEDGE - 2.5), (CX - NICHE - 3, LEDGE + 1.6), (CX - BASE - 1.5, LEDGE + 1.6)], .3), poly([(CX + NICHE + 3, LEDGE - 2.5), (CX + BASE + 1.5, LEDGE - 2.5), (CX + BASE + 1.5, LEDGE + 1.6), (CX + NICHE + 3, LEDGE + 1.6)], .3)); f = mix(f, np.array([128, 92, 76]) * (1 + .06 * noise(1.1, 73))[..., None], pil); f = mix(f, np.array([84, 58, 48]), pil * np.clip(Y - LEDGE, 0, 1)); al = np.maximum(al, pil)
    # openings: windows of the master with their brick heads, label arches over the first pair
    for n, (x, y, w, h) in WINDOWS.items():
        g, s = n.split('_'); sx, sy0, sy1 = SRCWIN[g][s == 'r']; hw = 11.; mg = 3.2; q = piece(c, (sx - hw - mg, sy0 - 4, sx + hw + mg, sy1 + 3), (round((2 * hw + 2 * mg) * w / (2 * hw)), h + 4)); wx = q.shape[1]; gx, gy = np.meshgrid(np.arange(wx) + .5, np.arange(h + 4) + .5); m = np.clip(np.minimum(gx, wx - gx) / 1.6, 0, 1) * np.clip(np.minimum(gy, h + 4 - gy) / 1.6, 0, 1); put(f, al, q, x - wx / 2, y - 2, m)
        if g == 'pair1': p = lambda r: [(x + r * np.cos(t), y + 3 - (r - 1) * np.sin(t)) for t in np.linspace(0, np.pi, 16)]; z = np.clip(poly(p(12.5) + p(9.8)[::-1], .3), 0, 1); f = mix(f, f * 1.12 + 5, z * .8); f = mix(f, f * .62, np.clip(poly(p(9.8) + p(8.9)[::-1], .3), 0, 1))
    ox, oy, r = OCULUS; q = piece(c, (827, 416, 867, 456), (39, 39)); gx, gy = np.meshgrid(np.arange(39) - 19., np.arange(39) - 19.); put(f, al, q, ox - 19.5, oy - 19.5, np.clip(17.6 - np.hypot(gx, gy), 0, 1))
    # clock: octagonal plate with a gilded rim, numerals and hands of the master
    for r, col in ((1.075, (92, 62, 48)), (1.02, (196, 158, 78)), (.945, (26, 28, 31))): f = mix(f, col, poly(octagon(CLOCK[2], r), .25))
    q = piece(c, (816, 257, 878, 319), (53, 53)); gx, gy = np.meshgrid(np.arange(53) - 26., np.arange(53) - 26.); m = np.clip(24.2 - np.hypot(gx, gy), 0, 1); s = np.s_[312:365, 820:873]; f[s] = mix(f[s], np.clip((q[..., :3] - 30) * 1.18 + 28, 0, 255), m)
    # passage with the bars of the master
    q = piece(src, (785, 692, 909, 839), (86, 110)); mx = [((x - 785) * 86 / 124 + CX - 43, (y - 692) * 110 / 147 + 728.5) for x, y in [(847, 694), (816, 709), (797, 727), (788, 748), (787, 770), (787, 839), (907, 839), (907, 770), (906, 748), (897, 727), (878, 709)]]; m = poly(mx, .5)[728:838, 803:889]; put(f, al, q, 803.5, 728, m); al[int(FOOT):] = 0
    hole = poly([((x - 785) * 86 / 124 + CX - 43, (y - 692) * 110 / 147 + 728.5) for x, y in [(843, 726), (828, 737), (814, 754), (806, 775), (800, 800), (800, 838), (883, 838), (883, 790), (878, 765), (868, 747), (855, 733)]], 0) > .5; lu = lum(f)[..., 0]; sky = ndi.binary_dilation(hole, np.ones((7, 7))) & (Y < 777.5) & (f.max(2) - f.min(2) < 60); clear = np.clip((lu - 84) / 56, 0, 1) * sky; al = al * (1 - clear); f = np.where((clear > 0)[..., None], np.array([44, 44, 46]), f); view = hole & (lu > 92) & (Y >= 777.5)
    # roof, cornice and finial: pieces of the master at the steeper pitch
    q = piece(src, (690, 72, 1004, 250), (198, 0 + round((228 - 72) * .858 + 22 * .68)), sal); n0 = round((228 - 72) * .858); q = np.concatenate([piece(src, (690, 72, 1004, 228), (198, n0), sal), piece(src, (690, 228, 1004, 250), (198, 15), sal)]); y0 = 265 - n0; put(f, al, q, CX - 99, y0)
    sd = piece(src, (690, 250, 1004, 284), (198, 23), sal); gx = np.arange(198) + .5; edge = np.clip(np.maximum(CX - BODY - (CX - 99 + gx), (CX - 99 + gx) - (CX + BODY)) + .5, 0, 1)[None]; put(f, al, sd, CX - 99, 280, edge * np.ones((23, 1)))
    fx = 843.5; q = piece(src, (fx - 16, 10, fx + 16, 76), (32, 76), sal); put(f, al, q, CX - 16, 60)
    return f, np.clip(al, 0, 1), view


def build():
    c = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); src, sal = matte(c); f, al = src.copy(), sal.copy(); low = Y > 826; al = np.where(low, 1, al); f = np.where(low[..., None], c, f)
    s_key = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; t, ta, view = tower(c, src, sal); z = (X > 676) & (X < 1006) & (Y < 840.2); al = np.where(z, 0, al)
    # thicket behind the tower and in both gaps: bare trees leave, the low wood stays under an uneven ridge
    def fill(x0, x1, dx=0, flip=None, fe=4.):
        xs, ys = np.meshgrid(np.arange(x0, x1), np.arange(760, 841)); sx = 2 * flip - xs if flip else xs + dx; v = np.dstack([ndi.map_coordinates(c[..., i], [ys, sx], order=1) for i in range(3)]); w = np.clip((np.minimum(xs - x0, x1 - 1 - xs) + 1) / fe, 0, 1)[..., None] * (ys < 826.5)[..., None]; f[760:841, x0:x1] = f[760:841, x0:x1] * (1 - w) + v * w; al[760:826, x0:x1] = 1
    q = np.clip((np.arange(676, 1012) - 684) / 326., 0, 1)[None, :, None]; f[826:842, 676:1012] = c[826:842, 672:676].mean(1)[:, None] * (1 - q) + c[826:842, 1010:1016].mean(1)[:, None] * q + (noise(.8, 87)[826:842, 676:1012] * 2.5)[..., None]; al[826:842, 676:1012] = 1      # pavement around the tower foot
    fill(674, 762, -112); fill(932, 1006, flip=789.5); keep = f.copy(); fill(1000, 1049, -425); f = np.where(((s_key > 24) | (poly(LAMPS['right_far'], 0) < .5) | (Y > 826))[..., None], f, keep); gap = ((X >= 528) & (X < 1047)) & (Y < 826); ridge = 779 + 3.2 * noise(9, 81)[400][None] + 1.6 * noise(2.2, 82)[400][None]; twigs = ndi.gaussian_filter(np.random.default_rng(85).normal(0, 1, (H, W)), (3.2, .55)); twigs /= twigs.std(); twig = np.clip((Y - ridge + 4 + 3.6 * twigs + 1.6 * noise(1.6, 86)) / 6., 0, 1); wood = gap & (twig > .05)
    lu = lum(f); mag = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0, None)[..., None]; tx = np.array([92, 86, 78]) + (noise(1.1, 83) * 11 + noise(3.5, 84) * 6)[..., None]; g = np.where(mag > 10, tx, f); g = lum(g) * .35 + g * .65; f = np.where((wood & (Y < 812))[..., None], g, f); lamp = np.maximum.reduce([poly(p, 0) for p in LAMPS.values()]) > .5
    house = (X < 530.5) | (X > 1046); al = np.where(gap & ~wood & ~lamp & ~house, 0, np.where(wood & ~lamp, twig, al)); al = np.where((X > 1036) & (X < 1052.5) & (Y > 655) & (Y < 707), np.where(X < 1047.5, 0, al), al); al = np.where(gap & lamp & ~wood & (Y > 745) & (abs(X + .5 - 653.6) > 2.6) & (X < 700), 0, al); iron = lamp & (X > 1036) & (X < 1060) & (Y > 735) & (Y < 828) & (f[..., 2] > f[..., 0] + 4); f = np.where(iron[..., None], np.minimum(f[..., 1:2], 60) * np.array([.96, 1., 1.02]), f)
    rim = (X > 1036) & (X < 1051) & (Y > 640) & (Y < 830) & (s_key > 8) & ~wood; f = np.where(rim[..., None], np.array([50, 48, 47]), f); hot = (f[..., 0] > 165) & (f[..., 1] < 70) & (X < 560); f = np.where(hot[..., None], np.array([150, 92, 70]), f)
    s = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; far = gap & wood & lamp & (s > 24); f = np.where(far[..., None], tx, f); al = np.where(far, 1, al)
    own = np.where(al > 0, 3, 0); own[wood & ~lamp & ~house] = 1; own[(X > 676) & (X < 1004) & (Y < 840.2) & (al > 0)] = np.where(Y[(X > 676) & (X < 1004) & (Y < 840.2) & (al > 0)] < 826, 1, 3)
    # tower over the thicket
    f = np.where((ta > 0)[..., None], (t * ta[..., None] + f * (al * (1 - ta))[..., None]) / np.maximum(ta + al * (1 - ta), 1e-3)[..., None], f); hol = (ta < .98) & (abs(X - CX) < 30) & (Y > 735) & (Y < 776); al = np.where(hol & (Y < ridge), ta, ta + al * (1 - ta)); own[ta > .5] = 2; own[(ta > 0) & (own == 0)] = 2; own[hol & (ta <= .5)] = 2; own[view] = 1
    con = np.exp(-np.clip(Y - FOOT, 0, None) / 2.4) * (Y >= FOOT) * (abs(X - CX) < BASE + 1); f = f * (1 - .38 * con)[..., None]
    for a, b, y in BOLLARDS: own[(X >= a) & (X < b) & (Y > y) & (lum(f)[..., 0] < 90) & (own != 2)] = 3
    # colour casts of the key along the gables
    edge = ndi.binary_dilation(al < .5, iterations=5) & (Y < 826); ex = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1] - 3, 0, None) * edge; f[..., 0] -= ex; f[..., 2] -= ex; gx = np.clip(f[..., 1] - np.maximum(f[..., 0], f[..., 2]) - 1, 0, None) * (Y < 826) * (own != 1); f[..., 1] -= gx
    al = np.where(al < .06, 0, np.where(al > .96, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); own[(al > 0) & (own == 0)] = 3
    m = np.dstack([f, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; street = (poly(GROUND, 0) > .5) & (own == 3) & ~lamp
    for a, b, y in BOLLARDS: street &= ~((X >= a) & (X < b) & (Y > y) & (Y < y + 90) & (lum(f)[..., 0] < 78))
    rail = poly([(88, 775), (290, 775), (400, 795), (552, 800), (552, 838), (445, 880), (290, 934), (88, 934)], 0) > .5; street &= ~(rail & (lum(f)[..., 0] < 70))
    # iron and glass of the lamps, bollards and street stand in front; both rows of houses and the gate make the main plane
    l0 = lum(f)[..., 0]; iron = lamp & (l0 < 84) & (f.max(2) - f.min(2) < 30); glass = np.maximum.reduce([poly(p, 0) for p in GLASS]) > .5; open_air = lamp & (Y < 826) & (X > 640) & (X < 666); lamps = ndi.binary_opening(ndi.binary_closing(iron, np.ones((3, 3))), np.ones((2, 2))) | glass | (open_air & (own == 3)) | (lamp & (Y > 875) & (X < 340)); lab, _ = ndi.label(lamps, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; lamps = np.isin(lab, np.flatnonzero(sz > 120)) & (own == 3)
    posts = np.zeros((H, W), bool)
    for a, b, y in BOLLARDS: posts |= (X >= a) & (X < b) & (Y > y) & (Y < y + 90) & (own == 3) & ~street
    street |= (poly(GROUND, 0) > .5) & (own == 3) & ~lamps & ~posts & ~rail; gate = own == 2; own[(own == 3) & ~street & ~lamps & ~posts] = 2; return m, own.astype(np.uint8), dict(street=street, lamp=lamps, posts=posts, gate=gate)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['street']] = [150, 150, 150]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

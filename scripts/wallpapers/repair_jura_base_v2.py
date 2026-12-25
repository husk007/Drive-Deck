#!/usr/bin/env python3
"""Jura, Ogrodzieniec castle BASE V2: the real view from the east, photo by Lukasz Smigasiewicz, CC BY-SA 3.0 PL. No generation. The result carries CC BY-SA.

1. Sky removed by a local two-colour matte (true alpha), also in the open windows of the ruin; edge colours taken from inside.
2. Flag, pole, benches, bins, signpost and jousting barrier removed; grass continued from the same meadow.
3. Cloud shadows and the dark corners of the photo evened out to neutral daylight; meadow brought to a dry neutral tone.
4. The free-standing tree on the meadow lifted out for the season layers; the ground behind it filled from the same photo.
Ownership: back = wood behind the curtain wall and the village on the right, main = castle, rocks, hill and path, front = meadow below the path.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/jura-base-v2-20261225/source-ogrodzieniec-lukasz-smigasiewicz-cc-by-sa-3.0-pl-1920.jpg'
H, W = 941, 1672; TOP = 20; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
MEADOW = [(0, 376), (190, 368), (240, 367), (380, 374), (470, 376), (530, 371), (590, 384), (632, 387), (655, 382), (668, 402), (700, 404), (730, 398), (755, 440), (780, 456), (845, 460), (850, 470), (800, 482), (1000, 487), (1200, 492), (1255, 485), (1290, 477), (1380, 462), (1420, 505), (1450, 556), (1500, 590), (1525, 578), (1545, 561), (1600, 592), (1672, 620)]
FRONT = [(0, 566), (40, 572), (60, 586), (110, 605), (180, 622), (325, 650), (520, 677), (690, 717), (850, 747), (1000, 768), (1200, 775), (1400, 766), (1560, 752), (1672, 740)]
BIG = [(1046, 796), (1180, 792), (1340, 800), (1400, 818), (1500, 842), (1518, 838), (1556, 790), (1622, 752), (1672, 742), (1672, 941), (1072, 941), (1076, 880), (1046, 850)]
SMALL = [(35, 505, 58, 529), (519, 487, 538, 505), (312, 616, 338, 648), (676, 686, 700, 720), (1319, 746, 1344, 773), (1546, 733, 1568, 757), (320, 453, 354, 469)]
COPY = [(380, 424, 420, 491, 42), (476, 482, 592, 497, -118)]
BARRIER = [[(1286, 616), (1286, 598), (1302, 585), (1330, 586), (1334, 594), (1470, 632), (1476, 640), (1470, 654), (1452, 654), (1450, 646), (1380, 624), (1330, 604), (1330, 616), (1300, 622)], [(1330, 606), (1452, 640), (1452, 664), (1424, 664), (1424, 650), (1384, 636), (1376, 646), (1354, 646), (1350, 632), (1300, 620)]]
TREE = [(88, 445), (104, 395), (145, 372), (168, 380), (186, 396), (214, 398), (236, 374), (246, 374), (262, 396), (290, 404), (300, 424), (326, 440), (326, 520), (300, 524), (270, 536), (262, 548), (304, 556), (304, 572), (262, 580), (225, 578), (222, 556), (196, 540), (194, 520), (182, 518), (180, 505), (150, 505), (118, 507), (106, 480)]
# physical edge between masonry and limestone or grass, read from the photo at four times its size
WALLS = {'curtain': [(172, 318), (260, 320), (330, 328), (440, 333), (505, 327), (530, 332), (700, 333), (752, 338), (757, 346), (754, 366), (750, 385), (740, 382), (700, 383), (693, 372), (680, 366), (664, 366), (657, 381), (632, 387), (590, 384), (560, 376), (530, 371), (470, 376), (380, 374), (240, 367), (188, 364), (184, 340), (177, 336)],
         'west': [(770, 285), (860, 270), (858, 250), (930, 240), (960, 140), (1035, 140), (1060, 195), (1056, 262), (1140, 262), (1144, 235), (1160, 228), (1180, 232), (1196, 185), (1290, 170), (1284, 250), (1300, 254), (1385, 256), (1392, 296), (1405, 298), (1440, 298), (1540, 296), (1538, 308), (1520, 318), (1505, 322), (1480, 318), (1458, 318), (1440, 324), (1424, 322), (1404, 330), (1392, 340), (1386, 360), (1378, 358), (1372, 342), (1350, 336), (1314, 332), (1304, 338), (1290, 336), (1288, 380), (1284, 440), (1290, 476), (1258, 485), (1255, 484), (1238, 432), (1204, 432), (1202, 412), (1200, 350), (1190, 326), (1178, 316), (1166, 312), (1160, 309), (1120, 312), (1108, 320), (1098, 330), (1080, 332), (1066, 326), (1050, 332), (1040, 342), (1010, 336), (1004, 324), (992, 314), (975, 316), (958, 326), (930, 336), (918, 342), (921, 356), (903, 352), (892, 338), (880, 336), (872, 344), (856, 350), (832, 354), (806, 352), (790, 344), (776, 334)],
         'ramp': [(752, 474), (800, 470), (850, 463), (945, 460), (1010, 460), (1140, 440), (1202, 430), (1238, 432), (1255, 484), (1250, 492), (1200, 491), (1160, 487), (1000, 484), (940, 485), (822, 490), (756, 480)],
         'lower': [(1540, 528), (1560, 530), (1582, 540), (1602, 548), (1624, 560), (1645, 574), (1672, 584), (1672, 618), (1640, 606), (1615, 598), (1580, 582), (1541, 560)]}


def noise(s, seed): v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def poly(p, f=.6):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float)).astype(np.int32)], 255); return g(m / 255., f).astype(np.float32)


def fill(c, m, box):
    """Continue the surroundings over mask m with shifted pieces of the same picture (shift map, deterministic)."""
    x0, y0, x1, y1 = box; cv2.setRNGSeed(1); s = c[y0:y1, x0:x1].round().clip(0, 255).astype(np.uint8); k = np.where(m[y0:y1, x0:x1], 0, 255).astype(np.uint8); d = np.zeros_like(s); cv2.xphoto.inpaint(cv2.cvtColor(s, cv2.COLOR_RGB2LAB), k, d, cv2.xphoto.INPAINT_SHIFTMAP); o = c.copy(); q = cv2.cvtColor(d, cv2.COLOR_LAB2RGB).astype(np.float32); a = np.maximum(g(m[y0:y1, x0:x1] * 1., 1.), m[y0:y1, x0:x1])[..., None]; o[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - a) + q * a; return o


def mean(v, m, s): w = np.maximum(g(m, s), 1e-4); return np.dstack([g(v[..., i] * m, s) for i in range(3)]) / w[..., None] if v.ndim == 3 else g(v * m, s) / w


def leafy(c): lu = c @ L; return ((c[..., 0] + c[..., 1]) / 2 - c[..., 2]) / np.maximum(lu, 14)


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)[TOP:TOP + H, :W]; raw = c.copy(); lu = c @ L
    # sky: blue against stone and wood
    d = g(c[..., 2] - c[..., 0], .8); sky = (d > 10) & (Y < 425); lab, n = ndi.label(sky); big = lab == lab[20, 600]
    for y, x in ((308, 1073), (307, 1106), (289, 1343)): q = lab[y - 5:y + 6, x - 4:x + 5]; q = q[q > 0]; big |= (lab == np.bincount(q).argmax()) if len(q) else False
    pole = ((X > 1255) & (X < 1282) & (Y < 189)) & ~((X > 1267) & (Y > 180)); big |= pole
    sure = ndi.binary_erosion(big, iterations=3) | (ndi.binary_erosion(big) & (Y > 280) & (X > 1060) & (X < 1360)); solid = ndi.binary_erosion(~big, iterations=3, border_value=1)
    S, F = mean(c, (sure & ~ndi.binary_dilation(pole, iterations=3)) * 1., 7), mean(c, solid * 1., 3.); v = F - S; a = ((c - S) * v).sum(2) / np.maximum((v * v).sum(2), 200); a = np.clip((a - .16) / .62, 0, 1); a[sure | pole] = 0; a[solid] = 1; a = np.where(g(big * 1., 1.2) > .97, 0, a); a[Y > 425] = 1
    lab, n = ndi.label(a > .1); a[lab != lab[500, 900]] = 0
    # far land on the right starts at the haze line
    right = (X > 1560) & (Y > 380)
    # wood and village behind the wall: own plane
    wt = np.interp(X[0], [148, 160, 166, 172, 176, 178, 205, 260, 290, 330, 350, 372, 400, 425, 460, 500, 506, 512], [262, 268, 280, 298, 318, 322, 324, 325.5, 330, 333, 333, 333, 337, 339, 335, 331, 325, 306]).astype(np.float32)
    line = wt.copy(); k = np.arange(-4, 5); gr = np.zeros((H, W)); s = g(lu, (.8, 1.5)); gr[1:-1] = s[2:] - s[:-2]
    for x in range(180, 500): b = int(round(wt[x])); line[x] = b + k[np.argmax(gr[b + k, x] - .8 * np.abs(k))]
    line[178:500] = ndi.gaussian_filter1d(ndi.median_filter(line[178:500], 5), .8); wood = np.clip(line[None] - Y + .5, 0, 1) * ((X >= 148) & (X < 512)); wood = np.maximum(wood, poly([(552, 300), (606, 300), (608, 336), (552, 333)], .5) * ss(24, 10, d * 0 + lu * .10)); wood = np.maximum(wood, poly([(652, 312), (674, 312), (674, 335), (652, 335)], .5) * ss(-2, 6, c[..., 1] - c[..., 0]))
    edge = np.interp(Y[:, 0], [400, 420, 440, 460, 480, 500, 512, 522, 530, 541], [1571.5, 1573.5, 1575, 1574, 1577, 1582, 1585, 1586, 1583, 1580]).astype(np.float32); vil = np.clip(X - edge[:, None] + .5, 0, 1) * (Y > 400) * (Y < 541); top = np.interp(X[0], [1575, 1582, 1602, 1624, 1645, 1672], [538, 540, 548, 560, 574, 584]).astype(np.float32); vil = np.maximum(vil, np.clip(top[None] - Y + .5, 0, 1) * (X > 1580) * (Y > 530)); vil *= np.clip(Y - 418.5 + .5, 0, 1)
    ab = np.maximum(wood * a, vil); am = np.where(right & (Y <= 425), np.clip(edge[:, None] - X + .5, 0, 1) * np.where(Y < 400, a, 1), a) * (1 - np.clip(wood, 0, 1)); am = np.where(right & (Y > 400), 1 - np.maximum(vil, (Y <= 419) * np.clip(X - edge[:, None] + .5, 0, 1)), am); am = np.where(right & (Y <= 400), a, am)
    # edge colours from inside each plane
    def inner(col, al, lim): ins = ndi.binary_erosion(al > .97, iterations=1, border_value=1); i = ndi.distance_transform_edt(~ins, return_distances=False, return_indices=True); q = col[i[0], i[1]]; return np.where(((~ins) & lim)[..., None], q, col)
    # small things: continue the ground
    lit = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in SMALL: m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; bx = (max(x0 - 90, 0), max(y0 - 50, 392), min(x1 + 90, W), min(y1 + 50, H)); c = fill(c, m, bx)
    for x0, y0, x1, y1, dx in COPY: m = g(poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .3), (1.6, 6))[..., None]; c = c * (1 - m) + cv2.remap(c.astype(np.float32), X + dx, Y, cv2.INTER_LINEAR) * m
    m = np.maximum(poly(BARRIER[0]), poly(BARRIER[1])) > .2; c = fill(c, m, (1180, 570, 1600, 720))
    # daylight: even level over the meadow, curtain wall and wood taken out of the cloud shadow
    mt = np.interp(X, *zip(*MEADOW)); green = poly([(842, 440), (945, 425), (1040, 415), (1060, 408), (1078, 430), (1076, 452), (1000, 462), (940, 466), (842, 466)], 1) * ss(2, 9, g(raw[..., 1] - raw[..., 0], 1.)); mea = np.maximum(((Y > mt) & (poly(WALLS['ramp']) < .5)) * 1., green * (poly(WALLS['ramp']) < .5)); mea = np.maximum(mea, ss(3, 9, g(raw[..., 1] - raw[..., 0], .8)) * (Y > 356) * (X > 180) * (ndi.binary_dilation(poly(WALLS['ramp']) + poly(WALLS['curtain']) + poly(WALLS['lower']) > .5, iterations=2))); bigm = poly(BIG, .3) > .4; tree = poly(TREE, 1) > .5; lu = c @ L; sat = leafy(c); veg = mea * np.maximum(ss(.18, .36, g(sat, 1.)), X < 100) * ~bigm * ~ndi.binary_dilation(tree, iterations=5)
    lv = mean(lu, veg + 1e-5, (16, 26)); lv = .6 * lv + .4 * mean(lu, veg + 1e-5, (50, 80)); kk = np.clip((92 / np.maximum(lv, 16)) ** .78, .75, 2.9); c = c * (1 + (kk - 1) * g(mea, 1.2))[..., None]
    left = ss(540, 500, X) * (1 - mea) * (Y > 180); t = np.clip(c @ L, 0, 255) / 255.; lf = 1.55 - .55 * t; c = c * (1 + (lf - 1) * left * 1.15)[..., None]; dark = (np.maximum(wood, 0) + ((X < 190) & (Y < 392) & (Y > 190))).clip(0, 1); c = c + dark[..., None] * (1 - mea)[..., None] * np.array([9, 11, 7.])
    # benches and shrubs in the corner: the meadow on the left mirrored
    mx = np.clip(2 * 1046 - X, 0, W - 1); mir = cv2.remap(c.astype(np.float32), mx, Y, cv2.INTER_LINEAR); bw = np.maximum(np.where(X > 1440, g(bigm * 1., 26) * ss(738, 762, Y), g(bigm * 1., 9)), bigm); bw = np.clip(g(bw, 2) + (1 - np.abs(2 * bw - 1)) * .12 * noise((5, 12), 14), 0, 1); bw = np.maximum(bw, bigm)[..., None]; c = c * (1 - bw) + mir * bw
    # tree on the meadow: matte of its leaves, then what stands behind it
    tz = poly(TREE, 1.5); before = c.copy(); hz = ndi.binary_dilation(tz > .3, iterations=3) * 1.; take = lambda dx, dy: cv2.remap(c.astype(np.float32), X + dx, Y + dy, cv2.INTER_LINEAR); f = cv2.remap(c.astype(np.float32), np.where(X < 328, 656 - X, X), Y, cv2.INTER_LINEAR); soil = (ss(158, 104, X + 9 * noise((4, 8), 12)) * ss(388, 394, Y) * ss(462, 448, Y + 3 * noise((4, 8), 13)))[..., None]; f = f * (1 - soil) + cv2.remap(c.astype(np.float32), np.clip(2 * 90 - X, 0, W - 1), Y, cv2.INTER_LINEAR) * soil; low = ss(508, 516, Y)[..., None]; f = f * (1 - low) + take(330, 0) * low; way = (ss(495, 498, Y) * ss(513, 510, Y) * ss(180, 188, X))[..., None]; f = f * (1 - way) + take(130, 0) * way
    lefty = (ss(496, 499, Y) * ss(180, 174, X))[..., None]; f = f * (1 - lefty) + take(-62, 0) * lefty
    old = (ss(388, 383, Y + 1.5 * noise((2, 3), 8)) * ss(192, 188, X))[..., None]; f = f * (1 - old) + take(0, -30) * old; q = np.maximum(g(hz, 3) * ss(0, .5, g(hz, 3)), hz)[..., None]; q = g(q[..., 0], 1.2)[..., None]; c = c * (1 - q) + f * q; behind = c.copy()
    # once more, broadly: no patch of light may show where the fills meet
    lu = c @ L; nop = mea * (ss(.12, .24, g(leafy(c), 1.5)) + 1e-5); lv = mean(lu, nop, (24, 40)); c = c * (1 + (np.clip((96 / np.maximum(lv, 20)) ** .7, .7, 2.2) - 1) * g(mea, 1.2))[..., None]
    # dry neutral meadow
    lt = (c @ L)[..., None]; sat = leafy(c); vg = mea * ss(.16, .34, g(sat, 1.2)); dry = lt * np.array([1.10, 1.0, .68]); w = (vg * .72)[..., None]; c = c * (1 - w) + dry * w; ev = (dark * (1 - mea))[..., None]; c = c * (1 - .3 * ev) + (c @ L)[..., None] * .3 * ev; st = (1 - mea)[..., None] * (1 - ev); lt = (c @ L)[..., None]; warm = g(ss(18, 50, c[..., 0] - c[..., 2]), 1.)[..., None]; c = lt + (c - lt) * (1 - (.16 + .30 * warm) * st); c = c + vil[..., None] * np.array([13, 15, 11.]) * ss(60, 15, g(c @ L, 1.))[..., None]; c = np.where(c > 205, 205 + (c - 205) * .62, c); c = np.clip(c, 5, 240)
    rimz = (dark > 0) & ndi.binary_dilation(a < .5, iterations=9) & (Y < 345); pale = rimz * ss(4, 16, g(raw[..., 2] - raw[..., 0], .5) + .25 * (raw @ L - ndi.median_filter(raw @ L, 9))); med = np.dstack([ndi.percentile_filter(c[..., i], 30, 7) for i in range(3)]); c = c * (1 - pale[..., None]) + med * pale[..., None]; am[Y > 600] = 1; cm = inner(c, am, am < .999); nb = np.clip(1 - np.maximum(wood, vil), 0, 1); cb = inner(c, np.maximum(ab, 0), ab < .999); ext = ndi.binary_dilation(ab > .5, iterations=9) & (am > .02) & (Y > np.where(X > 1500, 420, 300)); ab2 = np.where(ext, np.maximum(ab, 1.), ab) * ((X > 1500) | (Y < 360)); ab2 = np.where((X < 512) & (Y < 322) & (am > .02) & (wood < .02), np.minimum(ab2, am), ab2)
    msk = np.clip(sum(poly(p, .55) for p in WALLS.values()), 0, 1); arch_a = am * (g(ndi.binary_dilation(msk > .5, iterations=4) * 1., .01) > .5); near_a = am * (1 - msk)
    front = ss(-2, 2, Y - np.interp(X, *zip(*FRONT)) + 1.2 * noise((2, 3), 6))
    rgba = lambda v, q: np.dstack([v, q * 255]).round().clip(0, 255).astype(np.uint8); P = dict(far=rgba(cb, ab2), arch=rgba(cm, arch_a), near=rgba(cm, near_a)); im = Image.new('RGBA', (W, H))
    for k in ('far', 'arch', 'near'): P[k][P[k][..., 3] == 0] = 0; im.alpha_composite(Image.fromarray(P[k]))
    B = np.array(im); B[B[..., 3] == 0] = 0; main = 1 - (1 - P['arch'][..., 3] / 255.) * (1 - P['near'][..., 3] / 255.)
    return dict(base=B, **P, occ=dict(back=P['far'][..., 3] / 255., main=main, front=front), raw=raw, before=before, behind=behind, tree=tz, matte=a, veg=vg, meadow=mea, wood=wood, vil=vil, masonry=msk, dark=dark, k=kk)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

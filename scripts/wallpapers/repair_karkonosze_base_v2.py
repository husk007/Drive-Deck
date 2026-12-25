#!/usr/bin/env python3
"""Karkonosze, Sniezne Kotly BASE V2 from the project's own master of 9 December 2026. No generation, no pixels of other people's photos.

1. Magenta sky removed: true alpha, despill at the skyline, 2 px weave of the generator filtered out of the rock.
2. Summit station drawn anew after the reference photo: flat-topped tower behind the long roof on the left, gable, rows of windows, mast; own layer.
3. Broad-leaved sapling, shrub, fern and light seedlings lifted out for the season layers; what stood behind them filled from the same master.
4. Meadow and moss brought to a dry neutral tone. Dwarf pine and spruce are evergreen and stay.
Ownership: back = cirque walls, screes and station, main = valley floor and the lower slopes, front = dwarf pine, spruces and boulders by the viewer.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-karkonosze-local-intake-eb6ab23dcaf3d3d1/master.png'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
NEAR = [(0, 478), (20, 465), (60, 500), (90, 480), (105, 495), (130, 490), (145, 505), (165, 520), (190, 530), (235, 526), (250, 548), (270, 550), (285, 545), (300, 575), (315, 565), (325, 585), (345, 605), (360, 600), (370, 620), (385, 625), (395, 645), (420, 658), (440, 675), (470, 680), (500, 690), (540, 692), (590, 690), (610, 675), (625, 695), (640, 715), (700, 718), (760, 712), (785, 722), (830, 735), (848, 712), (865, 742), (885, 722), (897, 690), (906, 640), (919, 606), (932, 645), (945, 695), (960, 720), (1000, 715), (1022, 705), (1045, 660), (1060, 624), (1074, 660), (1090, 700), (1105, 708), (1125, 712), (1160, 730), (1210, 730), (1250, 708), (1300, 700), (1320, 698), (1345, 690), (1380, 680), (1430, 688), (1470, 690), (1500, 680), (1540, 665), (1580, 668), (1628, 652), (1672, 655)]
FLOOR = [(0, 430), (200, 500), (400, 586), (520, 606), (620, 632), (780, 642), (930, 634), (1100, 620), (1250, 590), (1400, 568), (1540, 590), (1672, 588)]
CREST = [(1290, 279), (1321, 274), (1327, 273), (1340, 271), (1360, 268), (1380, 265), (1400, 262), (1427, 259), (1460, 256.5), (1500, 253)]
SAPLING = [(1395, 590), (1420, 480), (1430, 400), (1500, 395), (1512, 480), (1600, 470), (1625, 600), (1600, 668), (1540, 690), (1500, 742), (1470, 742), (1460, 700), (1400, 665)]
SHRUB = [(1378, 742), (1396, 726), (1440, 738), (1462, 745), (1470, 690), (1500, 672), (1560, 690), (1590, 720), (1586, 790), (1596, 800), (1590, 852), (1560, 850), (1500, 815), (1488, 790), (1470, 800), (1440, 790), (1396, 780)]
FERN = [(28, 850), (45, 812), (85, 765), (165, 762), (205, 780), (222, 812), (205, 850), (195, 878), (150, 900), (95, 900), (72, 880), (36, 876)]
SEEDLINGS = [[(535, 640), (560, 618), (632, 625), (625, 690), (545, 688)], [(462, 632), (492, 632), (492, 684), (462, 684)], [(1282, 640), (1336, 640), (1336, 700), (1282, 700)], [(168, 430), (200, 430), (250, 455), (250, 492), (172, 492)]]


def noise(s, seed): v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def poly(p, f=.6): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float)).astype(np.int32)], 255); return g(m / 255., f).astype(np.float32)


def fill(c, m, box):
    """Continue the surroundings over mask m with shifted pieces of the same picture (shift map, deterministic)."""
    x0, y0, x1, y1 = box; cv2.setRNGSeed(1); s = c[y0:y1, x0:x1].round().clip(0, 255).astype(np.uint8); k = np.where(m[y0:y1, x0:x1] > 0, 0, 255).astype(np.uint8); d = np.zeros_like(s); lab = cv2.cvtColor(s, cv2.COLOR_RGB2LAB); cv2.xphoto.inpaint(lab, k, d, cv2.xphoto.INPAINT_SHIFTMAP); o = c.copy(); q = cv2.cvtColor(d, cv2.COLOR_LAB2RGB).astype(np.float32); a = g((m[y0:y1, x0:x1] > 0) * 1., .8)[..., None]; a = np.maximum(a, m[y0:y1, x0:x1, None] > 0); o[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - a) + q * a; return o


def leafy(c):
    """Broad leaves: light yellow green, lighter than the local ground."""
    lu = c @ L; yel = (c[..., 0] + c[..., 1]) / 2 - c[..., 2]; return lu, yel, np.maximum(ss(4, 22, lu - g(ndi.median_filter(lu, 15), 4)) * ss(10, 40, yel), ss(62, 92, yel) * ss(70, 100, lu))


GLASS = [(545, 270, 30, 36), (648, 255, 30, 36), (580, 655, 44, 44), (685, 640, 40, 44), (402, 770, 36, 30), (482, 760, 36, 30), (700, 735, 34, 28), (832, 712, 44, 44), (940, 697, 44, 44), (1050, 690, 34, 44), (1048, 540, 52, 66)] + [(778 + 46 * i, 572 - 4 * i, 34, 40) for i in range(5)]


def at(u, v, k=.0862):
    """Station: units of the enlarged reference view, stood on the ridge of the master."""
    x = 1338 + (np.asarray(u, float) - 155) * k; return x, np.interp(x, *zip(*CREST)) + .8 - (835 - .0974 * (np.asarray(u, float) - 155) - np.asarray(v, float)) * k


def station(n=10):
    x0, y0, w, h = 1320, 190, 130, 90; im = Image.new('RGBA', (w * n, h * n)); d = ImageDraw.Draw(im); P = lambda q: [((x - x0) * n, (y - y0) * n) for x, y in (at(*t) for t in q)]; rn = np.random.default_rng(4); f = lambda q, c: d.polygon(P(q), fill=tuple(int(v) for v in c) + (255,)); box = lambda u, v, a, b: [(u - a / 2, v - b / 2), (u + a / 2, v - b / 2), (u + a / 2, v + b / 2), (u - a / 2, v + b / 2)]
    d.line(P([(890, 130), (905, 350)]), fill=(150, 152, 152, 255), width=int(1.1 * n)); d.line(P([(884, 60), (890, 140)]), fill=(140, 142, 142, 255), width=int(.55 * n))
    f([(474, 232), (590, 219), (600, 700), (512, 700)], (118, 98, 88)); f([(590, 219), (715, 196), (738, 560), (600, 700)], (98, 84, 78))                                   # tower, light and shaded side
    for i in range(26): u = 480 + 9.4 * i; d.line(P([(u, 236 - .13 * (u - 474)), (u + 34, 640)]), fill=(84, 70, 64, 90), width=2)
    f([(466, 214), (716, 184), (718, 212), (470, 242)], (66, 62, 62))
    f([(160, 832), (510, 612), (640, 520), (745, 462), (915, 345), (1095, 440), (1095, 580), (1122, 586), (1130, 742), (735, 776), (250, 828)], (84, 86, 88)); f([(745, 470), (915, 352), (1090, 445), (1090, 482), (745, 520)], (104, 104, 102)); f([(735, 600), (1122, 586), (1130, 742), (735, 776)], (72, 74, 78))
    for i in range(48): u = 240 + 18.4 * i; t = np.interp(u, [160, 510, 745, 915, 1095, 1130], [832, 612, 462, 345, 440, 590]); d.line(P([(u, t), (u, 835 - .0974 * (u - 155) - 8)]), fill=(56, 58, 62, 70), width=2)
    f([(735, 757), (1130, 723), (1130, 742), (735, 776)], (124, 66, 56)); f([(745, 520), (1095, 484), (1095, 494), (745, 531)], (58, 60, 62)); d.line(P([(150, 838), (510, 612), (640, 520), (745, 462), (915, 343), (1102, 442)]), fill=(52, 53, 56, 255), width=int(1.25 * n), joint='curve')
    gl = Image.new('L', im.size); e = ImageDraw.Draw(gl)
    for q in GLASS: f(box(q[0], q[1], q[2] + 12, q[3] + 12), (54, 56, 58)); f(box(*q), (150, 164, 172)); e.polygon(P(box(*q)), fill=255)
    r = np.array(im).astype(np.float32) / 255.; al = r[..., 3:]; q = lambda v: v.reshape(h, n, w, n, -1).mean((1, 3)); a = q(al); c = q(r[..., :3] * al) / np.maximum(a, 1e-3); out, glass = np.zeros((H, W, 4), np.float32), np.zeros((H, W), np.float32)
    ys, xs = np.mgrid[y0:y0 + h, x0:x0 + w]; ground = np.clip(np.interp(xs[0], *zip(*CREST))[None] + .9 - ys + .5, 0, 1)[..., None]; a = a * ground; a[a < .03] = 0; c = c * 255 + rn.normal(size=(h, w, 1)) * 3.5; out[y0:y0 + h, x0:x0 + w] = np.dstack([c, a * 255]) * (a > 0); glass[y0:y0 + h, x0:x0 + w] = q(np.array(gl).astype(np.float32)[..., None] / 255)[..., 0] * a[..., 0]
    return out, glass


def cut(b):
    """Matte of the near dwarf pines, spruces and boulders against the valley floor."""
    line = np.interp(X[0], *zip(*NEAR)).astype(np.float32)[None]; up = Y - line; lu = b @ L; f = np.stack([g(lu, 1.), g(b[..., 1] - b[..., 0], 1.2), g((b[..., 0] + b[..., 1]) / 2 - b[..., 2], 1.2), g(lu, 3.)], -1).astype(np.float64); sc, wt = np.zeros((H, W)), np.zeros((H, W))
    for x0 in range(-60, W, 30):                                               # local two-class linear model from both sides of the traced line
        z = slice(max(x0, 0), min(x0 + 120, W)); u = up[:, z]; q = f[:, z]; n_, m_ = q[(u > 14) & (u < 46)], q[(u < -14) & (u > -50)]; cv = np.cov(n_.T) + np.cov(m_.T) + np.eye(4) * 8; w = np.linalg.solve(cv, n_.mean(0) - m_.mean(0)); v = (q - (n_.mean(0) + m_.mean(0)) / 2) @ w; v = v / max(((n_.mean(0) - m_.mean(0)) @ w) / 2, 1e-3); k = np.minimum(np.arange(v.shape[1]) + 1., v.shape[1] - np.arange(v.shape[1]))[None]; sc[:, z] += v * k; wt[:, z] += k
    sc = sc / wt; a = (g(sc, .8) + up / 11. > 0) * 1.; a[up > 13] = 1; a[up < -15] = 0; a[poly([(735, 775), (768, 743), (800, 730), (835, 733), (880, 743), (962, 786)]) > .5] = 1; lab, n = ndi.label(a); a = (lab == lab[930, 700]) * 1.; hole, _ = ndi.label(a < .5); a = np.where((hole != hole[600, 800]) & (a < .5), 1, a); a[up > 14] = 1; a = g(a, .7); return np.clip((a - .12) / .76, 0, 1).astype(np.float32), up


def build():
    raw = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); c = raw.copy()
    key = np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1]) / 255., 0, 1); key = np.clip(key / np.median(key[:100]), 0, 1); key[Y > 420] = 0
    # weave of the generator: components with a period of exactly 2 px
    keep = (g((key > .02) * 1., 3) < .01)[..., None]
    for s in ((-1.) ** X, (-1.) ** Y): n = np.dstack([g(c[..., i] * s, 2.2) * s for i in range(3)]); c = c - n * keep
    # skyline without the station
    st = (X > 1318) & (X < 1456) & (Y < np.interp(X, *zip(*CREST)) + 1); sky = key.copy(); top = (sky * ~st).sum(0); cr = np.interp(X[0], *zip(*CREST)); top = np.where((X[0] > 1318) & (X[0] < 1456), cr, top); al = np.clip(Y - top[None] + .5, 0, 1)
    lab, _ = ndi.label(key < .5); solid = lab == lab[600, 800]; over = (solid & ~st) * 1.; edge = np.clip(1 - key, 0, 1); al = np.where((X > 1316) & (X < 1458), al, np.clip((edge - .12) / .8, 0, 1) * (ndi.binary_dilation(over > 0, iterations=2) | (Y > 420))); al[Y > 420] = 1
    inside = (al > .98) & (ndi.uniform_filter(al, 3) > .98) & ((X < 1316) | (X > 1458) | (Y > cr[None] + 1.5)); i = ndi.distance_transform_edt(~inside, return_distances=False, return_indices=True); c = np.where(((al > 0) & ~inside)[..., None], c[i[0], i[1]], c)
    arch = station()[0]
    # broad leaves: matte, then the ground behind them
    lu, yel, lf = leafy(c); trunk = poly([(1482, 742), (1486, 700), (1488, 650), (1478, 590), (1462, 500), (1460, 425), (1464, 425), (1468, 500), (1486, 580), (1496, 650), (1494, 700), (1494, 742)], .8)
    dark = ss(5, 20, g(ndi.median_filter(lu, 13), 3) - lu); sap = poly(SAPLING, 2); shr = poly(SHRUB, 2); fern = poly(FERN, 2); see = np.maximum.reduce([poly(p, 3) for p in SEEDLINGS])
    twig = np.maximum(trunk, dark * sap * poly([(1405, 600), (1445, 520), (1450, 415), (1480, 415), (1500, 540), (1560, 500), (1585, 500), (1580, 600), (1560, 660), (1500, 742), (1475, 742)], 2)); wide = np.maximum.reduce([lf * sap, twig, shr, fern, ss(30, 55, yel) * see * lf])
    hole = ndi.binary_dilation(wide > .22, iterations=2); hole = ndi.binary_opening(ndi.binary_closing(hole, iterations=1), iterations=1); b = c.copy()
    for m, dx, dy in ((poly([(20, 700), (240, 700), (240, 826), (20, 842)], 4) * g(ndi.binary_dilation(fern > .3, iterations=4) * 1., 2), 172, -78), (poly([(20, 842), (240, 826), (240, 930), (20, 930)], 4) * g(ndi.binary_dilation(fern > .3, iterations=4) * 1., 2), 292, 26)): b = b * (1 - np.minimum(m * 1.0, 1)[..., None]) + cv2.remap(c, X + dx, np.minimum(Y + dy, 2 * H - 2 - Y - dy), cv2.INTER_LINEAR) * np.minimum(m, 1)[..., None]
    hole &= fern < .02
    hole |= (poly([(1398, 498), (1416, 498), (1416, 514), (1398, 514)]) > .5) | (poly([(1470, 796), (1482, 796), (1482, 826), (1466, 826)]) > .5)
    for box in ((1230, 380, 1672, 664), (1240, 640, 1672, 941), (380, 560, 760, 720), (1180, 600, 1420, 730), (0, 380, 420, 560)): m = np.zeros((H, W), bool); m[box[1] + 2:box[3] - 2, box[0] + 2:box[2] - 2] = True; b = fill(b, hole & m, box) if (hole & m).any() else b
    seams = np.maximum.reduce([poly([(x0 - w, y0), (x0 + w, y0), (x1 + w, y1), (x1 - w, y1)], .3) for x0, y0, x1, y1, w in ((1418, 606, 1418, 666, 6), (1499, 536, 1498, 626, 7), (1570, 554, 1569, 618, 6), (1501, 508, 1520, 508, 5), (1402, 496, 1402, 514, 9), (1488, 655, 1488, 675, 6), (1577, 648, 1612, 648, 8))]) > .5; b = fill(b, seams, (1300, 420, 1672, 700))
    near = ndi.binary_dilation(al < .999, iterations=4) & (al > 0); bl = (b @ L)[..., None]; b = np.where((near & (Y < 420))[..., None], bl + (b - bl) * .55, b)
    # plant classes, then the dry neutral tone: meadow and moss lose their green, evergreens only a little
    near, up = cut(b); lb = b @ L; yb = (b[..., 0] + b[..., 1]) / 2 - b[..., 2]; gr = g(b[..., 1] - b[..., 0], 1.6); ye = g(yb, 1.6); moss = near * np.maximum(poly([(0, 850), (60, 838), (240, 820), (560, 850), (640, 941), (0, 941)], 7), 0) * ss(.34, .50, g(b[..., :2].mean(2) - b[..., 2], 1.2) / np.maximum(g(lb, 1.2), 20)); sat = g(yb, 1.2) / np.maximum(g(lb, 1.2), 20); veg = (1 - near) * ss(.26, .42, sat) * (al > .5); dw = veg * ss(94, 80, g(lb, 3.5)) * ss(3, 8, gr) * (Y > 330); meadow = veg * (1 - dw); pine = near * ss(8, 22, g(yb, 2.5)) * (1 - moss)
    lt = lb[..., None]; dry = lt * np.array([1.10, .99, .70]) * .7 + (lt + (b - lt) * .6) * .3; w = np.maximum(meadow, moss)[..., None] * .85; ev = np.maximum(pine, dw)[..., None]; n = b * (1 - w) + dry * w; n = n * (1 - ev) + (lt + (b - lt) * .74) * ev; n = lt + (n - lt) * 1.0; n = np.clip(n, 4, 240)
    floor = np.interp(X, *zip(*FLOOR)); main = np.maximum(ss(-9, 9, Y - floor + 5 * noise((2, 9), 31)), near)
    # valley continued a little way under the near plants
    mir = np.where(up > -2, 2 * (Y - up) - 4 - Y, Y); far = np.where((near > .02)[..., None], cv2.remap(n.astype(np.float32), X, mir.astype(np.float32), cv2.INTER_LINEAR), n)
    rgba = lambda v, q: np.dstack([v, q * 255]).round().clip(0, 255).astype(np.uint8); F, N, A = rgba(far, al * (up < 44)), rgba(n, near), arch.round().clip(0, 255).astype(np.uint8)
    for v in (F, N): v[v[..., 3] == 0] = 0
    im = Image.fromarray(F); im.alpha_composite(Image.fromarray(A)); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    return dict(base=B, far=F, near=N, arch=A, occ=dict(back=1 - (1 - F[..., 3] / 255.) * (1 - A[..., 3] / 255.), main=main, front=near), zone=dict(meadow=meadow, moss=moss, dwarf=dw, pine=pine), up=up, raw=raw, c=c, b=b, al=al, hole=hole, leaf=lf, twig=twig, sap=sap, shr=shr, fern=fern, see=see, yel=yel, top=top, wide=wide)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

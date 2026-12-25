#!/usr/bin/env python3
"""Bialowieza Forest BASE V2 from the project's own master of 9 December 2026. No generation, no pixels of other people's photos.

1. Leaves lifted off: herbs from the ground, leaves from trunks and logs. Evergreen moss and lichen stay on the wood.
2. Under the herbs lies continuous leaf litter: the master's own litter, scaled to the distance of each row.
3. Bark hidden by leaves is continued along each trunk in the trunk's own straightened frame.
4. Behind the clearing stands a leafless forest in haze: bark of the master's trunks and twigs of the project's own bare tree, open to the sky at the top (true alpha).
Ownership: back = leafless far forest, main = clearing with the logs in it, front = fallen giant, the right log and everything below. Living trunks are lifted out for TRUNKS.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-bialowieza-local-intake-7358cc36dff8e5a2/master.png'; TWIGS = REPO / 'assets/wallpapers/candidates/vegetation_tree_bare_01.png'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
GIANT = [(22, 306), (45, 300), (62, 312), (88, 333), (130, 347), (165, 362), (205, 372), (232, 378), (262, 386), (300, 397), (350, 414), (420, 431), (500, 444), (545, 450), (600, 449), (650, 434), (700, 416), (722, 414), (716, 430), (722, 440), (760, 420), (800, 405), (822, 403), (828, 412), (812, 428), (826, 434), (812, 448), (825, 462), (814, 490), (785, 506), (768, 520), (800, 528), (830, 540), (870, 556), (910, 566), (940, 568), (1000, 592), (1060, 622), (1100, 642), (1145, 658), (1200, 675), (1300, 690), (1400, 698), (1500, 722), (1560, 742), (1672, 768), (1672, 845), (1600, 826), (1520, 808), (1440, 800), (1300, 790), (1260, 770), (1190, 760), (1120, 750), (1085, 790), (1062, 782), (1062, 770), (1085, 745), (1000, 738), (950, 730), (960, 715), (900, 690), (850, 690), (898, 762), (860, 758), (800, 715), (760, 770), (735, 790), (700, 835), (670, 840), (640, 820), (600, 790), (540, 740), (480, 705), (440, 690), (380, 660), (310, 620), (255, 590), (245, 560), (215, 540), (185, 535), (150, 500), (100, 455), (70, 420), (50, 385), (45, 350), (25, 325)]
STUB = [(232, 378), (240, 362), (275, 325), (300, 312), (352, 300), (361, 306), (355, 320), (300, 345), (270, 365), (256, 386)]
LIMB = [(40, 300), (60, 285), (90, 252), (125, 215), (148, 194), (152, 197), (130, 222), (95, 258), (65, 295), (58, 310)]
MOSSLOG = [(40, 650), (60, 628), (110, 610), (180, 585), (205, 560), (240, 570), (250, 600), (200, 630), (130, 660), (60, 660)]
BRANCHES = [[(0, 565), (20, 575), (60, 630), (100, 660), (145, 710), (160, 722), (130, 722), (95, 680), (50, 635), (0, 583)],
            [(0, 663), (40, 685), (100, 705), (180, 742), (250, 780), (330, 815), (420, 850), (500, 890), (560, 920), (620, 941), (430, 941), (400, 905), (340, 885), (300, 860), (255, 830), (190, 805), (140, 768), (80, 738), (0, 700)],
            [(360, 825), (450, 838), (560, 860), (640, 866), (760, 860), (770, 880), (700, 893), (620, 890), (540, 885), (450, 860), (380, 838)]]
BACKLOGS = [[(735, 408), (790, 396), (850, 402), (925, 400), (955, 388), (972, 380), (974, 362), (990, 374), (1010, 378), (1150, 378), (1320, 386), (1320, 428), (1180, 428), (1060, 420), (1030, 425), (1040, 440), (980, 442), (900, 445), (820, 440), (830, 412), (800, 405)]]; HIDDEN = [(1512, 388), (1600, 390), (1680, 390), (1680, 432), (1560, 428), (1516, 416)]      # a log almost wholly under leaves in the master: litter instead
RIGHTLOG = [(1088, 490), (1100, 484), (1125, 485), (1160, 498), (1250, 512), (1330, 545), (1400, 556), (1500, 570), (1600, 585), (1672, 600), (1672, 672), (1600, 650), (1520, 628), (1440, 622), (1400, 610), (1340, 600), (1290, 590), (1250, 575), (1240, 555), (1190, 540), (1140, 530), (1100, 515)]
ROOTS = [(1322, 350), (1505, 350), (1512, 395), (1525, 430), (1548, 460), (1570, 485), (1598, 515), (1560, 520), (1520, 505), (1515, 520), (1500, 525), (1460, 522), (1430, 515), (1390, 500), (1370, 520), (1330, 520), (1300, 510), (1280, 500), (1265, 490), (1290, 460), (1305, 430), (1313, 390)]
# living trunks and the standing snag: rows with left and right edge, read from the master at three times its size
NEAR = dict(hornbeam_a=[(0, 346, 379), (100, 345, 378), (200, 343, 376), (300, 342, 377), (350, 342, 378), (385, 340, 383), (405, 333, 388), (413, 330, 392)], hornbeam_b=[(0, 438, 455), (100, 442, 461), (200, 444, 463), (300, 446, 467), (380, 449, 474), (405, 450, 478)],
            oak=[(0, 579, 669), (100, 579, 670), (200, 578, 674), (250, 576, 677), (300, 573, 680), (340, 570, 682), (380, 560, 684), (410, 545, 690), (434, 528, 692)], hornbeam_c=[(0, 707, 741), (85, 700, 735), (120, 699, 733), (200, 690, 726), (270, 681, 721), (330, 676, 712), (380, 670, 706), (410, 663, 712), (434, 657, 717)],
            sapling=[(0, 1262, 1276), (20, 1260, 1274), (100, 1257, 1271), (150, 1255, 1271), (200, 1254, 1270), (300, 1247, 1263), (400, 1236, 1255), (460, 1229, 1248), (497, 1219, 1245)], giant_oak=[(0, 1342, 1492), (100, 1340, 1492), (200, 1334, 1493), (300, 1328, 1496), (350, 1322, 1503), (390, 1313, 1512)])
FAR = dict(a=[(0, 14, 32), (130, 16, 35), (300, 18, 40)], b=[(0, 66, 78), (150, 66, 80), (300, 70, 82)], c=[(0, 165, 203), (100, 166, 203), (200, 168, 206), (300, 167, 210), (352, 164, 214)], d=[(0, 222, 237), (100, 215, 229), (200, 211, 222), (335, 213, 225)], e=[(0, 257, 273), (100, 257, 272), (350, 255, 272)], f=[(0, 485, 493), (330, 484, 496)], g=[(0, 751, 764), (270, 749, 766), (374, 743, 764)], h=[(0, 865, 875), (355, 866, 880)], i=[(0, 919, 928), (230, 925, 936), (372, 930, 939)],
           j=[(0, 944, 956), (100, 959, 972), (200, 969, 983), (250, 973, 985), (376, 982, 993)], k=[(0, 1004, 1017), (100, 1002, 1015), (200, 1000, 1013), (376, 997, 1007)], l=[(0, 1035, 1050), (100, 1030, 1056), (130, 1026, 1051), (200, 1020, 1047), (300, 1012, 1042), (380, 1002, 1040)], m=[(0, 1067, 1080), (100, 1064, 1077), (200, 1058, 1073), (380, 1050, 1063)], snag=[(22, 1092, 1121), (100, 1087, 1123), (200, 1083, 1122), (300, 1078, 1122), (350, 1077, 1124), (384, 1072, 1127)],
           n=[(0, 1138, 1153), (100, 1136, 1156), (150, 1135, 1154), (230, 1132, 1149), (300, 1127, 1146), (384, 1121, 1145)], o=[(0, 1193, 1224), (100, 1191, 1222), (200, 1190, 1220), (300, 1187, 1218), (384, 1184, 1218)], p=[(0, 1585, 1635), (80, 1580, 1630), (100, 1579, 1629), (200, 1573, 1624), (300, 1565, 1619), (398, 1555, 1615)])

# rows where the bark is seen without leaves; the other far trunks borrow bark of a clean one
CLEAN = dict(c=[(214, 312)], o=[(205, 372)], l=[(132, 180), (206, 262), (336, 374)], p=[(26, 90), (226, 330)], n=[(236, 372)], snag=[(50, 180), (222, 376)], hornbeam_a=[(0, 74), (124, 292), (326, 404)], hornbeam_b=[(162, 384)], sapling=[(212, 398)])
BORROW = dict(a='c', b='o', d='n', e='c', f='hornbeam_b', g='o', h='hornbeam_a', i='c', j='hornbeam_b', k='c', m='o')


def noise(s, seed): v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def poly(p, f=.6):
    m = np.zeros((H * 2, W * 2), np.uint8); cv2.fillPoly(m, [np.round(np.array(p, float) * 2).astype(np.int32)], 255); return g(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) / 255., f).astype(np.float32)


def shiftfill(s, m):
    """Continue the surroundings over mask m with shifted pieces of the same picture (deterministic)."""
    cv2.setRNGSeed(1); d = np.zeros(s.shape, np.uint8); cv2.xphoto.inpaint(cv2.cvtColor(s.round().clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB), np.where(m, 0, 255).astype(np.uint8), d, cv2.xphoto.INPAINT_SHIFTMAP); q = cv2.cvtColor(d, cv2.COLOR_LAB2RGB).astype(np.float32); a = np.maximum(g(m * 1., 1.), m)[..., None]; return s * (1 - a) + q * a


def edges(p): p = np.array(p, float); yy = np.arange(H); return np.interp(yy, p[:, 0], p[:, 1]), np.interp(yy, p[:, 0], p[:, 2]), int(p[0, 0]), max(int(p[-1, 0]), 386)


def trunk(c, leaf, p, ragged=False, clean=(), donor=None):
    """Straighten the trunk, remove what hangs in front of it, put it back. Returns colour, alpha and the straightened bark."""
    l, r, y0, y1 = edges(p); w = int(max((r - l)[y0:y1 + 1])) + 1; u = (np.arange(w) + .5) / w; yy = np.arange(y0, min(y1 + 1, H)); mx = (l[yy][:, None] + u[None] * (r - l)[yy][:, None] - .5).astype(np.float32); my = np.repeat(yy[:, None], w, 1).astype(np.float32)
    s = cv2.remap(c, mx, my, cv2.INTER_CUBIC); own = s.copy(); m = cv2.remap(leaf.astype(np.float32), mx, my, cv2.INTER_LINEAR) > .25; m = ndi.binary_dilation(m, iterations=2); m[yy > p[-1][0]] = True; m |= ~np.any([(yy >= a) & (yy < b) for a, b in clean], 0)[:, None] if clean else False; n = len(yy)
    # nearest clean rows of the same column, mirrored; long gaps take bark from further along the trunk
    good = ~m; seen = ~m; out = s.copy(); idx = np.arange(n)
    for off in (0, 17, 41, 73, 109, 151, 190, 223, 251, 283, 317, 349, 377):
        for sg in (1, -1):
            t = idx + sg * off; t = np.where(t < 0, -t, t); t = np.where(t >= n, 2 * n - 2 - t, t).clip(0, n - 1); cand = s[t]; ok = seen[t] & ~good & (off > 0); out[ok] = cand[ok]; good = good | ok
    k = max(1.2, w / 22); lowm = lambda v, q: np.dstack([g(v[..., i] * q, (9, k)) for i in range(3)]) / np.maximum(g(q * 1., (9, k)), 1e-3)[..., None]
    lf = lowm(s, (~m) * 1.); lb = lowm(out, np.ones(m.shape)); a = np.maximum(g(m * 1., (1.5, .8)), m)[..., None]; far = np.maximum(g((~m) * 1., (9, k)), 0)[..., None]; fixed = out + (lf - lb) * ss(.02, .2, far); s = s * (1 - a) + fixed * a
    lu = (s @ L)[..., None]; s = np.where((s[..., 1:2] > s[..., 0:1] + 5) & (s[..., 2:3] > .42 * s[..., 1:2]), np.dstack([s[..., 0] + 2, s[..., 1] - 2.5, s[..., 2]]), s); s = np.clip(s, 4, 236)
    if donor is not None: q = np.pad(donor, ((0, max(0, n - len(donor))), (0, 0), (0, 0)), mode='reflect')[:n]; q = cv2.resize(np.roll(q, w * 7, 0) if n == len(donor) else q, (w, n), interpolation=cv2.INTER_AREA); s = q * np.clip(np.median(own @ L) / np.median(q @ L), .72, 1.05)
    v = np.clip((Y - y0) / 1., 0, n - 1).astype(np.float32); uu = ((X + .5 - l[:, None]) / (r - l)[:, None] * w - .5).astype(np.float32); col = cv2.remap(s.astype(np.float32), np.clip(uu, 0, w - 1), v, cv2.INTER_LINEAR)
    al = np.clip(X + .5 - l[:, None] + .1, 0, 1) * np.clip(r[:, None] - X - .5 + .6, 0, 1) * (Y >= y0) * (Y <= y1); al = al * ss(0, 2, Y - 24 - 9 * np.abs(noise((.01, 1.6), 44)) - 5 * np.abs(noise((.01, .8), 45))) if ragged else al; return col, g(al, .45) * (Y >= y0), s


def far_forest(barks):
    """Leafless forest behind the clearing: stems and twigs at many distances, each paler with distance."""
    r = np.random.default_rng(41); P = np.zeros((H, W, 4), np.float32); hz = np.array([156, 157, 150.], np.float32)
    def put(rgb, a, x0, y0):
        h, w = a.shape; xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xa >= xb or ya >= yb: return
        c, q = rgb[ya - y0:yb - y0, xa - x0:xb - x0], a[ya - y0:yb - y0, xa - x0:xb - x0, None]; d = P[ya:yb, xa:xb]; d[..., :3] = c * q + d[..., :3] * (1 - q); d[..., 3:] = q + d[..., 3:] * (1 - q)
    t = np.array(Image.open(TWIGS).convert('RGBA').crop((236, 118, 1004, 600))).astype(np.float32); ta = t[..., 3:] / 255.; tl = (t[..., :3] @ L); td = np.clip((g(tl, 5) - tl) / 14 + .45, 0, 1) * ta[..., 0] + ss(4, 14, tl - g(tl, 4)) * ta[..., 0]; yy, xx = np.mgrid[-1:1:td.shape[0] * 1j, -1:1:td.shape[1] * 1j]; td = np.clip(td, 0, 1) * ss(1.0, .55, np.hypot(xx, yy)); td = np.where(td > .02, td, 0).astype(np.float32)
    soil = np.array([124, 110, 92.], np.float32); hz = np.array([158, 157, 149.], np.float32); wall = (hz + (soil * .75 + hz * .25 - hz) * ss(338, 384, Y + 5 * noise((3, 40), 46))[..., None]).astype(np.float32)
    ramp = ss(20, 215, Y + 14 * noise((30, 60), 42)); glade = ss(1.3, .5, np.hypot((X - 814) / 72, (Y - 60) / 130)); ramp = ramp * (1 - .92 * glade); P[..., 3] = ramp * .96; P[..., :3] = (wall + 3 * noise((8, 30), 43)[..., None]) * P[..., 3:]
    n = 120; dep = np.sort(r.random(n) ** 1.5); xs = (np.argsort(r.random(n)) + 2.4 * r.random(n)) / n * W
    for i, (d, x) in enumerate(zip(dep, xs)):
        if 762 < x < 866: x = 744 - 20 * r.random() if x < 814 else 884 + 20 * r.random()                  # an opening for the sun and the moon
        w = 2.4 + 15 * d ** 1.7; foot = int(356 + 28 * d); haze = .80 - .52 * d; lean = r.normal() * .02; b = barks[int(r.integers(len(barks)))]; k = max(1, int(round(w))); s = cv2.resize(b, (k, foot + 1), interpolation=cv2.INTER_AREA); s = s[:, ::-1] if r.random() < .5 else s
        tw = int(70 + 190 * d + 60 * r.random()); th = int(tw * (.95 + .6 * r.random())); q = cv2.resize(td[:, ::-1] if r.random() < .5 else td, (tw, th), interpolation=cv2.INTER_AREA) * (.55 + .4 * d); y0 = int(-.35 * th + r.random() * 150 * (1 - .4 * d) - 30); put(np.full((th, tw, 3), 1, np.float32) * (np.array([84, 74, 62.], np.float32) * (1 - haze) + hz * haze), q.astype(np.float32), int(x - tw / 2), y0)
        if r.random() < .5: tw2 = int(26 + 60 * d + 30 * r.random()); q = cv2.resize(td, (tw2, int(tw2 * 1.1)), interpolation=cv2.INTER_AREA) * (.5 + .3 * d); xx = int(r.random() * W); put(np.full(q.shape + (3,), 1, np.float32) * (np.array([92, 78, 62.], np.float32) * (1 - haze) + hz * haze), q.astype(np.float32), xx, foot - q.shape[0] + 2)
        W2 = k + 6; a = np.zeros((foot + 1, W2 + 24), np.float32); yy = np.arange(foot + 1)[:, None]; cx = 12 + W2 / 2 + lean * (yy - foot) + .8 * np.sin(yy / 47. + i); hw = w / 2 * (.72 + .28 * yy / foot + .5 * np.exp(-(foot - yy) / 7.)); ax = np.arange(W2 + 24)[None] + .5; a = (np.clip(hw - np.abs(ax - cx) + .5, 0, 1) * np.clip(w / 1.5, 0, 1)).astype(np.float32); ui = np.clip(((ax - cx) / np.maximum(hw, .5) * .5 + .5) * k - .5, 0, k - 1).astype(np.float32); col = cv2.remap(s, np.broadcast_to(ui, a.shape).astype(np.float32).copy(), np.broadcast_to(yy, a.shape).astype(np.float32).copy(), cv2.INTER_LINEAR)
        put(col * (1 - haze) * .92 + hz * haze, a, int(x - 12 - W2 / 2), 0)
    a = P[..., 3]; return P[..., :3] / np.maximum(a, 1e-4)[..., None], a


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); s = g(c, (.7, .7, 0)); lu = c @ L; gr = s[..., 1] - s[..., 0]; bg = s[..., 2] / (s[..., 1] + 1)
    wood = np.max([poly(p) for p in [GIANT, STUB, LIMB, MOSSLOG, *BRANCHES, *BACKLOGS, RIGHTLOG, ROOTS]], 0); living = np.max([edges_alpha(NEAR[k]) for k in NEAR], 0); farw = np.max([edges_alpha(FAR[k]) for k in FAR], 0)
    mossy = ss(.47, .38, g(bg, 1.2)); leaf_open = ss(1, 9, gr); leaf_wood = ss(5, 13, gr) * np.maximum(1 - mossy, 0)
    bl = np.max([poly(p) for p in BACKLOGS], 0) * (Y > np.where(X > 1500, 396, 401)); leaf_wood = np.maximum(leaf_wood, bl * ss(3, 9, gr) * ss(52, 66, g(lu, .8)))
    # leaves are blobs, moss flecks are grains
    leaf_wood = np.where(ndi.uniform_filter(leaf_wood, 5) > .32, leaf_wood, 0); onw = np.maximum(wood, living); on = lambda a, b, q: a * (1 - q) + b * q
    bark = np.maximum(ss(4, 10, gr) * np.maximum(ss(80, 96, g(lu, .8)), ss(.36, .44, bg)), ss(4, 10, gr) * ((X > 570) & (X < 672) & (Y < 128) | (X > 695) & (X < 745) & (Y < 75) | (X > 1240) & (X < 1280) & (Y < 470) | (X < 480) & (Y < 372))); leaf_wood = np.where((living > .5) & (wood < .5), np.where(ndi.uniform_filter(bark, 5) > .22, bark, 0), leaf_wood); leaf = on(leaf_open, leaf_wood, onw); leaf = np.where((farw > .5) & (onw < .5), ss(2, 7, gr), leaf)
    # ground: litter
    line = np.interp(X, [0, 330, 700, 830, 1010, 1310, 1500, 1672], [398, 398, 392, 384, 378, 382, 388, 390]).astype(np.float32); cover = ndi.binary_dilation(ndi.binary_closing(leaf > np.where(Y > 640, .1, .3), iterations=1), iterations=2) & (wood < .5); cover = ndi.binary_opening(~cover, iterations=1); cover = (~cover | (poly(HIDDEN) > .3)) & (wood < .5)
    low = c[640:].copy(); hole = cover[640:].copy(); tile = shiftfill(c[800:941, 640:1420].copy(), (ndi.binary_dilation(leaf > .25, iterations=3) | (wood > .3))[800:941, 640:1420]); tile = g(tile, (.7, .7, 0)); tile = tile + 1.1 * (tile - g(tile, (1.6, 1.6, 0))); tl = tile @ L; tile = tile * (np.median(tl) / np.maximum(g(tl, 22), 20))[..., None]; th, tw = tile.shape[:2]; big = np.zeros((700, 2600, 3), np.float32); bw = np.full((700, 2600, 1), 1e-4, np.float32); q = np.random.default_rng(49)
    for i in range(1500):              # the master's litter in overlapping scraps, so no pattern repeats
        h, w = 84, 130; y, x, sy, sx = int(q.integers(-40, 660)), int(q.integers(-60, 2540)), int(q.integers(0, th - h)), int(q.integers(0, tw - w)); pc = tile[sy:sy + h, sx:sx + w]; pc = pc[:, ::-1] if q.random() < .5 else pc; yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; m = np.clip(1.25 - np.hypot(xx, yy) + .22 * g(q.normal(size=(h, w)), 4) * 14, 0, 1)[..., None] ** 2 * 6; m = np.clip(m, 0, 1); ya, xa, yb, xb = max(y, 0), max(x, 0), min(y + h, 700), min(x + w, 2600); mm = m[ya - y:yb - y, xa - x:xb - x]; big[ya:yb, xa:xb] = big[ya:yb, xa:xb] * (1 - mm) + pc[ya - y:yb - y, xa - x:xb - x] * mm; bw[ya:yb, xa:xb] = np.maximum(bw[ya:yb, xa:xb], mm)
    big = np.where(bw > .5, big, np.median(tile, (0, 1))).astype(np.float32); th, tw = big.shape[:2]
    out = 0; wt = 0; rows = [372, 384, 398, 414, 433, 456, 484, 518, 560, 612, 676, 756, 856, 980]; rng = np.random.default_rng(50); wy = Y + 7 * noise((4, 26), 51) * ss(380, 560, Y)
    for i, y0 in enumerate(rows):      # one scale per band of rows, so the leaves keep their shape
        k = max((y0 - 335) / 530., .07); lo, hi = rows[i - 1] if i else 330, rows[i + 1] if i + 1 < len(rows) else 1100; w = np.clip(np.minimum((wy - lo) / (y0 - lo), (hi - wy) / (hi - y0)), 0, 1); w = (w ** 3)[..., None] if i else (np.maximum(w, wy < y0) ** 3)[..., None]
        sg = .42 / k if k < .95 else .01; q = g(big, (sg, sg, 0)); u = (X / k + rng.integers(4000)) % tw; v = ((Y - y0) / k + rng.integers(700)) % th; q = cv2.remap(np.pad(q, ((0, 1), (0, 1), (0, 0)), mode='wrap').astype(np.float32), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR); out = out + q * w; wt = wt + w
    fill = out / np.maximum(wt, 1e-4); low = np.where((ndi.binary_dilation(wood > .1, iterations=3))[640:, :, None], fill[640:], low); lit = shiftfill(low, hole & (wood[640:] < .5)); bad = g((ndi.binary_dilation(ndi.binary_opening((lit @ L < 24) & hole, iterations=1), iterations=4)) * 1., 1.5)[..., None]; lit = lit * (1 - np.minimum(bad * 1.5, 1)) + fill[640:] * np.minimum(bad * 1.5, 1); near = ss(660, 700, Y)[..., None]; f2 = c.copy(); f2[640:] = lit; fill = fill * (1 - near) + f2 * near
    shade = g(np.where(cover, lu * .86, lu), (9, 14)); shade = np.clip(shade / 92., .42, 1.22)[..., None]; bright = np.clip(g(fill @ L, (9, 14)) / 92., .6, 1.4)[..., None]; fill = fill * (1 - near) * shade / bright + fill * near * np.clip(shade / bright, .7, 1.1); hz = (ss(520, 380, Y) * .30)[..., None]; fill = fill * (1 - hz) + np.array([138, 130, 114.]) * hz
    cw = np.maximum(g(cover * 1., 1.), cover)[..., None]; midgreen = ss(640, 560, Y)[..., None] * (1 - wood[..., None]); cw = np.maximum(cw, midgreen * ss(-6, 3, g(gr, 3))[..., None]); ground = c * (1 - cw) + fill * cw
    # wood: small leaves removed, the piece of log behind them continued
    wm = ndi.binary_dilation(leaf_wood > .3, iterations=2) & (wood > .3); full = np.where((wood > .3)[..., None], c, ground); boxes = [(0, 280, 420, 560), (180, 500, 560, 720), (0, 540, 640, 941), (832, 380, 1230, 442), (1060, 470, 1672, 680), (900, 600, 1672, 850), (1240, 345, 1610, 530)]
    for x0, y0, x1, y1 in boxes: m = wm[y0:y1, x0:x1]; full[y0:y1, x0:x1] = shiftfill(full[y0:y1, x0:x1], m) if m.any() else full[y0:y1, x0:x1]
    rim = (wood > .02) & (ndi.binary_erosion(wood > .9, iterations=3) == 0); sp = rim & (full[..., 1] > full[..., 0] - 2) & (full[..., 2] > .4 * full[..., 1]); full[sp] = np.stack([full[..., 0] + 3, np.minimum(full[..., 1], full[..., 0] - 3), full[..., 2]], -1)[sp]; ground = np.clip(full, 4, 238)
    sat = (s[..., 1] - s[..., 2]) / np.maximum(s @ L, 20); fl = np.maximum(np.maximum(leaf, ss(.50, .62, sat)), ss(8, 13, gr)); trunks = {k: trunk(c, fl if k in FAR else leaf, p, k == 'snag', CLEAN.get(k, ())) for k, p in {**FAR, **NEAR}.items() if k not in BORROW}; trunks.update({k: trunk(c, fl, FAR[k], donor=trunks[v][2].astype(np.float32)) for k, v in BORROW.items()}); trunks = {k: trunks[k] for k in [*FAR, *NEAR]}
    for k, y in (('hornbeam_a', 366), ('hornbeam_b', 372), ('sapling', 480)): q, a, b = trunks[k]; e = (ss(1, 7, q[..., 1] - q[..., 0]) * ss(y, y - 12, Y) * .85)[..., None]; trunks[k] = (q * (1 - e) + (q @ L)[..., None] * np.array([1.03, 1.0, .74]) * e, a, b)
    e = (np.maximum(poly(LIMB, 1.), poly(STUB, 1.) * (X > 232)) * ss(-4, 5, ground[..., 1] - ground[..., 0]) * .9)[..., None]; ground = ground * (1 - e) + (ground @ L)[..., None] * np.array([1.05, 1.0, .72]) * e
    for k in FAR:                       # bark, not leaves: green taken out, a touch of haze
        q, a, b = trunks[k]; e = ss(1, 6, q[..., 1] - q[..., 0])[..., None]; q = q * (1 - e) + (q @ L)[..., None] * np.array([1.04, 1.0, .82]) * e * .92; trunks[k] = (q * .90 + np.array([150, 150, 142.]) * .10, a, b)
    # under the standing trees the clearing continues; the roots of the giant oak go with its trunk
    under = np.max([g(edges_alpha(NEAR[k], 3), 1.5) for k in NEAR] + [poly([(x + (4 if x > 1400 else -4), y + 3) for x, y in ROOTS], 1.5)], 0) * (1 - poly(GIANT)) * (Y > 370); under = np.clip(under * 1.6, 0, 1)[..., None]; roots = ground.copy(); ground = ground * (1 - under) + (fill * .74) * under
    fc, fa = far_forest([trunks[k][2].astype(np.float32) for k in ('c', 'o', 'hornbeam_a', 'hornbeam_b', 'p', 'l', 'n')])
    logs = np.max([poly(p) for p in BACKLOGS], 0); main = np.maximum(ss(-9, 9, Y - line + 2.5 * noise((2, 9), 61)), logs * (Y < 450)); main[Y > line + 10] = 1; fl = np.interp(X, [0, 40, 50, 1088, 1089, 1672], [420, 420, 2000, 2000, 2000, 2000]); body = [poly(p) for p in (GIANT, STUB, LIMB, RIGHTLOG)]
    lower = np.interp(X, [0, 60, 120, 200, 560, 700, 830, 1000, 1200, 1500, 1672], [372, 400, 460, 540, 700, 760, 600, 640, 690, 740, 790]).astype(np.float32); lower2 = np.interp(X, [1070, 1100, 1250, 1400, 1672], [560, 545, 570, 600, 640]).astype(np.float32); lower = np.where(X > 1090, np.minimum(lower, lower2), np.where(X > 1000, np.minimum(lower, 640 - (X - 1000) * .8), lower)); front = np.maximum(np.max(body, 0), ss(-3, 3, Y - lower + 2 * noise((2, 5), 62))); left = poly([(0, 296), (24, 300), (52, 340), (60, 400), (0, 410)], 1.2) * ss(118, 80, g(lu, .6)) * ss(4, -2, gr); front = np.maximum(front, left); ground_plane = main; main = 1 - (1 - main) * (1 - front)
    A = fa * (1 - main) + main; col = (fc * (fa * (1 - main))[..., None] + ground * main[..., None]) / np.maximum(A, 1e-4)[..., None]
    rgba = lambda v, q: np.dstack([v, q * 255]).round().clip(0, 255).astype(np.uint8); F, N = rgba(fc, fa), rgba(ground, main); F[F[..., 3] == 0] = 0; N[N[..., 3] == 0] = 0; im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=ground_plane, front=front), raw=c, leaf=leaf, leaf_wood=leaf_wood, cover=cover, wood=wood, living=living, farw=farw, trunks=trunks, fl=fl, sat=sat, fill=fill, cw=cw[..., 0], roots=roots, line=line, lu=lu, gr=gr, bg=bg, midgreen=midgreen[..., 0])


def edges_alpha(p, grow=0): l, r, y0, y1 = edges(p); return (np.clip(X + 1 - l[:, None] + grow, 0, 1) * np.clip(r[:, None] - X + grow, 0, 1) * (Y >= y0) * (Y <= y1 + grow)).astype(np.float32)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

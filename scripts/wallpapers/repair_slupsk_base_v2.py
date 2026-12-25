#!/usr/bin/env python3
"""Slupsk, New Town Hall BASE V2. Frontal frame with the real composition of the building; no photo pixels of the town hall, no generation.

The generated master of 2026-12-07 showed a different building (small right gable, open gallery, corner tower, side gates). Proportions, storeys, gables, tower top and portal were
measured on a 335 px preview of a photograph that was only looked at (https://spottinghistory.com/view/2306/slupsk-town-hall); the openly licensed photo on Wikimedia Commons (Tomasz Gorny, CC BY-SA 3.0 PL) was refused with 429.
Material of our own master: brick, roof tiles, panes, copper turret, blind arches. Drawn at three times the frame resolution: gables, piers, lancets, tracery, clock, portal, ledges, lanterns.
Houses on the left, one on the right and paving: our own houses and paving from the Zielona Gora scene (its photographed town hall is not used). Tenement on the right: our own Lublin scene.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import repair_legnica_base_v2 as L
from repair_legnica_base_v2 import H, S, W, X, Y, arc, lum, noise, up

REPO = Path(__file__).resolve().parents[2]; SC = REPO / 'assets/wallpapers/scenes'
SRC = REPO / 'assets/wallpapers/candidates/slupsk-ratusz-local-intake-c17197d0dd429948/master.png'
L.Q, L.PX, L.PY = 1., 0., 0.                                                    # the drawing sheet works directly in frame pixels
FOOT = 812.; BR = TI = M = None
B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
COPPER, DARK, CREAM, SLATE = (92, 122, 108), (44, 48, 48), (214, 207, 192), (74, 74, 78)
PANES = [[(622, 562), (653, 565), (653, 626), (622, 624)], [(669, 566), (698, 569), (697, 630), (669, 628)], [(405, 458), (424, 459), (424, 520), (405, 519)], [(434, 460), (451, 461), (451, 522), (434, 521)], [(625, 720), (697, 722), (697, 797), (625, 797)], [(776, 722), (842, 724), (842, 799), (776, 799)]]
LAMPS = [(664, 868, 150), (1064, 868, 150)]                                     # foot x, foot y, height
BEDS = [[(-5, 838), (352, 838), (330, 874), (-5, 874)], [(1318, 838), (1677, 838), (1677, 874), (1340, 874)]]
WIN = []                                                                        # every pane: name, polygon (filled while drawing)


def materials():
    """Brick quilted from the walls of our master, roof tiles laid flat."""
    global BR, TI, M
    M = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); L.MASTER = M; k = .55; h, w = int(H / k) + 80, int(W / k) + 80; o, n = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); rng = np.random.default_rng(5)
    src = [M[660:688, 600:1010], M[280:320, 1062:1160], M[410:455, 1130:1172], M[600:660, 1050:1075], M[340:400, 1050:1078], M[690:800, 335:395], M[545:640, 335:392]]; src = [(q - cv2.GaussianBlur(q, (0, 0), 12)) for q in src]; ph, pw = 20, 24; win = np.clip(np.outer(np.hanning(ph + 2)[1:-1], np.hanning(pw + 2)[1:-1]) * 2.4, 0, 1).astype(np.float32) + 1e-4
    for y in range(0, h - ph, 12):
        for x in range(0, w - pw, 15): p = src[rng.integers(len(src))]; a, b = rng.integers(0, p.shape[0] - ph + 1), rng.integers(0, p.shape[1] - pw + 1); q = p[a:a + ph, b:b + pw]; o[y:y + ph, x:x + pw] += q * win[..., None]; n[y:y + ph, x:x + pw] += win ** 2
    t = o / np.sqrt(np.maximum(n, 1e-6))[..., None]; t = cv2.resize(t[:int(H / k), :int(W / k)], (W * S, H * S), interpolation=cv2.INTER_CUBIC); f = up(.055 * noise(26, 11) + .035 * noise((3, 9), 12) + .03 * noise((26, 2.2), 13)); L.GRAIN = (t.mean(-1) / t.mean(-1).std()).astype(np.float32)
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S; row = np.floor(yy / 2.); u = xx / 5.2 + .5 * (row % 2); one = np.sin(np.floor(u) * 12.9898 + row * 78.233) * 43758.5453; one = one - np.floor(one); joint = np.maximum(((yy / 2.) % 1) > .78, ((u % 1) > .93) * .8); v = (one - .5) * 26 * (1 - joint) + 15 * joint - 17 * (one > .93) * (1 - joint); BR = np.dstack([v * k for k in (1.1, .92, .84)]) + t * .16; BR = np.dstack([BR, f]).astype(np.float32)
    q = L.warp([(735, 352), (850, 374), (850, 422), (735, 402)], 520, 230); TI = np.concatenate([np.concatenate([q, q[:, ::-1]], 1)] * 1, 0); TI = np.concatenate([TI, TI[::-1]], 0)


def brick(tone=(156, 84, 62), k=1.): tone = np.float32(tone); tone = .10 * tone.mean() + .90 * tone * np.float32([.97, 1., 1.03]); return lambda z: np.float32(tone) * (1 + BR[z][..., 3:]) + BR[z][..., :3] * k
def tile(tone=(166, 92, 66)): q = L.tiles(None, tone, 2.5); return lambda z: q(z) * (1 + 1.4 * BR[z][..., 3:]) + TI[tuple(np.mgrid[z] % np.array(TI.shape[:2])[:, None, None])] * .10 - 9
def plast(tone=CREAM, k=2.): return lambda z: np.float32(tone) * (1 + .5 * BR[z][..., 3:]) + L.GRAIN[z][..., None] * k


def head(cx, w, top, bot, kind='round', d=0.):
    """Outline of an opening: round, pointed or flat-arched head; d grows it."""
    a = w / 2 + d; t = top - d
    if kind == 'round': p = arc(cx, t + a, a, a)
    elif kind == 'seg': p = arc(cx, t + .55 * a, a, .55 * a)
    elif kind == 'point': r = 2 * a; p = [(cx + a - r + r * np.cos(v) - 0, t + 1.732 * a - r * np.sin(v)) for v in np.linspace(0, np.pi / 3, 18)]; p = [(2 * cx - x, y) for x, y in p] + p[::-1]
    else: p = [(cx - a, t), (cx + a, t)]
    return p + [(cx + a, bot + d * (d < 0)), (cx - a, bot + d * (d < 0))]


def pane(s, name, p, n, bars=(1, (.36,)), frame=1.5, white=(206, 203, 194)):
    """Panes of our master behind a pale wooden cross, shaded under the arch."""
    z, m = s.mask(p); q = np.array(p) * S; (x0, y0), (x1, y1) = q.min(0), q.max(0); t = L.warp(PANES[n % len(PANES)], max(round(x1 - x0), 4), max(round(y1 - y0), 4)); g = lum(cv2.GaussianBlur(t, (0, 0), 1.2)); g = (g - g.mean()) * .75 + 82; v = g * np.float32([.86, .97, 1.06]); A = np.float32([[1, 0, x0 - z[1].start], [0, 1, y0 - z[0].start]]); v = cv2.warpAffine(v.astype(np.float32), A, (m.shape[1], m.shape[0]), borderMode=cv2.BORDER_REPLICATE); s.put(z, m, v, 3); WIN.append((name, p))
    e = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / S; X0, X1, Y0, Y1 = x0 / S, x1 / S, y0 / S, y1 / S; yy, xx = np.mgrid[z].astype(np.float32) / S; k = np.clip((frame - e) * S + .5, 0, 1); w = X1 - X0; h = Y1 - Y0
    for i in range(1, bars[0] + 1): k = np.maximum(k, np.clip((frame * .5 - np.abs(xx - X0 - w * i / (bars[0] + 1))) * S + .5, 0, 1))
    for f in bars[1]: k = np.maximum(k, np.clip((frame * .5 - np.abs(yy - Y0 - h * f)) * S + .5, 0, 1))
    s.put(z, m * k, np.float32(white) + L.GRAIN[z][..., None] * 2, 9); sh = cv2.GaussianBlur(np.roll(m, (round(2.2 * S), round(1.2 * S)), (0, 1)), (0, 0), .8 * S); s.c[z] *= (1 - .42 * m * (1 - sh))[..., None]


def opening(s, name, cx, w, top, bot, kind='round', n=0, ring=3., bars=(1, (.36,)), sill=True, **kw):
    """Moulded brick surround, recess, pane, sloping sill."""
    o = head(cx, w, top, bot, kind, ring); s.shade([(x + 1, y + 1.2) for x, y in o], .84, .7); s.fill(o, brick((138, 70, 52), 1.2)); s.shade(head(cx, w, top, bot, kind, ring * .45), .72, .1); pane(s, name, head(cx, w, top, bot, kind), n, bars, **kw)
    if sill: s.fill(B(cx - w / 2 - ring, bot, cx + w / 2 + ring, bot + 3), (96, 88, 82), 4, 2); s.shade(B(cx - w / 2 - ring, bot + 3, cx + w / 2 + ring, bot + 6), .72, .4)


def blind(s, cx, w, top, bot, kind='round'):
    p = head(cx, w, top, bot, kind); s.shade(head(cx, w, top, bot, kind, .9), .70, .2); s.fill(p, plast(), 2); z, m = s.mask(p); sh = np.roll(m, (round(1.8 * S), round(1.1 * S)), (0, 1)); s.c[z] *= (1 - .34 * m * (1 - sh))[..., None]
def twin(s, cx, top, bot, w=6., g=2.6, kind='round'): [blind(s, cx + q * (w + g) / 2, w, top, bot, kind) for q in (-1, 1)]


def finial(s, x, y, w, tip, tone=(66, 78, 72)):
    """Steep cap with a ball on top of a pier whose upper edge is y."""
    s.fill(B(x - w / 2 - 1.4, y - 2, x + w / 2 + 1.4, y + 1.4), brick((130, 68, 52), 1)); s.shade(B(x - w / 2 - 1, y + 1.4, x + w / 2 + 1, y + 3.4), .7, .3); h = y - 2 - tip; p = [(x - w / 2 - .8, y - 2), (x - w * .16, y - 2 - h * .52), (x - .7, y - h * .78), (x + .7, y - h * .78), (x + w * .16, y - 2 - h * .52), (x + w / 2 + .8, y - 2)]; s.fill(p, tone, 4, 3); s.shade([(x + .3, y - h * .78), (x + w / 2 + .8, y - 2), (x + w * .12, y - 2)], .72, .2); s.fill(arc(x, tip + 3.2, 2.1, 2.3, 0, 2 * np.pi, 20), tone, 4, 2); s.fill(B(x - .5, tip - 1.5, x + .5, tip + 3), tone, 4)


def pier(s, x, w, top, bot, tone=(160, 87, 64)): s.shade(B(x + w / 2, top + 1, x + w / 2 + 2.4, bot), .74, .5); s.fill(B(x - w / 2, top, x + w / 2, bot), brick(tone)); s.shade(B(x + w * .22, top, x + w / 2, bot), .86, .3); s.fill(B(x - w / 2, top, x - w / 2 + .8, bot), brick((182, 104, 78)))
def ledge(s, x0, x1, y, h=9., tone=SLATE): s.fill([(x0 + 1.5, y), (x1 - 1.5, y), (x1, y + h), (x0, y + h)], tone, 4, 3); s.fill(B(x0 + 1, y, x1 - 1, y + 1.), (112, 112, 114), 4); s.shade(B(x0, y + h, x1, y + h + 4), .62, .7)
def lattice(s, p, d=4.2):
    """Diaper of glazed bricks and pale plaster."""
    z, m = s.mask(p); yy, xx = np.mgrid[z].astype(np.float32) / S; k = (np.abs(((xx + yy) / d) % 1 - .5) > .30) | (np.abs(((xx - yy) / d) % 1 - .5) > .30); v = np.where(k[..., None], np.float32([62, 44, 42]), np.float32([204, 196, 180])) + L.GRAIN[z][..., None] * 2; s.put(z, m, v, 2)
def gablet(s, cx, w, base, apex): p = [(cx - w / 2, base), (cx, apex), (cx + w / 2, base)]; s.fill([(cx - w / 2, base + 60)] + p + [(cx + w / 2, base + 60)], brick()); [s.fill([(cx + q * w / 2, base), (cx, apex - 1.2), (cx, apex + 1.4), (cx + q * (w / 2 - 1.4), base + 1.6)], (92, 62, 54), 4, 2) for q in (-1, 1)]; [s.fill(B(cx + q * w / 2 * t - 1.1, base + (apex - base) * (1 - t) - 2.4, cx + q * w / 2 * t + 1.1, base + (apex - base) * (1 - t) + .6), brick((128, 68, 52))) for q in (-1, 1) for t in (.3, .6, .9)]
def hole(s, cx, cy, r):
    """Cusped rosette through the free-standing gable: the sky is seen in it."""
    s.fill(arc(cx, cy, r + 2.6, r + 2.6, 0, 2 * np.pi, 40), brick((132, 70, 54), 1.2)); p = [(cx + (r if i % 2 else r * .80) * np.cos(np.pi * i / 13), cy + (r if i % 2 else r * .80) * np.sin(np.pi * i / 13)) for i in range(26)]; z, m = s.mask(p); s.a[z] *= 1 - m; rim = np.clip(np.roll(m, (-round(1.2 * S), -round(.6 * S)), (0, 1)) - 0, 0, 1) * (1 - m); s.c[z] *= (1 - .3 * rim)[..., None]
def disc(s, cx, cy, r): s.fill(arc(cx, cy, r + 2.6, r + 2.6, 0, 2 * np.pi, 40), brick((132, 70, 54), 1.2)); s.fill(arc(cx, cy, r, r, 0, 2 * np.pi, 40), (60, 62, 64), 4, 3); s.shade(arc(cx + .8, cy + 1.2, r * .8, r * .8, 0, 2 * np.pi, 30), .82, .4); [s.fill([(cx + r * np.cos(t) - .4, cy + r * np.sin(t)), (cx + r * np.cos(t) + .4, cy + r * np.sin(t)), (cx - r * np.cos(t) + .4, cy - r * np.sin(t)), (cx - r * np.cos(t) - .4, cy - r * np.sin(t))], (120, 116, 108), 4) for t in np.pi * np.arange(3) / 3 + .5]


def wall(s, x0, x1, y0, y1, tone=(156, 84, 62)): s.fill(B(x0, y0, x1, y1), brick(tone))


def left_wing(s):
    s.h = 1; x0, x1, c = 420, 554, 487; wall(s, x0, x1, 512, FOOT)
    for q, ap in ((-42, 456), (0, 384), (42, 456)): gablet(s, c + q, 38, ap + 26, ap); wall(s, c + q - 19, c + q + 19, ap + 26, 560)
    for q, top, tip, w in ((-63, 468, 440, 8), (-21, 396, 366, 7), (21, 396, 366, 7), (63, 468, 440, 8)): pier(s, c + q, w, top, 594); finial(s, c + q, top, w, tip)
    disc(s, c, 416, 7); twin(s, c, 431, 466); twin(s, c, 480, 518)
    for q in (-42, 42): disc(s, c + q, 490, 7); twin(s, c + q, 504, 522)
    for i, q in enumerate((-42, 0, 42)): opening(s, f'left_second_{i + 1}', c + q, 18, 548, 590, n=i)
    for q in (-42, 0, 42): ledge(s, c + q - 17, c + q + 17, 594, 8)
    for i, q in enumerate((-34, 34)): opening(s, f'left_first_{i + 1}', c + q, 22, 624, 666, n=i + 2); opening(s, f'left_ground_{i + 1}', c + q, 31, 696, 756, 'round', i + 4, bars=(2, (.42, .72))); opening(s, f'left_cellar_{i + 1}', c + q, 26, 783, 806, 'seg', i, bars=(1, ()), sill=False)
    s.fill(arc(c, 640, 2.4, 2.4, 0, 6.3, 16), DARK, 4)


def centre(s):
    s.h = 2; x0, x1 = 553, 808; s.fill([(548, 440), (x1 + 6, 440), (x1 + 6, 494), (548, 494)], tile(), 6); s.fill(B(548, 437, x1 + 6, 441), (134, 76, 60), 6, 3); s.shade(B(548, 441, x1, 446), .9, .5)
    s.fill([(549, 437), (549, 494), (556, 494), (556, 440)], brick((120, 64, 50))); wall(s, x0, x1, 492, FOOT)
    for i in range(6): x = 574 + 41.5 * i; s.shade([(x - 8, 488), (x + 3, 462), (x + 14, 490)], .72, .8); s.fill([(x - 9, 487), (x, 463), (x + 9, 487)], (78, 58, 52), 4, 3); s.fill([(x - 4.4, 486.5), (x, 473), (x + 4.4, 486.5)], (40, 38, 38), 4, 2); s.fill(B(x - .5, 457, x + .5, 466), DARK, 4)
    s.fill(B(x0, 489, x1, 493), (112, 112, 108), 4, 2); s.shade(B(x0, 493, x1, 497), .6, .5)
    for i in range(21):                                                                                                                                                                                     # frieze: small arches and pale slits
        x = 562 + 12.1 * i
        if i % 2 == 0: twin(s, x, 499, 514, 3.4, 1.6, 'flat')
        else: s.fill(head(x, 6, 501, 514, 'round'), brick((104, 56, 46), 1)); s.shade(head(x, 6, 501, 514), .7, .3)
    s.fill(B(x0, 516.5, x1, 519), brick((178, 100, 74))); s.shade(B(x0, 519, x1, 522), .7, .3)
    for i, (a, b) in enumerate(((561, 637), (645, 721), (729, 805))):
        s.shade(B(a - 1, 523, b + 1, 669), .8, .5); p = [(a, 668)] + [q for j in range(9) for q in ((a + (b - a) * j / 9, 527 + 3 * (j % 2 == 0)), (a + (b - a) * (j + 1) / 9, 527 + 3 * (j % 2 == 0)))] + [(b, 668)]; s.fill(p, plast((217, 211, 198)), 1); z, m = s.mask(p); s.c[z] *= (1 - .22 * m * (1 - np.roll(m, (round(2 * S), S), (0, 1))))[..., None]; c = (a + b) / 2
        for f, (t, u) in enumerate(((541, 588), (621, 666))):
            [s.fill(head(c + q * 11.5, 17, t, u, 'round', 3.4), brick((150, 78, 58), 1.2)) for q in (-1, 1)]; s.shade(head(c - 11.5, 17, t, u, 'round', 1.4), .8, .2); s.shade(head(c + 11.5, 17, t, u, 'round', 1.4), .8, .2)
            for k, q in enumerate((-1, 1)): pane(s, f"centre_{('second', 'first')[f]}_{2 * i + k + 1}", head(c + q * 11.5, 16, t, u), 2 * i + k + f); s.fill(B(c + q * 11.5 - 9.4, u - 1, c + q * 11.5 + 9.4, u + 2.6), (58, 60, 56), 4, 3)
        [s.fill(p, brick((120, 66, 52), 1)) for p in (B(c - 13, 599, c + 13, 604), B(c - 6, 597, c + 6, 611), [(c - 5, 611), (c + 5, 611), (c, 616)])]; s.fill(B(c - 3, 600, c + 3, 608), (188, 176, 156), 2, 2)
    for x in (641, 725):                                                                                                                                                                                    # checkered lisenes
        for j in range(24): s.fill([(x, 526 + 6 * j), (x + 2.6, 529 + 6 * j), (x, 532 + 6 * j), (x - 2.6, 529 + 6 * j)], (70, 48, 46) if j % 2 else (196, 186, 168), 2, 2)
    ledge(s, x0 + 3, x1, 669, 7, (58, 62, 60))
    for i, c in enumerate((599, 683, 767)): opening(s, f'centre_ground_{i + 1}', c, 46, 698, 746, 'round', i + 4, ring=4, bars=(3, (.48,)), sill=False); lattice(s, B(c - 24, 747, c + 24, 756)); s.shade(B(c - 24, 756, c + 24, 759), .7, .4); shop(s, f'centre_shop_{i + 1}', c, 46, 764, i)


def shop(s, name, c, w, top, n):
    s.fill(head(c, w, top, FOOT, 'seg', 4), brick((134, 70, 54), 1.2)); s.fill(head(c, w, top, FOOT, 'seg'), (34, 34, 36), 4, 2)
    for q in (-1, 1): pane(s, f"{name}{'a' if q < 0 else 'b'}", B(c + q * w * .25 - w * .2, top + 13, c + q * w * .25 + w * .2, FOOT - 9), n + 4, (0, ()), 1.2, (74, 60, 50))
    z, m = s.mask(head(c, w, top, FOOT, 'seg')); s.c[z] *= (1 - .45 * m * (1 - np.roll(m, (3 * S, 2 * S), (0, 1))))[..., None]


def tower(s):
    s.h = 3; x0, x1, c = 807, 949, 878; VX, VY = 1250., 735.
    # receding side with its own gable
    f = lambda x, y: (x, y + (VY - y) * (x - x1) / (VX - x1)); e = 34; g = (142, 72, 56); s.fill([f(x1 - 2, 196), f(x1 + 4, 178), f(x1 + 9, 178), f(x1 + 9, 158), f(x1 + 14, 140), f(x1 + 19, 140), f(x1 + 23, 158), f(x1 + 23, 182), f(x1 + e, 196), f(x1 + e, 600), f(x1 - 2, 600)], brick(g))
    for x in (6, 12, 18, 24): s.fill([f(x1 + x, 196), f(x1 + x + 3, 194), f(x1 + x + 3, 262), f(x1 + x, 262)], (178, 170, 156), 2, 2)
    s.fill([f(x1 + e - 5, 186), f(x1 + e, 186), f(x1 + e, 560), f(x1 + e - 5, 560)], brick((150, 78, 60))); [s.fill([f(x1 + 3 + 6 * i, 290), f(x1 + 6 + 6 * i, 290), f(x1 + 6 + 6 * i, 301), f(x1 + 3 + 6 * i, 301)], brick((92, 50, 42), 1)) for i in range(5)]; p = f(x1 + e - 2.5, 186); finial(s, p[0], p[1], 6, p[1] - 24)
    # edge of the far gable, roof, copper turret
    s.fill([(812, 206), (812, 186), (818, 186), (818, 166), (826, 150), (831, 150), (831, 206)], brick((150, 80, 60))); s.fill([(930, 206), (930, 150), (936, 150), (944, 168), (944, 206)], brick((132, 70, 54)))
    s.fill([(826, 214), (842, 150), (916, 150), (932, 214)], tile((160, 90, 66)), 6); s.shade([(826, 214), (842, 150), (846, 150), (834, 214)], .7, .8); s.fill(B(841, 148, 917, 151.5), (130, 76, 60), 6, 2); turret(s, c, 182)
    wall(s, x0, x1, 206, 592 + 220)
    # gallery under the eaves
    s.fill(B(827, 211, 929, 216), (150, 92, 68), 6, 3); s.shade(B(827, 215, 929, 222), .6, .6); s.fill(B(829, 217, 927, 250), (40, 44, 46), 4, 2)
    for q in (-24, 24): s.fill(head(c + q, 40, 222, 247, 'seg'), (62, 70, 72), 4, 3); s.shade(head(c + q, 34, 226, 247, 'seg'), .62, .5); s.fill(B(c + q - 22, 236, c + q + 22, 238.4), (96, 104, 102), 4, 2); [s.fill(B(c + q + d - .6, 226, c + q + d + .6, 247), (88, 96, 94), 4) for d in (-10, 0, 10)]
    s.fill(B(c - 1.8, 217, c + 1.8, 250), (92, 102, 98), 4, 2)
    for x in (817, 939): pier(s, x, 20, 186, 300); finial(s, x, 186, 19, 158)
    s.fill(B(x0, 248, x1, 251), brick((180, 102, 76))); s.shade(B(827, 251, 929, 254), .7, .4)
    for i in range(7): x = 835 + 14.4 * i; (twin(s, x, 256, 277, 3.6, 1.8, 'flat') if i % 2 == 0 else (s.fill(head(x, 8, 258, 277), brick((98, 54, 44), 1)), s.shade(head(x, 8, 258, 277), .7, .4)))
    s.fill(B(x0 - 1, 281, x1 + 1, 284), brick((180, 102, 76))); s.shade(B(x0 - 1, 284, x1 + 1, 300), .82, 1.2)
    for i in range(12): x = 814 + 11.6 * i; s.fill(head(x, 8, 288, 301), brick((100, 54, 44), 1)); s.shade(head(x, 8, 288, 301), .75, .3); s.fill(B(x + 4.2, 300, x + 7.4, 305), brick((140, 74, 56)))
    # clock
    s.fill(head(c, 58, 338, 412, 'point', 3), brick((134, 70, 54), 1.2)); s.fill(head(c, 58, 338, 412, 'point'), brick((148, 80, 60))); s.shade(head(c, 58, 338, 412, 'point'), .9); cy = 383; o = lambda r, t, **k: s.fill(arc(c, cy, r, r, 0, 2 * np.pi, 72), t, 4, 1.5)
    s.shade(arc(c + 1, cy + 2, 27, 27, 0, 2 * np.pi, 60), .7, 1.4); o(25.5, (56, 66, 62)); o(23.5, (30, 62, 66)); o(15.5, (92, 128, 126)); o(14.3, (34, 68, 72)); gold = (206, 190, 146)
    for i in range(12): t = np.pi * i / 6; u, v = np.sin(t), -np.cos(t); s.fill([(c + u * 17 - v * 1.1, cy + v * 17 + u * 1.1), (c + u * 22 - v * 1.1, cy + v * 22 + u * 1.1), (c + u * 22 + v * 1.1, cy + v * 22 - u * 1.1), (c + u * 17 + v * 1.1, cy + v * 17 - u * 1.1)], gold, 4)
    for t, r, w in ((np.pi * 1.68, 12, 1.4), (np.pi * .333, 19, 1.)): u, v = np.sin(t), -np.cos(t); s.fill([(c - u * 3 - v * w, cy - v * 3 + u * w), (c + u * r, cy + v * r), (c - u * 3 + v * w, cy - v * 3 - u * w)], gold, 4)
    ledge(s, c - 41, c + 41, 416, 9)
    # windows of the shaft
    s.fill(B(x0, 436, 840, 438.6), SLATE, 4, 2); s.fill(B(916, 436, x1, 438.6), SLATE, 4, 2)
    for i, q in enumerate((-19, 19)): disc(s, c + q, 452, 9); twin(s, c + q, 469, 510, 8, 3); opening(s, f'tower_{i + 1}', c + q, 23, 519, 562, 'round', i + 2, sill=False)
    porch(s, c)


def turret(s, c, base):
    """Copper turret of our master: base, arcade and dome; tall spike, ring and cockerel drawn after the real one."""
    x0, y0, x1, y1 = 1034, 40, 1107, 162; q = M[y0:y1, x0:x1]; r, g, b = q[..., 0], q[..., 1], q[..., 2]; key = np.clip((np.minimum(r, b) - g - 20) / 70, 0, 1); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); a = (1 - key) * np.where(yy > 148, 0, 1); half = np.interp(yy, [40, 58, 62, 74, 78, 96, 108, 112, 118, 146, 150, 162], [3, 9, 7, 12, 14, 30, 34.5, 36, 31, 31, 34, 27]); a = a * np.clip(half - np.abs(xx - 1070.5) + .5, 0, 1); q = q.copy(); ex = np.clip(np.minimum(r, b) - g - 4, 0, None); q[..., 0] -= ex; q[..., 2] -= ex; k = np.where(a > .6, 1, 0).astype(np.uint8)
    q = cv2.inpaint(q.clip(0, 255).astype(np.uint8), 1 - k, 3, cv2.INPAINT_TELEA).astype(np.float32); w, h = 60, 104; q = cv2.resize(q, (w * S, h * S), interpolation=cv2.INTER_CUBIC) * np.float32([.78, .92, .92]); a = cv2.resize(a.astype(np.float32), (w * S, h * S), interpolation=cv2.INTER_LINEAR); z = np.s_[round((base - h) * S):round((base - h) * S) + h * S, round((c - w / 2) * S):round((c - w / 2) * S) + w * S]; s.put(z, a.clip(0, 1), q.clip(0, 255), 4)
    s.fill([(c - 21, base - 14), (c + 21, base - 14), (c + 26, base), (c - 26, base)], (62, 92, 84), 4, 3); s.shade([(c + 5, base - 14), (c + 21, base - 14), (c + 26, base), (c + 6, base)], .7, .4)
    d = (52, 74, 70); s.fill([(c - 1.7, base - h + 8), (c - .6, 46), (c + .6, 46), (c + 1.7, base - h + 8)], d, 4, 2); [s.fill(arc(c, y, rx, ry, 0, 2 * np.pi, 24), d, 4, 2) for y, rx, ry in ((70, 3.2, 3.2), (82, 2.2, 1.6))]; s.fill(arc(c, 60, 4.6, 4.2, 0, 2 * np.pi, 28) + arc(c, 60, 3.4, 3., 0, 2 * np.pi, 28)[::-1], (150, 134, 84), 4); s.fill([(c - 7, 50), (c - 3, 49), (c + 2, 51), (c + 6, 47), (c + 7, 52), (c + 3, 54), (c - 3, 54), (c - 5, 52)], (150, 134, 84), 4)


def porch(s, c):
    x0, x1 = 833, 923; s.shade(B(x1, 566, x1 + 6, FOOT), .74, 1.2); s.shade(B(x0 - 4, 566, x0, FOOT), .82, 1.); wall(s, x0, x1, 566, FOOT, (160, 87, 64))
    for i in range(6): x = x0 + 9 + 14.4 * i; s.fill(B(x - 4.5, 560, x + 4.5, 568), brick((164, 90, 66))); s.fill(B(x - 5, 559, x + 5, 561), SLATE, 4)
    for i in range(5): twin(s, x0 + 13 + 16 * i, 570, 581, 3.6, 1.8, 'flat')
    s.fill(B(x0 - 2, 584, x1 + 2, 587), brick((182, 104, 78))); s.shade(B(x0 - 1, 587, x1 + 1, 592), .72, .6); s.fill(head(c, 58, 596, 640, 'point', 3), brick((132, 70, 54), 1.2)); s.fill(head(c, 58, 596, 640, 'point'), brick((150, 80, 60)))
    pane(s, 'porch_1', head(c - 18, 15, 611, 638), 0); pane(s, 'porch_2', head(c, 16, 601, 638), 1); pane(s, 'porch_3', head(c + 18, 15, 611, 638), 2); [blind(s, c + q * 11, 4, 602, 609, 'point') for q in (-1, 1)]; ledge(s, c - 30, c + 30, 639, 5, (58, 62, 60)); lattice(s, B(c - 27, 646, c + 27, 655)); s.fill(arc(c, 650.5, 6, 6, 0, 6.3, 20), (190, 180, 160), 2, 2)
    p = [(c, 655), (x0 - 4, 722), (x0 - 4, FOOT), (x1 + 4, FOOT), (x1 + 4, 722)]; s.shade([(a + 1, b - 3) for a, b in p], .7, 1.4); s.fill(p, brick((164, 90, 66))); [s.fill([(c, 651), (c, 656), (c + q * 49, 726), (c + q * 51, 720)], (72, 70, 72), 4, 3) for q in (-1, 1)]
    for x in (827, 929): s.shade(B(x + 6, 668, x + 9, FOOT), .75, .8); wall(s, x - 7, x + 7, 668, FOOT, (158, 85, 62)); s.shade(B(x + 1, 668, x + 7, FOOT), .82, .8); finial(s, x, 668, 15, 636); s.fill(B(x - 8, 730, x + 8, 733), brick((180, 102, 76))); s.fill(B(x - 8, 798, x + 8, FOOT), (142, 136, 128), 2, 3); s.fill(head(x, 5, 690, 712), brick((92, 50, 42), 1))
    for k, d in enumerate((11, 5)): s.fill(head(c, 48, 716, FOOT, 'point', d), brick((126, 66, 52), 1.2) if k else brick((150, 80, 60), 1.2)); s.shade(head(c, 48, 716, FOOT, 'point', d - 3), .8, .4)
    o, i = head(c, 48, 716, 780, 'point', 9.5), head(c, 48, 716, 780, 'point', 6.); n = 36
    for k in range(1, n - 2, 4): s.fill([o[k], o[min(k + 2, n - 1)], i[min(k + 2, n - 1)], i[k]], (208, 200, 184), 2, 2)
    for q in (-1, 1): [s.fill(B(c + q * 32 - 1.8, y, c + q * 32 + 1.8, y + 5), (206, 198, 182), 2, 2) for y in range(764, 804, 9)]
    s.fill(head(c, 48, 716, FOOT, 'point'), (30, 32, 34), 4, 2); s.fill(head(c, 40, 724, FOOT, 'point'), (56, 50, 46), 9, 3); [s.fill(B(x - .5, 744, x + .5, FOOT), (28, 26, 26), 9) for x in np.linspace(c - 16, c + 16, 7)]; s.fill(B(c - 1, 740, c + 1, FOOT), (24, 24, 26), 9); z, m = s.mask(head(c, 48, 716, FOOT, 'point')); s.c[z] *= (1 - .5 * m * (1 - np.roll(m, (4 * S, 3 * S), (0, 1))))[..., None]
    pane(s, 'portal_fan', head(c, 36, 727, 754, 'point'), 4, (3, ()), 1., (70, 62, 56)); [s.fill(B(c + q * 5 - 1, 780, c + q * 5 + 1, 788), (176, 150, 92), 4) for q in (-1, 1)]
    for k in range(3): s.fill(B(c - 44 + 5 * k - 5, FOOT - 9 + 3 * k - 0, c + 44 - 5 * k + 5, FOOT), (150, 146, 138), 2, 3) if k == 0 else s.shade(B(c - 48, FOOT - 9 + 3 * k, c + 48, FOOT - 8.2 + 3 * k), .7)
    for x in (846, 910): lantern(s, x, 752)


def lantern(s, x, y): s.fill(B(x - .6, y - 9, x + .6, y - 2), DARK, 4); s.fill([(x - 5, y), (x, y - 5), (x + 5, y)], DARK, 4); s.fill([(x - 4, y), (x + 4, y), (x + 2.6, y + 11), (x - 2.6, y + 11)], (196, 196, 184), 8, 2); s.fill(B(x - .4, y, x + .4, y + 11), DARK, 4); s.fill(B(x - 3, y + 11, x + 3, y + 13), DARK, 4)


def right_wing(s):
    s.h = 4; x0, x1, c = 952, 1232, 1092; wall(s, x0, x1, 500, FOOT); OFF = ((-105, 412, 442), (-63, 370, 400), (-21, 326, 351), (21, 326, 351), (63, 370, 400), (105, 412, 442))
    for q, ap, y in OFF: gablet(s, c + q, 38, ap + 17, ap); wall(s, c + q - 21.8, c + q + 21.8, ap + 17, 586)
    for q, ap, y in OFF: (disc(s, c + q, y, 9) if q == -105 else hole(s, c + q, y, 9.5))
    pier(s, c, 5, 322, 418); s.fill(B(c - 3.4, 319, c + 3.4, 322), brick((128, 68, 52)))
    for q, top, w in ((-84, 362, 7), (84, 362, 7)): pier(s, c + q, w, top, 586); s.fill(B(c + q - w / 2 - 1, top - 3, c + q + w / 2 + 1, top), brick((128, 68, 52)))
    for q, top, tip, w in ((-42, 316, 286, 9), (42, 316, 286, 9), (-131, 404, 374, 16), (131, 404, 374, 16)): pier(s, c + q, w, top, 586 if abs(q) < 100 else 590); finial(s, c + q, top, w, tip)
    for q in (-21, 21): twin(s, c + q, 366, 402, 8.4, 3.2)
    for q in (-63, 63): twin(s, c + q, 414, 452, 8.4, 3.2); twin(s, c + q, 460, 502, 8.4, 3.2); opening(s, f'hall_{1 if q < 0 else 4}', c + q, 24, 516, 572, 'seg', 0 if q < 0 else 3, bars=(1, (.3, .62)), white=(112, 132, 126), sill=False)
    for q in (-105, 105): twin(s, c + q, 458, 498, 8.4, 3.2); twin(s, c + q, 506, 572, 8.4, 3.2)
    # middle: arms of the town, diaper, tracery, two tall windows
    for q in (-31, 31): blind(s, c + q, 7, 414, 452)
    p = [(c - 15, 424), (c + 15, 424), (c + 15, 440), (c + 9, 451), (c, 456), (c - 9, 451), (c - 15, 440)]; s.shade([(x + 1, y + 2) for x, y in p], .65, .8); s.fill([(c + (x - c) * 1.13, 440 + (y - 440) * 1.13) for x, y in p], (92, 88, 84), 4, 2); s.fill(p, (206, 200, 186), 2, 2)
    for k in range(3): s.fill([(c - 13 + 4 * k, 440.5 + 4.6 * k), (c + 13 - 4 * k, 440.5 + 4.6 * k), (c + 11.6 - 4 * k, 443 + 4.6 * k), (c - 11.6 + 4 * k, 443 + 4.6 * k)], (72, 104, 124), 4, 1)
    s.fill([(c - 9, 437), (c - 4, 430), (c - 6, 426), (c + 1, 428), (c + 8, 426), (c + 5, 432), (c + 9, 437), (c + 2, 436), (c, 439), (c - 2, 436)], (128, 52, 42), 4, 1); [s.fill(B(c + q - 2.6, 415, c + q + 2.6, 422), brick((132, 70, 54))) for q in (-12, -4, 4, 12)]; s.fill(B(c - 16, 420, c + 16, 423), brick((132, 70, 54)))
    ring = arc(c, 500, 38, 38, np.pi * 1.10, np.pi * 1.90, 30); lattice(s, ring + arc(c, 500, 27, 27, np.pi * 1.10, np.pi * 1.90, 30)[::-1], 4.6); s.shade(arc(c, 500, 27.6, 27.6, np.pi * 1.1, np.pi * 1.9, 30) + arc(c, 500, 26, 26, np.pi * 1.1, np.pi * 1.9, 30)[::-1], .6, .2)
    for i, (q, t, w) in enumerate(((-20, 495, 7), (-7, 482, 9), (7, 482, 9), (20, 495, 7))): opening(s, f'hall_top_{i + 1}', c + q, w, t, 507, 'round', i, ring=1.4, bars=(0, ()), frame=1., white=(112, 132, 126), sill=False)
    for i, q in enumerate((-15.5, 15.5)): opening(s, f'hall_{i + 2}', c + q, 25, 514, 572, 'seg', i + 1, bars=(1, (.3, .62)), white=(112, 132, 126), sill=False)
    for a, b in ((-127, -87), (-81, -47), (-37, 37), (47, 81), (87, 127)): ledge(s, c + a, c + b, 575, 11)
    for i, q in enumerate((-90, 0, 90)): opening(s, f'right_first_{i + 1}', c + q, 36, 616, 667, 'round', i, ring=4, bars=(2, (.38,))); opening(s, f'right_ground_{i + 1}', c + q, 46, 696, 762, 'round', i + 4, ring=4.5, bars=(2, (.36, .68))); opening(s, f'right_cellar_{i + 1}', c + q, 36, 784, 806, 'round' if 0 else 'seg', i, ring=3, bars=(2, ()), sill=False)
    for q in (-45, 45): s.shade(arc(c + q + 1, 633, 7, 9, 0, 6.3, 20), .7, .7); s.fill([(c + q - 7, 625), (c + q + 6, 623), (c + q + 7, 632), (c + q + 3, 641), (c + q - 4, 640)], (196, 188, 172), 2, 3); s.fill(arc(c + q, 632, 2.6, 3.6, 0, 6.3, 14), (128, 104, 84), 4)


def plinth(s):
    s.h = 5; s.fill([(1229.5, 440), (1240, 452), (1246, 470), (1246, FOOT), (1229.5, FOOT)], brick((112, 60, 48))); s.shade(B(1230, 440, 1246, FOOT), .9)      # short receding side
    for a, b in ((420, 553), (553, 807), (949, 1232)): s.fill(B(a, 775, b, 777.2), brick((180, 102, 76))) if a != 553 else None
    for a, b in ((420, 454 - 18), (471, 503), (537, 572), (626, 656), (710, 740), (794, 818), (938, 980), (1024, 1070), (1114, 1160), (1204, 1232)): s.fill(B(a, 803, b, FOOT), (128, 116, 106), 2, 3); s.shade(B(a, 802, b, 803.4), .7)
    for x in (555, 951): s.fill(B(x - 1.6, 500 if x < 900 else 596, x + 1.6, 806), (70, 84, 80), 4, 2)


def flat(v, a, quad, w, h):
    T = cv2.getPerspectiveTransform(np.float32(quad), np.float32([(0, 0), (w, 0), (w, h), (0, h)])); q = np.dstack([v * a[..., None], a]).astype(np.float32); q = cv2.warpPerspective(q, T, (int(w), int(h)), flags=cv2.INTER_AREA if w < abs(quad[1][0] - quad[0][0]) else cv2.INTER_CUBIC); b = q[..., 3].clip(0, 1); return q[..., :3] / np.maximum(b, 1e-3)[..., None], b


def houses(kind='terrain'):
    """kind 'windows': the window masks of both scenes laid exactly like their pixels. Rows beside the town hall: three houses of Zielona Gora on the left, a tenement of Lublin and one more house on the right."""
    rd = lambda n: (lambda v: (v[..., :3], v[..., 3] / 255))(np.asarray(Image.open(SC / n).convert('RGBA')).astype(np.float32)); c, al = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); wm = kind == 'windows'
    def lay(v, a, x, y):
        h, w = a.shape; x, y = int(x), int(y); q0, q1 = max(-x, 0), min(w, W - x); z = np.s_[y:y + h, x + q0:x + q1]; v, a = v[:, q0:q1], a[:, q0:q1]; o = a + al[z] * (1 - a); c[z] = np.where((o > 0)[..., None], (v * a[..., None] + c[z] * (al[z] * (1 - a))[..., None]) / np.maximum(o, 1e-3)[..., None], 0); al[z] = o
    zg, za = rd(f"zielona-gora-ratusz/{'windows_mask' if wm else 'terrain_far'}.png"); q = np.s_[600:838, 0:440]; lay(zg[q], za[q], -20, 818 - 238)
    v, a = rd(f"lublin-brama-krakowska/{'windows_mask' if wm else 'base_reference'}.png"); a = a * (np.mgrid[0:H, 0:W][1] < 374); u, b = flat(v, a, [(0, 470), (374, 490), (374, 876), (0, 885)], 296, 300); u = lum(u) * .22 + u * .78; lay(u[:, ::-1], b[:, ::-1], 1244, 818 - 300)
    lay(zg[600:838, 0:142][:, ::-1], za[600:838, 0:142][:, ::-1], 1540, 818 - 238); return c, al


def ground():
    """Paving of our Zielona Gora scene laid flat again from its clean part; turf beds with granite kerbs."""
    v = np.asarray(Image.open(SC / 'zielona-gora-ratusz/base_reference.png').convert('RGB')).astype(np.float32); hz = 735.; sq = np.float32([(500, 885), (1360, 885), (1460, 940), (240, 940)])
    k = (150.) / (Y - hz).clip(20); u = (X - 836) * k; d = 150. * 150. / (Y - hz).clip(20); d0, d1 = 150. * 150 / (940 - hz), 150. * 150 / (889 - hz); tri = lambda t, a, n: a + n - np.abs((t - a) % (2 * n) - n); dd = tri(d, d0, d1 - d0); kk = dd / 150.; sy = hz + 150. * 150 / dd; uu = tri(u, -330, 660); sx = 836 + uu / kk; o = cv2.remap(v, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR); far = np.clip((880 - Y) / 60, 0, 1)[..., None]; o = o * (1 - far * .35) + cv2.GaussianBlur(o, (0, 0), 1.2) * far * .35; g = lum(o); o = (g * .45 + o * .55) * np.float32([1.03, 1.01, .97])
    o = o * (1 + .03 * noise((10, 60), 41) + .02 * noise((3, 16), 42))[..., None]; o = o * (1 - .34 * np.exp(-np.clip(Y - FOOT, 0, None) / 4) * ((X > 416) & (X < 1250)) - .14 * np.exp(-np.clip(Y - FOOT, 0, None) / 18))[..., None]; bed = np.zeros((H, W), np.float32); kerb = bed.copy()
    for p in BEDS: q = L_poly(p); bed = np.maximum(bed, q); g = cv2.dilate(q, np.ones((5, 7))); kerb = np.maximum(kerb, g)
    kerb = cv2.GaussianBlur(kerb, (0, 0), .5); st = np.float32([150, 147, 140]) * (1 + .04 * noise(1.2, 43) - .25 * (np.abs((X * 1. + (Y - 840) * .4) % 46 - 23) > 22.2))[..., None]; low = np.roll(kerb, 3, 0); o = o * (1 - .35 * np.clip(low - kerb, 0, 1))[..., None]; o = o * (1 - kerb[..., None]) + st * kerb[..., None]; t = np.float32([94, 101, 60]) * (1 + .13 * noise((.8, .6), 44) + .08 * noise((2.4, 9), 45) + .07 * noise((6, 40), 46))[..., None]; o = o * (1 - bed[..., None]) + t * bed[..., None]; return o, bed, kerb


def L_poly(p):
    m = np.zeros((H * 4, W * 4), np.uint8); cv2.fillPoly(m, [np.round((np.array(p) * 4 - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def candelabra(s, x, f, h):
    """Cast-iron post with three globes, as the ones in front of the town hall."""
    s.shade([(x - 9, f - .5), (x + 16, f - 1.5), (x + 15, f + 2), (x - 7, f + 2)], .66, 1.2); t = f - h; col = lambda y0, y1, a, b: (s.fill([(x - a, y0), (x + a, y0), (x + b, y1), (x - b, y1)], (36, 42, 42), 4, 2.4), s.fill([(x - a * .6, y0), (x - a * .15, y0), (x - b * .15, y1), (x - b * .6, y1)], (74, 82, 80), 4, 2))
    col(t + 30, f - 50, 1.7, 2.6); col(f - 50, f - 44, 4.4, 3.6); col(f - 44, f - 14, 3.4, 4.2); col(f - 14, f - 4, 5.4, 6.6); col(f - 4, f + 1, 8.5, 8.8); col(t + 34, t + 38, 3.6, 3.6); col(t + 62, t + 65, 3.2, 3.2)
    for q in (-1, 1):
        p = np.array(L.spline([(x, t + 44), (x + q * 9, t + 48), (x + q * 18, t + 43), (x + q * 20, t + 33)], 12)); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.c_[-d[:, 1], d[:, 0]] * 1.1; s.fill([tuple(v) for v in np.vstack([p + n, (p - n)[::-1]])], (36, 42, 42), 4)
    for gx, gy in globes(x, f, h): s.fill(B(gx - 3.6, gy + 6.6, gx + 3.6, gy + 10), (36, 42, 42), 4, 2); s.fill(arc(gx, gy, 8, 8, 0, 2 * np.pi, 40), (206, 207, 198), 8, 2); s.shade(arc(gx + 2, gy + 2.6, 5.8, 5.4, 0, 2 * np.pi, 30), .88, 1.); s.fill([(gx - 2.4, gy - 7.2), (gx + 2.4, gy - 7.2), (gx, gy - 12)], (36, 42, 42), 4)
def globes(x, f, h): return [(x, f - h + 21), (x - 20, f - h + 25), (x + 20, f - h + 25)]


def build():
    WIN.clear(); materials(); s = L.Sheet(); c, al = houses(); s.o = 1; z = np.s_[0:H * S, 0:W * S]; s.put(z, up(al).clip(0, 1), up(c).clip(0, 255), 10)
    s.o = 2; sh = np.zeros((H, W), np.uint8); centre(s); left_wing(s); tower(s); right_wing(s); plinth(s); gr, bed, kerb = ground(); s.o = 3; s.h = 0; yy = (np.arange(H * S) + .5) / S; s.put(z, np.broadcast_to(np.clip((yy - FOOT) * S + .5, 0, 1)[:, None], (H * S, W * S)).astype(np.float32), up(gr).clip(0, 255), 7); s.h = 20; [candelabra(s, *q) for q in LAMPS]
    a = s.a.reshape(H, S, W, S).mean((1, 3)); c = (s.c * s.a[..., None]).reshape(H, S, W, S, 3).mean((1, 3)) / np.maximum(a, 1e-3)[..., None]; pick = lambda m: np.asarray(m, np.float32).reshape(H, S, W, S).mean((1, 3)); main = s.own == 2; c = L.weather(c, pick(((s.kind == 1) | (s.kind == 2)) & main), pick((s.kind == 4) & main)); c = c + (c - cv2.GaussianBlur(c, (0, 0), .8)) * .3
    own = np.argmax(np.stack([pick(s.own == k) for k in (0, 1, 2, 3)]) + np.float32([-.5, 0, .001, .002])[:, None, None], 0); a = np.where(a < .05, 0, np.where(a > .97, 1, a)); own = np.where(a > 0, np.maximum(own, 1), 0); m = np.dstack([c.clip(3, 240), a * 255]).round().clip(0, 255).astype(np.uint8); m[a == 0] = 0
    kind = {k: pick((s.kind == n) & main) for k, n in dict(glass=3, metal=4, tile=6, wall=1, stone=2, wood=9).items()}; lamp = pick(s.house == 20); return m, own.astype(np.uint8), dict(lamp=lamp, bulb=pick(s.kind == 8), bed=bed, kerb=kerb, windows=list(WIN), **kind)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'windows': len(ex['windows']), 'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

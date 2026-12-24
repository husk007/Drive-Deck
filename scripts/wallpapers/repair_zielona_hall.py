#!/usr/bin/env python3
"""Zielona Gora, Town Hall: the building itself for BASE V2, cut out of an openly licensed photograph.

Photo: SuperGlob, "Zielona Gora 0002 - ratusz", 18.09.2016, CC BY 4.0, https://commons.wikimedia.org/wiki/File:Zielona_G%C3%B3ra_0002_-_ratusz.jpg
Changes: sky and surroundings removed (true alpha), stalls, people, parasols, flags, trees, creepers, flowers, wires, camera and aerials taken out. Every facade is laid flat in its own plane
(both walls run to their measured vanishing points), hidden parts are rebuilt there from the clean bays beside them, then set back in perspective. The middle window and the portal of the ground floor
follow the view of Dariusz Trubilowicz (2023, looked at only). The far half of the long wing is a mirrored copy of the visible half.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
C = REPO / 'assets/wallpapers/candidates'
PHOTO = C / 'zielona-gora-base-v2-20261224/source-town-hall-superglob-cc-by-4.0-1920.jpg'
PW, PH, TOP, K = 2060, 1500, 40, 2                                      # working frame in photo pixels, rows added above, resolution of the flat walls
LUM = np.array([.299, .587, .114], np.float32); lum = lambda c: (c @ LUM)[..., None]


class Plane:
    """Upright wall that runs from column x0 to the vanishing point (xv, yv): flat coordinates u (along the wall), v (height, in photo rows of column x0)."""
    def __init__(s, x0, xv, yv, u0, u1, v0, v1):
        s.x0, s.xv, s.yv, s.u0, s.u1, s.v0, s.v1, s.d = x0, xv, yv, u0, u1, v0, v1, abs(xv - x0); s.shape = (round((v1 - v0) * K), round((u1 - u0) * K)); s.V, s.U = np.mgrid[0:s.shape[0], 0:s.shape[1]].astype(np.float32) / K; s.U += u0 + .25; s.V += v0 + .25

    def at(s, u, v): q = 1 + u / s.d; return s.xv - (s.xv - s.x0) / q, s.yv + (v - s.yv) / q

    def flat(s, p): x, y = s.at(s.U, s.V); return cv2.remap(p, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def back(s, a, x, y): q = (s.xv - s.x0) / np.where(np.abs(s.xv - x) < 1, 1, s.xv - x); u, v = (q - 1) * s.d, s.yv + (y - s.yv) * q; return cv2.remap(a, ((u - s.u0) * K - .5).astype(np.float32), ((v - s.v0) * K - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def box(s, u0, u1, v0, v1): return np.s_[round((v0 - s.v0) * K):round((v1 - s.v0) * K), round((u0 - s.u0) * K):round((u1 - s.u0) * K)]

    def pts(s, *p): return [tuple(float(z) for z in s.at(*q)) for q in p]


FRONT, SIDE, WING = Plane(843, 3104, 1372, -20, 660, 560, 1460), Plane(845, -35, 1332, -12, 520, 600, 1460), Plane(843, 3104, 1350, 580, 2520, 740, 1460)
FOOT, WFOOT, SEND, WEND = 1450., 1440., 508., 2500.
GROOVES = 1195 + 24.75 * np.arange(10)


def soft(shape, seed, *s): r = np.random.default_rng(seed); n = sum(k * (lambda q: q / q.std())(cv2.GaussianBlur(r.normal(0, 1, shape).astype(np.float32), (0, 0), z)) for z, k in s); return n[..., None]


def over(dst, src, m): return dst * (1 - m[..., None]) + src * m[..., None]


def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def plaster(P, tone, seed, grooves=True, plinth=1418.):
    """Plain plaster with the joints of the ground floor, a smooth plinth and a damp foot, at the place of every pixel of the flat wall."""
    c = np.broadcast_to(np.float32(tone), P.shape + (3,)) + soft(P.shape, seed, (1.2, 1.3), (7, 1.2), (60, 2.4))
    if grooves:
        for g in GROOVES[:9]: d = P.V - g; c = c - (np.exp(-(d / 1.1) ** 2) * 78 - np.exp(-((d - 2.6) / 1.2) ** 2) * 8)[..., None] * np.float32([.95, 1, 1.05])
        d = P.V - plinth; c = c - (np.exp(-(d / 1.3) ** 2) * 46)[..., None]; low = smooth(plinth, plinth + 3, P.V)[..., None]; c = c * (1 - low) + (c * .30 + np.float32([176, 166, 152]) * .70) * low
    damp = np.clip((P.V - 1400) / 50 + .16 * soft(P.shape, seed + 1, (14, 1))[..., 0], 0, 1) ** 2; return c * (1 - .20 * damp[..., None])


def put(P, dst, m, src, at, size=None, feather=1.):
    """Sprite: box of a flat wall set down elsewhere, optionally resized; m collects what was changed."""
    v = src if size is None else cv2.resize(src, (round(size[0] * K), round(size[1] * K)), interpolation=cv2.INTER_AREA); h, w = v.shape[:2]; y, x = round((at[1] - P.v0) * K), round((at[0] - P.u0) * K); x0, y0 = max(-x, 0), max(-y, 0); h, w = min(h, dst.shape[0] - y), min(w, dst.shape[1] - x)
    a = np.ones(v.shape[:2], np.float32)
    if feather: e = np.minimum(np.minimum(np.arange(v.shape[1]) + 1, np.arange(v.shape[1])[::-1] + 1)[None], np.minimum(np.arange(v.shape[0]) + 1, np.arange(v.shape[0])[::-1] + 1)[:, None]); a = np.clip(e / (feather * K + 1), 0, 1).astype(np.float32)
    s = np.s_[y + y0:y + h, x + x0:x + w]; dst[s] = over(dst[s], v[y0:h, x0:w], a[y0:h, x0:w]); m[s] = np.maximum(m[s], a[y0:h, x0:w])


def front(p):
    """Pavilion towards the square: flowers off the sills, ground floor rebuilt with two windows, two plaques and the portal."""
    P = FRONT; c = P.flat(p); m = np.zeros(P.shape, np.float32); o = c.copy(); B = P.box
    wall = np.median(o[B(172, 198, 1177, 1192)].reshape(-1, 3), 0); up = np.median(o[B(166, 192, 1000, 1080)].reshape(-1, 3), 0)
    for n, (a, b) in enumerate(((66, 170), (268, 372), (456, 574))):                                      # first floor: panes run down to the sill, wall below it is plain
        s = B(a, b, 1068, 1152); v = np.broadcast_to(np.float32(up), c[s].shape) + soft(c[s].shape[:2], 11 + n, (1.2, 1.6), (9, 2)); q = B(a, b, 1070, 1080); keep = np.clip(np.minimum(P.U[s] - a, b - P.U[s]) / 4, 0, 1) * np.clip((P.V[s] - 1069) / 2, 0, 1) * np.clip((1152 - P.V[s]) / 3, 0, 1)
        fr = {0: (75, 156), 1: (274, 352), 2: (465, 544)}[n]; row = o[q].mean(0)[None]; inside = ((P.U[s] > fr[0]) & (P.U[s] < fr[1]) & (P.V[s] < 1103))[..., None]
        if n == 1: row = o[B(a - 198, b - 198, 1070, 1080)].mean(0)[None]
        v = np.where(inside, row * (1 - .10 * np.clip((P.V[s] - 1090) / 13, 0, 1))[..., None], v); g = P.V[s]; w = (P.U[s] > fr[0] + 9) & (P.U[s] < fr[1] - 18)
        v = np.where(((g > 1098.5) & (g < 1103) & w)[..., None], 208 - 14 * (g - 1100)[..., None], v); sill = (P.U[s] > fr[0] - 5) & (P.U[s] < fr[1] + 6); prof = np.interp(g, [1102.5, 1103, 1106, 1106.5, 1109, 1112, 1114, 1117], [60, 62, 74, 176, 206, 190, 130, 205]); v = np.where((sill & (g > 1102.7) & (g < 1115.5))[..., None], prof[..., None] * np.float32([1, .99, .96]), v); c[s] = over(c[s], v, keep); m[s] = np.maximum(m[s], keep)
    # flags and the lamp in front of the first floor: pilaster after its neighbour, belt course after the clean bay
    s = B(196, 456, 1084, 1147); q = P.U[s]; v = np.broadcast_to(np.float32(up), c[s].shape) + soft(c[s].shape[:2], 15, (1.2, 1.6), (9, 2)); keep = ((q > 231) & (q < 271) | (q > 369) & (q < 397) | (q > 424.5) & (q < 456)) * 1.; c[s] = over(c[s], v, cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .8)); m[s] = np.maximum(m[s], keep)
    s = B(393, 426, 1080, 1147); c[s] = o[B(199, 232, 1080 - 1.5, 1147 - 1.5)]; m[s] = 1; prof = np.median(o[B(172, 198, 1143, 1178)], 1); s = B(199, 456, 1143, 1178); w = P.V[s] - 2.0 * (P.U[s] - 186) / 270; c[s] = np.dstack([np.interp(w, 1143.25 + np.arange(len(prof)) / K, prof[:, i]) for i in range(3)]); m[s] = 1
    # ground floor
    g = plaster(P, wall, 21); z = smooth(1174.5 + 0 * P.U, 1177 + 0 * P.U, P.V); c = over(c, g, z); m = np.maximum(m, z)
    win = o[B(79, 170, 1201, 1368)].copy(); wu, wv = P.U[B(79, 170, 1201, 1368)], P.V[B(79, 170, 1201, 1368)]; shape = ((wu > 81.5) & (wu < 162.5) & (wv > 1212.5) & (wv < 1356) | (wu > 112) & (wu < 130.5) & (wv > 1202) & (wv < 1214) | (wu > 80.5) & (wu < 169) & (wv > 1353.5) & (wv < 1366.5)) * 1.
    fix = (wv > 1304) & (wv < 1326) & ((wu > 147) | (wu < 91)); win = np.where(fix[..., None], o[B(79, 170, 1288, 1299)].mean(0)[None], win); shape = cv2.GaussianBlur(shape.astype(np.float32), (0, 0), .8)
    for u in (79, 270.5): s = P.box(u, u + 91, 1201, 1368); c[s] = over(c[s], win, shape)
    for a, b in ((203, 239), (386, 422)):                                                                 # two bronze plaques
        s = B(a, b, 1255, 1319); r = np.random.default_rng(int(a)); v = np.float32([70, 92, 86]) + soft(c[s].shape[:2], int(a), (1.1, 9), (6, 9)); e = np.minimum(np.minimum(P.U[s] - a, b - P.U[s]), np.minimum(P.V[s] - 1255, 1319 - P.V[s])); v = v * np.where(e < 1.6, .62, np.where(e < 3, 1.22, 1))[..., None]; sh = B(a + 1, b + 2.5, 1257, 1321.5); c[sh] *= .78; c[s] = v
    # portal: surround of the photo carried down, green door of the photo of 2023
    sur = o[B(452, 548, 1205, 1252)].copy(); s = B(452, 548, 1205, 1450); U, V = P.U[s], P.V[s]; v = np.zeros(c[s].shape, np.float32); v[:sur.shape[0]] = sur; v[sur.shape[0]:] = o[B(452, 548, 1243, 1252)].mean(0)[None]
    white, rev = np.float32([214, 211, 205]), np.float32([188, 184, 178]); L, R0, R1 = 463.5, 509, 531.
    v = np.where(((U < L) | (U > R1))[..., None], np.where((V > 1236)[..., None], white - 26 * ((np.abs(U - L + 5) < .8) | (np.abs(U - R1 - 5) < .8))[..., None], v), v); v = np.where(((U >= R0) & (U <= R1) & (V > 1233))[..., None], rev * (1 - .16 * np.clip((R1 - U) / 22, 0, 1))[..., None], v)
    door = (U >= L) & (U < R0) & (V > 1233); x = (U - L) / (R0 - L); green = np.float32([48, 72, 58]) * (1 + .05 * np.sin(V / 3.1))[..., None]; pan = lambda a, b, t, l: (np.abs(x - (a + b) / 2) < (b - a) / 2) & (V > t) & (V < l)
    green = np.where((pan(.12, .44, 1296, 1352) | pan(.12, .44, 1364, 1432) | pan(.58, .90, 1296, 1352) | pan(.58, .90, 1364, 1432))[..., None], green * 1.22, green); green = np.where((np.abs(x - .51) < .012)[..., None], green * .45, green); glass = (V < 1282) & (V > 1238) & (np.abs(x - .5) < .44); green = np.where(glass[..., None], np.float32([54, 60, 62]) + 10 * np.abs(np.sin(U * .5))[..., None], green); green = np.where(((np.abs(V - 1260) < 1.2) | (np.abs(x - .51) < .03))[..., None] & glass[..., None], [70, 104, 84], green)
    v = np.where(door[..., None], green * np.clip(.62 + (U - L) / 14, .62, 1)[..., None] * np.clip(.7 + (V - 1233) / 20, .7, 1)[..., None], v); a = ((U > 455) & (U < 544) & (V > 1217.5) | (U > 488) & (U < 506) & (V > 1206)) * 1.; a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .8); a[-6:] = np.maximum(a[-7], 0); step = (V > 1441); v = np.where((step & (U < R1) & (U > L))[..., None], np.float32([150, 146, 140]), v); c[s] = over(c[s], v, a)
    c[B(40, 64, 1428, 1441)] = 58 + 6 * soft(c[B(40, 64, 1428, 1441)].shape[:2], 5, (1, 1)); c[B(300, 324, 1428, 1441)] = 58
    return c, m


def side(p):
    """Long side of the hall: the clean first bay repeated four times, ground-floor windows after the first floor."""
    P = SIDE; q = cv2.inpaint(p.clip(0, 255).astype(np.uint8), wires(), 3, cv2.INPAINT_TELEA).astype(np.float32); o = P.flat(q); c = o.copy(); B = P.box; T = 96.5; m = smooth(20, 24, P.U)
    iu = lambda u: np.clip(((u - P.u0) * K).round().astype(int), 0, P.shape[1] - 1); us = P.U[0]
    # pilaster of the first floor: its top is behind leaves, the stones repeat every 21.8 rows
    s, r = B(103, 130, 903, 958), B(103, 130, 903 + 43.6, 958 + 43.6); o[s] = o[r][:o[s].shape[0]]
    low = np.where(us < 122, us, 25.5 + (us - 122) % T); hi = np.where(us < 104, us, 12 + (us - 108.5) % T); a = o[:, iu(low)]; z = o.copy(); s = B(84, 110, 800, 840); z[s] = o[B(84, 110, 757, 797)]; b = z[:, iu(hi)]
    a = np.where(((us > 122) & (((us - 122) % T) > 76))[None, :, None], lum(a) * np.float32([1.05, 1.03, .98]) * 1.05, a); lt = np.clip(1 - .06 * np.clip((us - 100) / 400, 0, 1), 0, 1)[None, :, None]
    c = np.where((P.V < 870)[..., None], b, a); prof = o[B(60, 86, 600, 735)].mean(1); s = np.s_[:prof.shape[0]]; far = (P.U[s] > 100)[..., None]; c[s] = np.where(far, prof[:, None], c[s])      # eaves cornice
    prof = o[B(40, 86, 868, 904)].mean(1); s = P.box(P.u0, P.u1, 868, 904); c[s] = np.where((P.U[s] > 96)[..., None], prof[:, None], c[s]); lt2 = np.where(us > 104, 1, 0)
    # balustrade in front of the upper storey
    s = P.box(P.u0, P.u1, 838, 878); bal = o[B(122, 148, 838, 878)]; w = bal.shape[1]; t = ((us - 122) * K).round().astype(int); t = np.abs((t + w) % (2 * w) - w).clip(0, w - 1); v = np.clip(bal[:, t] * 1.35 + 8, 0, 205); keep = (P.U[s] > 121)[..., None]; c[s] = np.where(keep, v, o[s])
    ped = B(84, 121, 800, 878); c[ped] = o[ped]; c = c * np.where((P.U > 121)[..., None], lt, 1)
    wall = np.median(o[B(60, 100, 1177, 1192)].reshape(-1, 3), 0); g = plaster(P, wall, 31); z = smooth(1174.5 + 0 * P.U, 1177 + 0 * P.U, P.V); prof = o[B(60, 100, 1144, 1180)].mean(1); s = P.box(P.u0, P.u1, 1144, 1180); c[s] = np.where((P.U[s] > 30)[..., None], prof[:, None], c[s]); c = over(c, g, z)
    win = o[B(28, 84, 945, 1120)]; h = 166; win = cv2.resize(win, (win.shape[1], h * K), interpolation=cv2.INTER_AREA); hh, ww = win.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww] / K; sh = ((xx > 7.5) & (xx < 48.5) & (yy > 13) & (yy < 151) | (xx > 24) & (xx < 34) & (yy > 1.5) & (yy < 15) | (xx > 2.5) & (xx < 54) & (yy > 149.5) & (yy < 163)) * 1.; sh = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), .8)
    for n in range(5):
        u = 28 + (0 if n == 0 else 97 + T * (n - 1)); s = P.box(u, u + 56, 1202, 1202 + h); sl = tuple(slice(q.start, min(q.stop, d)) for q, d in zip(s, P.shape)); hh2, ww2 = c[sl].shape[:2]; c[sl] = over(c[sl], win[:hh2, :ww2], sh[:hh2, :ww2]); v = P.box(u + 20, u + 40, 1428, 1441); c[v] = 62
    return c, m


def wires():
    """Lightning conductor, cable and camera beside the corner (photo columns and rows)."""
    im = Image.new('L', (PW, PH)); d = ImageDraw.Draw(im); q = lambda *p: [(x / 2 + 520, y / 2 + 580 + TOP) for x, y in p]
    for p in (q((600, 215), (618, 270), (648, 325), (645, 400), (648, 520)), q((648, 520), (625, 560)), q((588, 640), (610, 690), (628, 740), (630, 1000), (628, 1140)), q((628, 1140), (620, 1200), (620, 1390)), q((600, 210), (612, 178), (640, 180)), q((560, 1150), (640, 1130))): d.line(p, fill=255, width=4)
    return np.asarray(im)


def skew(o, P):
    """How far the tile rows of the clean strip (u 799 to 867) sink or rise along it, by height."""
    g = lum(o)[..., 0]; a, b = (g[:, round((u - P.u0) * K):round((u + 4 - P.u0) * K)].mean(1) for u in (799, 863)); vs, ds = [], []
    for v in np.arange(782, 955, 8.): i = round((v - P.v0) * K); w = a[i - 14:i + 14]; e = [np.corrcoef(w, b[i - 14 + d:i + 14 + d])[0, 1] - .012 * abs(d) for d in range(-7, 8)]; vs.append(v); ds.append((int(np.argmax(e)) - 7) / K)
    return vs, ndi.gaussian_filter1d(ndi.median_filter(np.array(ds), 5), 1.5)


def wing(p):
    """Long wing: one clean window repeated, eyebrow roof line and pediment mirrored, ground floor rebuilt."""
    P = WING; o = P.flat(p); B = P.box; M = 1232.; c = o.copy(); m = np.ones(P.shape, np.float32); U, V = P.U, P.V; uu = np.where(U > M, 2 * M - U, U)
    wall = np.float32([206, 197, 186]); g = plaster(P, wall, 41); c = plaster(P, wall, 42, False); c = np.where((V > 1204)[..., None], g, c)
    for v0, v1, a, b in ((962, 1008, 812, 850), (1190, 1214, 655, 700)):
        q = o[B(a, b, v0, v1)].mean(1); s = P.box(P.u0, P.u1, v0, v1); w = np.clip(np.minimum(V[s] - v0, v1 - V[s]) / 2, 0, 1); c[s] = over(c[s], np.broadcast_to(q[:, None], c[s].shape) + soft(c[s].shape[:2], int(v0), (1, 1.5)), w)
    win = o[B(1010, 1096, 1026, 1160)].copy(); wu, wv = U[B(1010, 1096, 1026, 1160)], V[B(1010, 1096, 1026, 1160)]; ro = o[B(1010, 1096, 1104, 1118)].mean(0)[None]; win = np.where((wv > 1114)[..., None], ro, win); prof = np.interp(wv, [1148, 1149.5, 1152, 1153, 1156, 1158.5, 1160], [205, 60, 74, 190, 200, 126, 200])[..., None]; win = np.where((wv > 1148)[..., None], prof, win); win = np.where(((wv > 1144) & (wv <= 1148) & (wu > 1026) & (wu < 1057))[..., None], 204, win)
    sh = ((wu > 1017) & (wu < 1089) & (wv > 1032) & (wv < 1149) | (wu > 1014) & (wu < 1092) & (wv > 1148) & (wv < 1159)) * 1.; sh = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), .8)
    cu = [745, 899, 1053, 1232] + [2 * M - q for q in (1053, 899, 745)] + [1873, 2027, 2181, 2335]
    win = np.clip(win * (wall / np.median(o[B(1000, 1012, 1050, 1130)].reshape(-1, 3), 0)) ** np.where(lum(win) > 90, 1., .5), 0, 226)
    for u in cu: s = P.box(u - 43, u + 43, 1026, 1160); c[s] = over(c[s], win, sh)
    for u in (1142, 1322):                                                                                # shallow blind panels
        s = P.box(u - 32, u + 32, 1034, 1152); e = np.minimum(np.minimum(U[s] - u + 32, u + 32 - U[s]), np.minimum(V[s] - 1034, 1152 - V[s])); c[s] -= (np.exp(-((e - 1.5) / 1.1) ** 2) * 22)[..., None]
    f = FRONT_WIN[0]; fw = cv2.resize(f[0], (72 * K, 140 * K), interpolation=cv2.INTER_AREA); fm = cv2.resize(f[1], (72 * K, 140 * K), interpolation=cv2.INTER_AREA)
    for u in [q for q in cu if abs(q - M) > 100]: s = P.box(u - 36, u + 36, 1232, 1372); c[s] = over(c[s], fw * .985, fm)
    # middle: four pilasters, arched doorway between the inner pair, two blind arches beside it
    for u, w in ((1003, 18), (1103, 18), (1190, 18), (1274, 18), (1361, 18), (1461, 18)): s = P.box(u - w / 2, u + w / 2, 1212, 1440); x = (U[s] - u) / w; c[s] = np.float32([208, 206, 201]) - 22 * (np.abs(np.abs(x) - .46) < .05)[..., None] - 30 * (x > .40)[..., None] + soft(c[s].shape[:2], int(u), (1.2, 1.3)); s = P.box(u - 13, u + 13, 1212, 1228); c[s] = np.float32([200, 197, 190]) - 40 * (np.abs(V[s] - 1226) < 1.3)[..., None]
    for u, w, dark in ((1232, 30, 0),):
        a = np.hypot(U - u, np.minimum(V - 1284, 0) * 1.0); inn = (a < w) & (V < 1440) & (np.abs(U - u) < w); ring = (a < w + 9) & (V < 1440) & (np.abs(U - u) < w + 9) & (V > 1240); c = np.where(ring[..., None], np.float32([214, 211, 204]) - 26 * (np.abs(a - w - 8) < 1)[..., None], c); x = (U - u) / w; wood = np.float32([92, 62, 44]) * (1 + .08 * np.sin(U * 1.9))[..., None]; pn = (np.abs(np.abs(x) - .5) < .33) & ((np.abs(V - 1330) < 26) | (np.abs(V - 1398) < 30)); wood = np.where(pn[..., None], wood * 1.2, wood); wood = np.where((np.abs(x) < .03)[..., None], wood * .4, wood); wood = np.where((V < 1286)[..., None], np.float32([52, 58, 62]) + 40 * ((np.abs(x) < .04) | (np.abs(np.abs(x) - .5) < .03))[..., None], wood); c = np.where(inn[..., None], wood * np.clip(.55 + (U - u + w) / 16, .55, 1)[..., None], c)
    # roof: straight eaves to u 860, then the sweep up to the gable; tiles run parallel to the eaves
    E = np.interp(uu, [0, 860, 905, 950, 1000, 1050, 1100, 1150, 1232], [968, 968, 965, 954.5, 935, 906, 875, 843, 790]); E = E.astype(np.float32)
    span = 9.; t = np.abs((U - 799) % (2 * span) - span) + 799; dv = skew(o, P); src = lambda v: cv2.remap(o, ((t - P.u0) * K).astype(np.float32), ((v + np.interp(v, *dv) * (t - 799) / 64. - P.v0) * K).astype(np.float32), cv2.INTER_LINEAR); flat = src(V); vs = np.clip(V + 968 - E, 766.5, 967); lift = src(vs)
    base = np.median(o[B(768, 848, 780, 950)].reshape(-1, 3), 0); even = lambda z: np.clip(z - .55 * (lum(cv2.GaussianBlur(z, (0, 0), 30)) - lum(base[None, None])), 0, 255); tiles = over(even(flat), even(lift), smooth(850, 905, uu)); tiles = tiles + soft(P.shape, 47, (3, 2), (26, 4)) * np.float32([1, .8, .7])
    use = (1 - smooth(880, 945, U)) * smooth(774 + 0 * U, 790 + 0 * U, V + (U < 900) * 30); orig = over(tiles, o, use * (U < 950)); orig = over(orig, tiles, smooth(938 + 0 * V, 942 + 0 * V, V) * ((U > 700) & (U < 800) | (U > 865))); roof = smooth(764.5 + 0 * U, 766 + 0 * U, V) * (1 - smooth(E - 5.5, E - 4.5, V)); c = over(c, orig, roof)
    band = lambda a, b: smooth(E + a - .6, E + a + .6, V) * (1 - smooth(E + b - .6, E + b + .6, V)); gab = smooth(885, 935, uu); tym = (V > E + 6) & (V < 974) & (uu > 905); c = np.where(tym[..., None], np.float32([196, 193, 184]) + soft(P.shape, 48, (1.3, 1.6), (12, 2)), c)
    # relief of the gable from the clean left half of the photo
    s = B(1075, 1232, 898, 972); rel = o[s] - cv2.GaussianBlur(o[s], (0, 0), 16); rel = rel * (smooth(E[s] + 28, E[s] + 38, V[s]) * smooth(1076, 1090, U[s]) * smooth(898, 906, V[s] + (U[s] < 1130) * 20))[..., None]; rel = np.clip(lum(rel), -60, 30); c[s] += rel * .8; r = P.box(1232, 1232 + 157, 898, 972); c[r] += (rel * .8)[:, ::-1]
    for a, b, col in ((-5, 2.5, (40, 38, 38)), (2.5, 9, (120, 116, 110)), (9, 20, (206, 203, 196)), (20, 23, (138, 134, 128)), (23, 28, (212, 209, 202))): c = over(c, np.broadcast_to(np.float32(col), c.shape), band(a, b) * (gab if a > 2 else 1) * ((V < 972) if a > 2 else 1))
    for ro in (0, 1):                                                                                    # both dormers: the photo and its mirror image
        s = B(630, 770, 826, 944); v = o[s]; q = np.array([(630, 868), (668, 852), (690, 838), (722, 831), (750, 838), (765, 850), (752, 853), (752, 938), (700, 940), (668, 922), (640, 905), (630, 900)]); q = q if not ro else np.array([(658, 857), (668, 852), (690, 838), (722, 831), (750, 838), (765, 850), (752, 853), (752, 938), (700, 940), (668, 922), (646, 907), (658, 897)]); im = np.zeros(v.shape[:2], np.uint8); cv2.fillPoly(im, [np.int32((q - [630, 826]) * K)], 255); a = cv2.GaussianBlur(im.astype(np.float32) / 255, (0, 0), .8)
        if ro: s = P.box(2 * M - 770, 2 * M - 630, 826, 944); v, a = v[:, ::-1], a[:, ::-1]
        c[s] = over(c[s], v, a)
    return c, m


FRONT_WIN = []


def polym(p, k=3, f=0.):
    im = Image.new('L', (PW * k, PH * k)); ImageDraw.Draw(im).polygon([(x * k, (y + TOP) * k) for x, y in p], fill=255); m = np.asarray(im.resize((PW, PH), Image.BOX), np.float32) / 255; return cv2.GaussianBlur(m, (0, 0), f) if f else m


A = lambda *p: [(980 + x * 240 / 632, y * 240 / 632) for x, y in p]; Q = lambda *p: [(520 + x / 2, 580 + y / 2) for x, y in p]
TOWER = A((301, 345), (290, 362), (275, 385), (270, 405), (270, 440), (255, 452), (225, 472), (208, 495), (205, 540), (191, 565), (200, 605), (208, 612), (210, 700), (192, 735), (197, 752), (175, 765), (155, 795), (153, 840), (144, 865), (152, 902), (157, 905), (161, 1050), (149, 1075), (152, 1092), (110, 1130), (85, 1165), (79, 1195), (80, 1230), (65, 1248), (74, 1300), (72, 1320), (70, 1370), (76, 1445), (70, 1470), (72, 1520), (76, 1555), (62, 1610), (70, 1665), (76, 1662), (76, 1800), (526, 2050), (526, 1690), (545, 1665), (546, 1650), (530, 1560), (523, 1455), (538, 1435), (532, 1318), (547, 1312), (549, 1300), (530, 1205), (517, 1190), (518, 1165), (510, 1135), (485, 1105), (462, 1085), (457, 1050), (451, 1035), (453, 925), (468, 920), (469, 910), (455, 835), (446, 815), (447, 790), (440, 762), (424, 738), (420, 705), (412, 690), (413, 608), (430, 612), (433, 590), (418, 530), (406, 522), (408, 500), (398, 475), (375, 458), (352, 445), (355, 415), (352, 395), (340, 372), (325, 360), (319, 345))
POLE = A((302, 205), (300, 350), (320, 350), (317, 205))
PAV = Q((632, 195), (655, 185), (690, 165), (735, 125), (800, 75), (845, 38), (880, 50), (975, 100), (1100, 180), (1200, 248), (1320, 322), (1440, 393), (1500, 430), (1600, 484), (1643, 505), (1612, 525), (1587, 532), (1587, 765), (1664, 828), (1642, 858), (1627, 864), (1628, 1238), (1646, 1245), (1634, 1270), (1631, 1275)) + FRONT.pts((624, FOOT), (0, FOOT)) + Q((632, 1500), (625, 400))
SIDEP = SIDE.pts((0, FOOT), (SEND, FOOT), (SEND, 671.5), (0, 670))
FAR = SIDE.pts((84, 672), (90, 662), (165, 640), (215, 630), (420, 630), (500, 660), (506, 672))
WINGP = WING.pts((585, 765.5), (WEND, 765.5), (WEND, WFOOT), (585, WFOOT))


def hall():
    """Whole building in photo pixels (rows shifted by TOP): colour, alpha, part number (1 wing, 2 side, 3 pavilion, 4 tower)."""
    raw = np.asarray(Image.open(PHOTO).convert('RGB')).astype(np.float32); p = np.zeros((PH, PW, 3), np.float32); h = min(raw.shape[0], PH - TOP); p[TOP:TOP + h, :1920] = raw[:h]; p[:, 1920:] = p[:, 1919:1920]; y, x = np.mgrid[0:PH, 0:PW].astype(np.float32); y -= TOP
    for P in (FRONT, SIDE, WING): f = P.at; P.at = (lambda f: lambda u, v: (lambda a, b: (a, b + TOP))(*f(u, v)))(f)
    try: (fc, fm), (sc, sm), (wc, _) = front_first(p), side(p), wing(p)
    finally:
        for P in (FRONT, SIDE, WING): del P.at
    c, al, part = np.zeros((PH, PW, 3), np.float32), np.zeros((PH, PW), np.float32), np.zeros((PH, PW), np.uint8)
    def lay(v, a, n): nonlocal c, al, part; o = a + al * (1 - a); c = np.where((a > 0)[..., None], (v * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(o, 1e-4)[..., None], c); al = o; part = np.where(a > .5, n, part).astype(np.uint8)
    tw = np.maximum(polym(TOWER, f=.5), polym(POLE)); haze = (lum(p)[..., 0] > 112) & (p[..., 2] > p[..., 0] + 3); inner = ndi.binary_erosion(tw > .95, iterations=1) & ~(haze & ~ndi.binary_erosion(tw > .95, iterations=5)); i = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True); t = np.where((inner | (polym(POLE) > .3))[..., None], p, p[i[0], i[1]]); lay(tower(t, tw), tw, 4)
    ball = polym([(980 + (310 + 23.5 * np.cos(a)) * 240 / 632, (178 + 25 * np.sin(a)) * 240 / 632) for a in np.linspace(0, 6.28, 40)]); lay(p, ball, 4)
    w = WING.back(wc, x, y); lay(w, polym(WINGP), 1)
    tile = SIDE.back(SIDE_TILES[0], x, y); lay(tile, polym(FAR), 2); s = SIDE.back(sc, x, y); a = SIDE.back(sm, x, y)[..., None]; lay(s, polym(SIDEP), 2)
    pv = polym(PAV, f=.5); f = FRONT.back(fc, x, y); a = FRONT.back(fm, x, y)[..., None] * (x > 843)[..., None]; left = (x < 843.5)[..., None]; v = np.where(left & (y > 690)[..., None], s, p * (1 - a) + f * a); sky = (p[..., 2] > p[..., 0] - 4) | (y < 850) & (lum(p)[..., 0] > 150) & (p[..., 0] - p[..., 2] < 40); inner = (pv > .9) & ~(sky & ~ndi.binary_erosion(pv > .95, iterations=5)) | (y > 1000); i = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True); v = v[i[0], i[1]]; lay(v, pv, 3)
    return c, al, part


SIDE_TILES = []


def front_first(p):
    r = front(p); B = FRONT.box; o = FRONT.flat(p); s = B(79, 170, 1201, 1368); u, v = FRONT.U[s], FRONT.V[s]; FRONT_WIN[:] = [(r[0][s].copy(), cv2.GaussianBlur((((u > 81.5) & (u < 162.5) & (v > 1212.5) & (v < 1356) | (u > 80.5) & (u < 169) & (v > 1353.5) & (v < 1366.5) | (u > 112) & (u < 130.5) & (v > 1202) & (v < 1214)) * 1.).astype(np.float32), (0, 0), .8))]
    w = WING.flat(p)[WING.box(768, 848, 770, 850)]; w = np.concatenate([w, w[:, ::-1]], 1); n = SIDE.shape[1] // w.shape[1] + 1; t = np.zeros(SIDE.shape + (3,), np.float32); q = np.tile(w, (1, n, 1))[:, :SIDE.shape[1]]; t[:q.shape[0]] = q; SIDE_TILES[:] = [t * .86]; return r


def tower(t, a):
    """Loudspeakers, tubes and cameras in the gallery become part of the dark opening."""
    c = t.copy()
    for q in (A((112, 1258), (128, 1252), (142, 1322), (126, 1330)), A((234, 1232), (250, 1232), (250, 1264), (234, 1264)), A((280, 1206), (330, 1206), (330, 1258), (280, 1258)), A((396, 1222), (440, 1222), (440, 1272), (396, 1272)), A((424, 1200), (460, 1198), (452, 1292), (426, 1290)), A((80, 1306), (110, 1306), (110, 1342), (80, 1342)), A((190, 998), (226, 992), (222, 1026), (190, 1030)), A((380, 985), (418, 985), (418, 1022), (380, 1012)), A((248, 905), (290, 905), (290, 960), (248, 960))):
        m = polym(q, f=.8); lm = lum(c)[..., 0]; m = m * smooth(60, 84, lm); c = over(c, np.broadcast_to(np.float32([34, 33, 32]), c.shape), m)
    return c


if __name__ == '__main__':
    import sys; c, a, part = hall(); Image.fromarray(np.dstack([c * a[..., None] + np.float32([120, 170, 225]) * (1 - a[..., None])]).clip(0, 255).astype(np.uint8)).save(sys.argv[1])

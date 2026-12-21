#!/usr/bin/env python3
"""Skierniewice BASE: replace the invented triangular gable by the real flat attic parapet
and restore one missing upper window axis on each side of the central arched window.

Registered, deterministic edit of the pinned RGB master. Every texture sample comes from the
same illustration (no photograph pixels). Roof panels are transferred in a (seam, ridge-eave)
parametrisation, so standing seams stay continuous; the parapet uses the cornice, plaster and
chimney-render samples of the master. Pixels outside the edit domain stay identical.
"""
import argparse, hashlib, io, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SRC = 'assets/wallpapers/candidates/skierniewice-palac-prymasowski-local-intake-dbe0e05e33b77a33/master.png'
SRC_SHA = 'dbe0e05e33b77a33f680df7d6e700b0d73d1437f3b660a68605dccbc17845bfd'
# seam x at the ridge / at the eaves, measured on the master (hidden ones interpolated)
XR = np.array([403, 418, 438, 455, 472, 489, 508, 523, 540, 555, 571, 590, 613, 636, 661, 690, 719, 748, 774.])
XE = np.array([314, 330, 347, 361, 377, 393, 415, 435, 455, 474, 495, 519, 543, 569, 596, 631, 660, 692, 723.])
RIDGE = ([350, 400, 450, 490, 545, 600, 640, 700, 750, 775], [326.5, 323.5, 320, 317.8, 314, 311.5, 309.8, 306.5, 304, 303])
S = 4  # supersampling of the parapet


CORN = np.poly1d([-.0310554, 409.02])  # fitted highlight row of the right cornice
GL = np.poly1d([-.055, 408.3])


def eave(x):
    return 385 - .038 * (x - 360)


def ridge(x):
    return np.interp(x, *RIDGE)


def base(x):  # top of the retained horizontal cornice (lead flashing)
    return 390.2 - .0345 * (x - 400)


def top(x):  # parapet top edge
    return base(x) - np.interp(x, [383, 641], [24.5, 25.5])


def sample(img, x, y):
    return np.stack([ndi.map_coordinates(img[..., c], [y, x], order=3, mode='nearest') for c in range(3)], -1).clip(0, 255)


def roof(img, x, y):
    """Fill roof points from the intact panels right of the gable."""
    k = np.zeros_like(x); v = np.zeros_like(x)
    # v from y with x-dependent ridge/eave of the *seam line* through the point: two fixed-point steps
    v = ((y - ridge(x)) / (eave(x) - ridge(x))).clip(-.05, 1.05)
    for _ in range(12):
        lines = XR[None] * (1 - v.ravel()[:, None]) + XE[None] * v.ravel()[:, None]
        k = np.array([np.interp(px, l, np.arange(len(XR))) for px, l in zip(x.ravel(), lines)]).reshape(x.shape)
        xr = np.interp(k, np.arange(len(XR)), XR); xe = np.interp(k, np.arange(len(XR)), XE)
        yr, ye = ridge(xr), eave(xe)
        v = ((y - yr) / (ye - yr)).clip(-.05, 1.05)
    p = np.floor(k + .12); f = k - p  # a seam line belongs to the panel on its right
    donor = np.array([15, 16, 14, 17])[(p.astype(int) * 3 + 1) % 4]
    q = donor + f
    xr = np.interp(q, np.arange(len(XR)), XR); xe = np.interp(q, np.arange(len(XR)), XE)
    yr, ye = ridge(xr), eave(xe)
    return sample(img, xr * (1 - v) + xe * v, yr * (1 - v) + ye * v)


def parapet(img, h, w, x0, y0):
    """RGBA block (supersampled) of the attic parapet with its short right return."""
    yy, xx = np.mgrid[0:h * S, 0:w * S]
    x = x0 + (xx + .5) / S - .5; y = y0 + (yy + .5) / S - .5
    L, R, RET = 383.5, 634.0, 641.0
    t = y - top(x); H = base(x) - top(x)
    # materials from the illustration
    corn_x = 690 + (x - L) % 270
    # cornice fascia runs parallel to the eaves; offset below the dark gutter line
    coping = sample(img, corn_x, CORN(corn_x) - 6.3 + t * 1.2)
    cream = sample(img, 789 + (x * 1.0) % 28, 268 + (t % 30))
    ochre = sample(img, 455 + (x - L) % 100, 362 + (t % 20)) * .97 + 4
    col = cream * .97
    COP = 6.2; PL = 3.2
    body = (t > COP) & (t < H - PL)
    # five bays separated by paired piers, as in the photograph (two bays each side of the axis)
    piers = [L + 4, 428, 472, 536, 583, R - 4]
    half = [4.5, 3.6, 3.6, 3.6, 3.6, 4.5]
    d = np.min([np.abs(x - p) - s for p, s in zip(piers, half)], axis=0)
    panel = body & (d > 1.6) & (t > COP + 2.4) & (t < H - PL - 1.8)
    col = np.where(panel[..., None], ochre, col)
    # soft relief: recess shadow at top/left of panels, light on the bottom edge, pier arris
    sh = np.ones_like(x)
    sh *= 1 - .30 * np.exp(-((t - COP - .7) / 1.0) ** 2) * (t > COP - .4)
    sh *= np.where(panel, 1 - .22 * np.exp(-(t - COP - 2.4) / 1.1), 1)
    edge = np.abs(d - 1.6)
    sh *= np.where(body, 1 - .20 * np.exp(-(edge / .45) ** 2), 1)
    sh *= np.where(body, 1 - .20 * np.exp(-((t - (H - PL - 1.8)) / .45) ** 2), 1)
    sh *= 1 - .25 * np.exp(-((t - (H - PL)) / .5) ** 2)
    col = np.where((t <= COP)[..., None], coping, col * sh[..., None])
    # thin weathered lead line on the coping, like the window hoods of the master
    lead = np.exp(-((t - .35) / .55) ** 2)[..., None]
    col = col * (1 - .75 * lead) + np.array([62, 84, 74.]) * .75 * lead
    # shaded return at the right end
    ret = (x > R)[..., None]
    col = np.where(ret, col * np.array([.74, .72, .70]), col)
    col *= 1 - .35 * np.exp(-((x - R) / .4) ** 2)[..., None]
    over = np.where(t < COP, 1.2, 0)
    a = (t >= 0) & (t <= H + .6) & (x >= L - over) & (x <= RET + over * .7)
    a = a.astype(float)
    pm = np.dstack([col * a[..., None], a]).reshape(h, S, w, S, 4).mean((1, 3))
    return pm


# donor window outline, donor axis x, target axis x, dy, y where the balcony railing starts
WINDOWS = [
    ([(313, 434.5), (384.5, 432.5), (384.5, 437), (377.3, 446), (377, 535), (324, 535), (324, 447), (317, 441)], 350.5, 442.6, -3.0, 518.5),
    ([(642, 426), (716, 424), (716, 429), (708, 438), (708, 530), (651, 530), (651, 438), (645, 433)], 679.3, 580.8, 3.2, 516.0),
]
WSX = .62


def side_windows(img, out):
    """Add the missing upper axis on each side of the central arched window (registered copies of
    the neighbouring windows); behind the railing only the open share of each pixel changes, so iron stays."""
    n = 4
    for poly, cx, tx, dy, rail in WINDOWS:
        x0, x1, y0, y1 = int(tx - 26), int(tx + 27), 424, 540
        big = Image.new('L', (400 * 4, 120 * 4), 0)
        ox, oy = cx - 200, 420
        ImageDraw.Draw(big).polygon([((x - ox) * 4, (y - oy) * 4) for x, y in poly], fill=255)
        pm = np.asarray(big, float) / 255
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        acc = np.zeros(xx.shape + (3,)); al = np.zeros(xx.shape)
        for a in (np.arange(n) + .5) / n - .5:
            for b in (np.arange(n) + .5) / n - .5:
                sx = cx + (xx + a - tx) / WSX; sy = yy + b - dy
                m = ndi.map_coordinates(pm, [(sy - oy + .5) * 4 - .5, (sx - ox + .5) * 4 - .5], order=1)
                acc += sample(img, sx, sy) * m[..., None]; al += m
        F = acc / np.maximum(al, 1e-6)[..., None]; al /= n * n
        dst = out[y0:y1, x0:x1]
        wall = np.median(img[430:510, int(tx) - 15:int(tx) + 15].reshape(-1, 3), 0)
        direct = dst * (1 - al[..., None]) + F * al[..., None]
        gap = np.clip((dst[..., :1] - 38) / (wall[0] - 38), 0, 1)  # open share between iron bars
        behind = np.clip(dst + gap * al[..., None] * (F - wall), 0, 245)
        out[y0:y1, x0:x1] = np.where((yy < rail)[..., None], direct, behind)


def repair(rgb):
    img = rgb.astype(float); out = img.copy()
    X0, X1, Y0, Y1 = 370, 655, 312, 396
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(float)
    rake = np.where(xx < 505.5, 386.5 - (xx - 376.5) * (386.5 - 316) / (505.5 - 376.5), 316 + (xx - 505.5) * (379.5 - 316) / (644 - 505.5))
    # --- roof behind the parapet
    hole = (yy > rake - 2.6) & (yy < top(xx) + 4) & (yy > ridge(xx) + 1)
    hole &= (xx > 374) & (xx < 650)
    n = 3; o = (np.arange(n) + .5) / n - .5
    fill = np.mean([roof(img, xx + dx, yy + dy) for dx in o for dy in o], 0)
    soft = ndi.gaussian_filter(ndi.binary_dilation(hole, iterations=1).astype(float), .8) * (yy < top(xx) + 6)
    # never touch sky or the chimney above its base
    src = img[Y0:Y1, X0:X1]
    chim = (xx > 494) & (xx < 545) & (yy < 321.0 + np.clip(-(xx - 524.5) * 1.0, -10, 0))
    keep = chim | ((src[..., 0] > 140) & (src[..., 2] > 140) & (src[..., 1] < 110))
    soft[keep] = 0
    block = src * (1 - soft[..., None]) + fill * soft[..., None]
    # --- remove the gable apex left on the chimney front (same-face render)
    apex = ((xx > 496.8) & (xx < 523) & (yy > 314) & (yy < 323)).astype(float)
    apex = np.minimum(apex, np.clip((yy - 314) / 2, 0, 1))
    block = block * (1 - apex[..., None]) + sample(img, xx, 627.5 - yy) * apex[..., None]
    # --- chimney foot: flashing strip of the right chimney, registered to this one
    u = (xx - 494.5) / (527 - 494.5)
    fx = 786 + u * 34.5; fy = 306.5 + (yy - (320.2 - (xx - 495) * .012))
    m = ((u >= -.02) & (u <= 1.0) & (fy >= 307) & (fy <= 315.5)).astype(float)
    m = ndi.gaussian_filter(m, .5)
    block = block * (1 - m[..., None]) + sample(img, fx, fy) * m[..., None]
    # --- eaves gutter continued up to both parapet ends
    gl = ((xx >= 366) & (xx < 385) & (yy > 383) & (yy < 392.6)).astype(float)
    gl = np.minimum(gl, np.clip((xx - 366) / 5, 0, 1))
    block = block * (1 - gl[..., None]) + sample(img, xx - 20, yy + GL(xx - 20) - GL(xx)) * gl[..., None]
    gr = ((xx >= 632) & (xx < 653) & (yy > 368) & (yy < 384.5 - (xx < 640) * 2)).astype(float)
    gr = np.minimum(gr, np.clip((653 - xx) / 3, 0, 1))
    block = block * (1 - gr[..., None]) + sample(img, xx + 24, yy - 24 * .036) * gr[..., None]
    # --- parapet
    pm = parapet(img, Y1 - Y0, X1 - X0, X0, Y0)
    block = block * (1 - pm[..., 3:]) + pm[..., :3]
    out[Y0:Y1, X0:X1] = block
    side_windows(img, out)
    return out.round().clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2]); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    raw = (a.root / SRC).read_bytes(); assert hashlib.sha256(raw).hexdigest() == SRC_SHA
    src = np.array(Image.open(io.BytesIO(raw)).convert('RGB')); res = repair(src)
    a.out.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(res).save(a.out, optimize=True)
    ch = (res != src).any(-1); ys, xs = np.nonzero(ch)
    print(json.dumps({'changed_pixels': int(ch.sum()), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]}))

#!/usr/bin/env python3
"""Hiellego BASE V8: art repair of the endpoint-v2 RGBA master using only its own pixels.

Everything on a straight street (paving, kerb, railing, plinth) maps onto itself under scaling about the
vanishing point, so good foreground material is moved along the street instead of being redrawn:
  1. smudged paving and missing railing foot on the left pavement
  2. one continuous stone coping over the jagged brick plinth
  3. far railing, plinth, pavement and kerb behind the left bridge pier
  4. cobbles with melted texture in the middle distance, both sides of the drain
  5. unverified floating gantry removed; low distant rise closes the street end
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W = 941, 1672
VL, VD, VY = 498., 520., 662.
yy, xx = np.mgrid[0:H, 0:W].astype(float)
DRAIN = ((669, 674, 686, 697, 745, 941), (502, 528, 554, 569, 640, 900))
KERB_R = ((668, 690, 705, 745, 777, 802, 941), (545, 640, 720, 873, 1007, 1100, 1697))


def poly(pts, f=0.):
    im = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(im).polygon([(x * 4 + 2, y * 4 + 2) for x, y in pts], fill=255)
    m = np.asarray(im.resize((W, H), Image.BOX), float) / 255
    return ndi.gaussian_filter(m, f) if f else m


def sample(src, sx, sy, blur=0.):
    s = src if not blur else np.stack([ndi.gaussian_filter(src[..., i], blur) for i in range(3)], -1)
    return np.stack([ndi.map_coordinates(s[..., i], [sy, sx], order=1 if blur else 3, mode='mirror') for i in range(3)], -1).clip(0, 255)


def mix(c, new, w):
    return c * (1 - w[..., None]) + new * w[..., None]


def along(src, vx, s):
    """Material found at scale 1/s nearer to the camera, moved along the street to here."""
    return sample(src, vx + (xx - vx) / s, VY + (yy - VY) / s, max(0, .42 * (1 / s - 1)) if s < 1 else 0)


def repair(rgba):
    c = rgba[..., :3].astype(float); al = rgba[..., 3].astype(float); dy = yy - VY; dl = VL - xx
    # 1. paving smudge and railing foot of the second post, from the third post
    m = poly([(121, 838), (150, 818), (186, 797), (189, 790), (208, 787), (252, 768), (252, 832), (236, 838)], 1.2)
    c = mix(c, sample(c, 280 + (xx - 197.5) / 1.36, 762.7 + (yy - 793.5) / 1.30), m)
    # 2. coping: the clean sill (x 100..176) repeated with perspective, along the measured top of the plinth
    lo, hi = VL - 174, VL - 102; r = hi / lo; lg = np.log(np.maximum(dl, 1) / hi) / np.log(r)
    d0 = dl / r ** np.ceil(lg)
    top = np.where(xx < 409, 696.6 - .0858 * xx, VY + .0685 * dl); hgt = np.maximum(.0195 * dl, .5); th = (yy - top) / hgt
    cop = sample(c, VL - d0, VY + (.0725 + np.clip(th, 0, 1) * .0145) * d0, 0)
    gray = cop @ np.array([.299, .587, .114]); cop = np.stack([gray * 1.03, gray, gray * .965], -1) * np.where(th < .3, 1.12, np.where(th > .82, .72, 1.))[..., None]
    cop *= np.where(np.abs(lg - np.round(lg)) * dl * np.log(r) < .7, .72, 1.)[..., None]
    c = mix(c, cop, np.clip((yy - top) + .5, 0, 1) * np.clip(top + hgt - yy + .5, 0, 1) * (xx < 400))
    # 3. far railing and pavement
    s = .29; far = along(c, VL, s)
    pier = poly([(402, 640), (419.4, 640), (419.4, 683), (402, 683)], .4)
    c = mix(c, np.roll(c, 30, 0), pier)
    fence = poly([(420.5, VY + .0685 * 77.5), (490, VY + .5), (490, 670), (420.5, 700)], .35)
    walk = poly([(372, 723), (398, 710), (420.5, 698), (490, 665), (497, 664), (449.5, 726), (436, 744), (376, 744)], 1.)
    w = np.maximum(fence, walk); c = mix(c, far, w); al = np.where(w > .5, 255, al)
    # 4. cobbles: each row keeps its place between kerb and drain, so neither edge is dragged into the paving
    g = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1)
    kl = lambda y: VL - .775 * (y - VY)
    dn = lambda y: np.where(y < 745, VD + 1.4458 * (y - VY), np.interp(y, *DRAIN))
    hf = lambda y: .085 * np.maximum(y - VY, 0) + 1.2
    kr = lambda y: np.interp(y, *KERB_R)
    src = c.copy()
    for side, tp, ratio in (('l', 112., .42), ('r', 186., .67)):
        e0, e1 = (kl, lambda y: dn(y) - hf(y)) if side == 'l' else (lambda y: dn(y) + hf(y), lambda y: kr(y) - 1.5)
        a0, a1 = e0(yy), e1(yy); mask = g(-.5, 1.5, xx - a0) * g(-.5, 1.5, a1 - xx) * (dy > 5.5)
        lit = np.stack([ndi.gaussian_filter(src[..., i] * mask, 16) for i in range(3)], -1) / np.maximum(ndi.gaussian_filter(mask, 16), 1e-3)[..., None]
        flat = src / np.maximum(lit, 1) * 128
        flat = np.where((mask > .5)[..., None], flat, 128)
        new = flat.copy()
        for i in range(1, 9):
            s = ratio ** i; up = tp * ratio ** (i - 1)
            if up < 5: break
            ys = VY + dy / s; b0, b1 = e0(ys), e1(ys)
            t = sample(flat, b0 + (xx - a0) / np.maximum(a1 - a0, 1) * (b1 - b0), ys, .40 * (1 / s - 1))
            new = mix(new, t, 1 - g(up * .93, up * 1.05, dy))
        far_lit = lit * np.array([1., 1., 1.])
        new = 128 + (new - 128) * (.55 + .45 * g(8, 90, dy))[..., None]
        keep = 1 - (g(86, 116, dy) if side == 'l' else g(158, 188, dy))
        c = mix(c, (new / 128 * far_lit).clip(0, 255), mask * keep)
    # drain: straight continuation of the near part
    dm = g(-.4, .8, hf(yy) - np.abs(xx - dn(yy))) * (dy > 5.5) * (1 - g(78, 100, dy)); dd = src.copy()
    for i in range(1, 6):
        s = .5 ** i; up = 100 * .5 ** (i - 1); ys = VY + dy / s
        t = sample(src, dn(ys) + (xx - dn(yy)) * hf(ys) / hf(yy), ys, .4 * (1 / s - 1)); dd = mix(dd, t, 1 - g(up * .95, up * 1.05, dy))
    c = mix(c, dd, dm)
    # kerb between the moved and the original part
    kerb = g(-.98, -.955, (xx - VL) / np.maximum(dy, 1)) * (1 - g(-.775, -.755, (xx - VL) / np.maximum(dy, 1))) * g(58, 66, dy) * (1 - g(98, 110, dy))
    c = mix(c, along(src, VL, .4), kerb)
    st = (xx >= 789) & (xx <= 793) & (yy >= 690) & (yy <= 699); q = ((xx - 788) / 6)[..., None]  # stray streak below the bridge pier
    c = np.where(st[..., None], c[:, 788:789] * (1 - q) + c[:, 794:795] * q, c)
    # 5. gantry and street end
    sky = poly([(424, 560), (424, 606), (430, 612), (438, 624.5), (443, 629), (447, 633), (456, 635), (462, 641), (466, 655), (467, 666), (515.5, 666), (515.5, 560)])
    al = al * (1 - sky)
    col = (xx >= 443) & (xx <= 455) & (yy >= 624) & (yy < 652); c[col] = c[(yy[col] - 5).astype(int), (xx[col] - 13).astype(int)]
    base = (xx >= 421) & (xx <= 467) & (yy >= 649) & (yy < VY + .0685 * dl)  # brick shards at the foot of the far facade
    c[base] = c[648 - (yy[base] - 649).astype(int) % 5, np.minimum(xx[base], 461).astype(int)] * .97
    rng = np.random.default_rng(8); no = ndi.gaussian_filter1d(rng.normal(size=W), 3); no /= no.std()
    topline = 659.6 + .8 * no + .02 * (xx - 492)
    rise = np.clip(yy - topline, 0, 1) * ((xx >= 464) & (xx <= 520) & (yy < 671))
    shade = ndi.gaussian_filter(rng.normal(size=(H, W)), (.8, 1.6)); shade /= shade.std()
    tint = np.array([121, 122, 113.]) + (shade * 5)[..., None] - np.clip(yy - 662, 0, 5)[..., None] * 2
    old = al / 255; out = old + rise * (1 - old)
    c = (c * old[..., None] + tint * (rise * (1 - old))[..., None]) / np.maximum(out, 1e-6)[..., None]
    farm = (rise > 0) & (old < .5); al = out * 255
    al = np.where(al < 4, 0, np.where(al > 251, 255, al)); c[al == 0] = 0
    return np.dstack([c, al]).round().clip(0, 255).astype(np.uint8), farm


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    m = np.array(Image.open(a.master).convert('RGBA')); o, farm = repair(m)
    Image.fromarray(o).save(a.out / 'master.png', optimize=True); Image.fromarray(farm.astype(np.uint8) * 255).save(a.out / 'distant-rise-mask.png')
    d = (o != m).any(-1) & ((o[..., 3] > 0) | (m[..., 3] > 0)); y, x = np.where(d)
    print(json.dumps({'changed_pixels': int(d.sum()), 'bbox': [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1]}))

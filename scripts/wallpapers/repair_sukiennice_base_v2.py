#!/usr/bin/env python3
"""Krakow Cloth Hall BASE V2: bounded repair of the field-batch-v1 master. Own masters only: no generation, no photo pixels.

1. Chroma-key residue (green/magenta) on finials, attic, cornices and wall ends is removed; enclosed alpha specks are made opaque.
2. The identifying corner turrets were missing. Both corner blocks are raised above the balustrade with their own
   cornice and stone, then get a sheet-metal hip roof and a small domed lantern from the project's own Ksiaz master.
3. The side gaps showed bare sky down to the paving; they get distant tenements from the project's own Opole master.
Everything is drawn 4x oversampled from the donors and reduced once; the rest of the frame stays in place.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, Q = 941, 1672, 4
LUM = np.array([.299, .587, .114])
DON = (890, 60)  # origin of the Ksiaz donor measurements, taken on a 6x enlargement


def pm(a): return np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]])
def un(a): return np.dstack([np.where(a[..., 3:] > 0, a[..., :3] * 255 / np.maximum(a[..., 3:], 1e-6), 0), a[..., 3]])


def over(dst, src, mask=1.):
    s = pm(src) * (mask[..., None] if isinstance(mask, np.ndarray) else mask); d = pm(dst)
    dst[...] = un(s + d * (1 - s[..., 3:] / 255))


def poly(pts):
    im = Image.new('L', (W * Q, H * Q)); ImageDraw.Draw(im).polygon([(x * Q, y * Q) for x, y in pts], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) / 255.


def key(rgb):
    """Magenta key of an own master: alpha and despilled colour."""
    c = rgb.astype(float); m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = 1 - np.clip((m - 18) / 170, 0, 1)
    sp = np.clip(m, 0, None); c[..., 0] -= sp; c[..., 2] -= sp
    return np.dstack([c.clip(0, 255), al * 255])


def warp(src, dst_quad, src_quad, col=None):
    """Perspective patch: src_quad of an image to dst_quad of the frame."""
    A = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        x, y = x * Q, y * Q; A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    k = np.linalg.solve(np.array(A, float), np.array(src_quad, float).ravel())
    im = Image.fromarray(src.round().clip(0, 255).astype(np.uint8)).transform((W * Q, H * Q), Image.PERSPECTIVE, tuple(k), Image.BICUBIC).resize((W, H), Image.BOX)
    o = np.array(im).astype(float); o = np.dstack([o[..., :3], poly(dst_quad) * 255])
    if col is not None: o[..., :3] *= col
    return o


def clean(a):
    al = a[..., 3]; solid = ndi.binary_fill_holes(al > 250) & (al < 255); al[solid] = 255
    # nothing but sky is transparent: single-pixel pinholes inside walls are filled from their neighbourhood
    med = np.dstack([ndi.median_filter(a[..., i], 3) for i in range(3)]); a[..., :3] = np.where(solid[..., None], med, a[..., :3])
    c = a[..., :3]; yy, xx = np.mgrid[0:H, 0:W]; top = (yy < 784) | (yy < 800) & ((xx < 22) | (xx > 1648)); near = ndi.distance_transform_edt(al >= 250)
    brick = (c[..., 0] - c[..., 1] > 48) & (c[..., 0] - c[..., 2] > 55); k = top & (al > 0) & (near < 15) & ~(brick & (near > 3))
    g = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; up = np.where(k, np.clip(g - 5, 0, None), 0); dn = np.where(k, np.clip(-3 - g, 0, None), 0)
    c[..., 1] -= up; c[..., 0] -= dn; c[..., 2] -= dn
    lu = c @ LUM; core = (near > 5) & (al == 255) & ~brick & (lu > 110)
    idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
    sm = lambda v: ndi.gaussian_filter(np.where(core, v, 0.), 3) / np.maximum(ndi.gaussian_filter(core.astype(float), 3), 1e-3)
    ref = np.dstack([sm(c[..., i]) for i in range(3)]); ref /= np.maximum(ref @ LUM, 1)[..., None]; ref = ref[idx[0], idx[1]]
    w = np.where(k & (near < 5), np.clip((lu - 70) / 60, .25, .85), 0)[..., None]; a[..., :3] = c * (1 - w) + lu[..., None] * ref * w


def turret(a, ks, left):
    dy, x0, x1, xs, ys, ye = (40, 77, 157, 57, 572, 616) if left else (27, 1601, 1657, 1601, 641, 676)
    # corner block raised with its own cornice and stone; feathered into the untouched course below
    b = np.zeros_like(a); b[ys - dy:ye - dy, x0:x1] = a[ys:ye, x0:x1]
    f = np.ones((H, W)); f[ye - dy - 5:ye - dy] = np.linspace(1, 0, 5)[:, None]
    if left:  # only the block itself, along its receding cornice, never the brick above it
        f *= poly([(77, 577.5 - dy), (157, 577.5 - dy), (157, 577), (77, 577)])
        # receding face: the plain side wall with its cornice, moved up in perspective onto the old cornice line
        quad = [(57, 560), (80, 540), (80, 592), (57, 611)]; w = warp(a[..., :3], quad, [(57, 609), (80, 589), (80, 634), (57, 654)], .93)
        w[..., :3] *= np.where(np.mgrid[0:H, 0:W][1] < 59, .78, 1.)[..., None]; over(a, w)
        eave, front, side = 538, [(88, 511), (125, 511), (159, 539), (77, 539)], [(83, 512), (88, 511), (77, 539), (53, 562)]
        cx, foot, s = 106, 515, 1.02
    else:
        f *= poly([(1601, 645 - dy), (1657, 645 - dy), (1657, 690), (1601, 690)])
        eave, front, side = 618, [(1611, 599), (1638, 599), (1657, 619), (1599, 619)], None
        cx, foot, s = 1625, 602, .66
    over(a, b, f)
    if left:  # the brick beside the two mitred cornice ends becomes the wall course directly below
        for pts, d in (([(77, 571), (92.5, 571), (91, 574.5), (80.5, 587.5), (77, 589)], 56), ([(75, 538), (92, 538), (88, 541.5), (77.5, 551), (75, 552)], 90)):
            over(a, np.roll(a, -d, 0), poly(pts))
    p = lambda q: [(x / 6, y / 6) for x, y in q]
    over(a, warp(ks[..., :3], front, p([(385, 600), (485, 600), (540, 712), (376, 712)]), np.array([1.05, 1.05, 1.06])))
    if side: over(a, warp(ks[..., :3], side, p([(315, 610), (385, 600), (372, 712), (240, 712)]), .72))
    # eave line and its short contact shadow on the cornice
    sh = np.zeros_like(a); sh[..., :3] = (38, 38, 36); pts = ([(53, 562), (77, 539), (159, 539)] if left else [(1599, 619), (1657, 619)])
    lo = [(x, y + 1.6) for x, y in pts]; sh[..., 3] = 235; over(a, sh, poly(pts + lo[::-1])); lo = [(x, y + 5) for x, y in pts]; sh[..., 3] = 70; over(a, sh, poly(pts + lo[::-1]))
    # lantern: dome, drum, neck and gilded ball; openings are dark, not holes
    x, y, x2, y2 = 46, 25, 97, 100; l = ks[y:y2, x:x2].copy(); hole = np.zeros(l.shape[:2]); hole[78 - y:97 - y, 54 - x:91 - x] = 1
    d = np.where(l[..., 3:] > 0, l[..., :3], 0); l[..., :3] = np.where(hole[..., None] > 0, d * l[..., 3:] / 255 * .9 + np.array([30, 32, 31]) * (1 - l[..., 3:] / 255), l[..., :3])
    glow = hole.astype(bool) & (l[..., :3] @ LUM > 95); l[glow, :3] = (34, 36, 35); l[..., 3] = np.maximum(l[..., 3], hole * 255)
    ball = l[:41 - y]; ball[..., :3] = (ball[..., :3] @ LUM)[..., None] * np.array([1.28, .98, .46])
    w, h = (x2 - x) * s, (y2 - y) * s; ax, ay = cx - (71 - x) * s, foot - h
    t = pm(l); T = np.zeros((H * Q, W * Q, 4), np.float32); ox, oy = round(ax * Q), round(ay * Q); r = (round(w * Q), round(h * Q))
    T[oy:oy + r[1], ox:ox + r[0]] = np.dstack([np.array(Image.fromarray(t[..., i].astype(np.float32)).resize(r, Image.BICUBIC)) for i in range(4)]).clip(0, 255)
    over(a, un(T.reshape(H, Q, W, Q, 4).mean((1, 3)).astype(float)))


def houses(op):
    """Distant tenements: one Opole house front per side, reduced and slightly paler."""
    o = np.zeros((H, W, 4))
    for x0, x1, dst in ((38, 145, 0), (1592, 1672, 1641)):
        y0, y1, s = 560, 846, .385; r = pm(op[y0:y1, x0:x1]).astype(np.float32); z = (round((x1 - x0) * s), round((y1 - y0) * s))
        t = un(np.dstack([np.array(Image.fromarray(r[..., i]).resize(z, Image.LANCZOS)) for i in range(4)]).clip(0, 255).astype(float))
        t[..., :3] = t[..., :3] * .9 + np.array([176, 184, 192]) * .1; e = min(W, dst + z[0]); o[788 - z[1]:788, dst:e] = t[:, :e - dst]
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'ksiaz', 'opole', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    a = np.array(im).astype(float); clean(a)
    ks = key(np.array(Image.open(q.ksiaz).convert('RGB'))[DON[1]:DON[1] + 240, DON[0]:DON[0] + 150])
    for left in (True, False): turret(a, ks, left)
    # tenements stay a separate layer behind the hall; only a 3 px margin continues under its edge
    b = houses(key(np.array(Image.open(q.opole).convert('RGB')))); b[ndi.binary_erosion(a[..., 3] > 250, iterations=3, border_value=1)] = 0
    def u8(v):
        v[..., 3][v[..., 3] < 6] = 0; v[..., 3][v[..., 3] > 250] = 255; o = v.round().clip(0, 255).astype(np.uint8); o[o[..., 3] == 0] = 0; return Image.fromarray(o)
    own, back = u8(a), u8(b); m = back.copy(); m.alpha_composite(own); o = np.array(m); o[o[..., 3] == 0] = 0
    Image.fromarray(o).save(q.out / 'master.png', optimize=True); own.save(q.out / 'hall-and-paving.png'); back.save(q.out / 'tenements.png'); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))

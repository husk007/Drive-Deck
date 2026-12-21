#!/usr/bin/env python3
"""Grodzisk Mazowiecki BASE: chroma matte, despill and registered native layers from the V5 RGB master.

terrain_far -> architecture -> terrain_near reproduces base_reference.png exactly.
Hidden bleed: architecture 3 px under the paving, churchyard ground behind the gate bars.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114])
# first ground row along the wall, gate, steps and downpipes, measured on the native master
CONTACT = [(0, 875), (196, 874), (238, 873.4), (238.9, 871), (334, 871), (334.9, 874.4), (371, 874.4), (372, 873), (419, 873), (420, 872.6),
           (534, 873), (534.9, 882.5), (640, 883.2), (750, 885), (929, 888), (985, 877.6), (1063, 877), (1127, 878), (1160, 878.6),
           (1335, 880), (1336, 880.6), (1372, 880.6), (1545, 881.4), (1582, 881.4), (1671, 880.6)]
LAMP = [(44, 889.6), (44, 882), (47, 878), (49, 871), (49, 800), (63, 800), (63, 871), (65, 878), (67.6, 882), (67.6, 889.6)]
FINE = [(486, 166, 614, 228), (524, 6, 572, 86), (782, 254, 816, 298), (54, 526, 100, 566), (53, 566, 66, 700)]  # railing, crosses, lamp


def matte(rgb):
    c = rgb.astype(float); k = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    pure = k > 225; lab, n = ndi.label(pure); size = ndi.sum(pure, lab, range(1, n + 1))
    main = lab == 1 + int(np.argmax(size)); KEY = np.median(c[main], 0)
    d = ndi.distance_transform_edt(~pure)
    fine = np.zeros(pure.shape, bool)
    for x0, y0, x1, y1 in FINE:
        fine[y0:y1, x0:x1] = True
    # anything key-tinted and linked to the sky, plus a 4 px rim of every silhouette
    tint = (k > 14) & (ndi.binary_dilation(pure, iterations=5) | fine); band = (d <= 4.2) | tint
    g = ndi.gaussian_filter
    w = np.clip((14 - k) / 30, 0, 1) ** 2 * np.where(d >= 3.8, 1, .02) + 1e-9
    wf = np.clip((40 - k) / 60, 0, 1) ** 2 * np.clip((110 - c @ L) / 40, .001, 1) + 1e-9
    def est(w, s):
        den = g(w, s); return np.stack([g(c[..., i] * w, s) for i in range(3)], -1) / den[..., None]
    metal = np.array([50, 51, 50.]); f2 = est(wf, 1.6); f2 = .5 * f2.clip(20, 90) + .5 * metal
    F = np.where(fine[..., None], f2, est(w, 1.5))
    gold = np.zeros(pure.shape, bool); gold[67:88, 537:559] = True
    F = np.where(gold[..., None], est(np.clip((c[..., 0] - c[..., 2] - 20) / 30, 0, 1) * np.clip((14 - k) / 30, 0, 1) + 1e-9, 1.2), F)
    v = F - KEY
    alpha = np.clip(((c - KEY) * v).sum(-1) / (v * v).sum(-1), 0, 1)
    alpha = np.where(band, alpha, 1.); alpha[pure] = 0
    alpha = np.where(alpha < .08, 0, np.where(alpha > .965, 1, alpha))
    U = (c - (1 - alpha[..., None]) * KEY) / np.maximum(alpha, .25)[..., None]
    lu = (U @ L).clip(0, 255); lf = F @ L
    lum = np.clip(lu, lf * .4, lf * 1.25)
    E = F * (lum / np.maximum(lf, 1))[..., None]
    out = np.where(band[..., None], E, c)
    near = (d <= 7) | fine
    ex = np.clip(np.minimum(out[..., 0], out[..., 2]) - out[..., 1] - 3, 0, None) * near
    out[..., 0] -= ex; out[..., 2] -= ex
    gr = np.clip(out[..., 1] - np.maximum(out[..., 0], out[..., 2]) - np.where(fine, 1, 4), 0, None) * (near & (d <= 5) | fine)
    out[..., 1] -= gr * np.where(fine, 1, .85)
    out[alpha == 0] = 0
    return np.dstack([out.round().clip(0, 255), (alpha * 255).round()]).astype(np.uint8)


def pmask(shape, pts):
    im = Image.new('L', shape[::-1]); ImageDraw.Draw(im).polygon(pts, fill=1); return np.array(im) > 0


def layers(rgba, rgb):
    h, w = rgba.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; vis = rgba[..., 3] > 0
    x = np.arange(w); cy = np.floor(np.interp(x, *zip(*CONTACT))).astype(int)
    lamp = pmask((h, w), LAMP)
    near = (yy >= cy[None]) & ~lamp & vis
    lu = rgb.astype(float) @ L; G = rgb.astype(int); green = (G[..., 1] > G[..., 0] + 6) & (G[..., 1] > G[..., 2] + 14)
    yard = (xx >= 242) & (xx <= 325) & (yy >= 845) & ~near
    far = yard & ((lu > 82) | (green & (lu > 48)) | ((xx > 286) & (xx < 326)))
    far &= ~((yy >= 868) & (xx < 287))
    hill = (xx >= 386) & (xx <= 403) & (yy >= 768) & (yy < 788) & vis
    far |= hill & (lu < 150)
    arch = vis & ~far & ~near
    out = {}
    for n, m in (('terrain_far', far), ('terrain_near', near), ('architecture', arch)):
        a = np.zeros_like(rgba); a[m] = rgba[m]; out[n] = a
    A = out['architecture']
    for i in range(w):
        r = cy[i]
        if A[r - 1, i, 3] == 255 and not lamp[r, i]:
            A[r:r + 3, i] = A[r - 1, i]
    B = out['terrain_far']; hole = yard & ~far & (A[..., 3] == 255)
    idx = ndi.distance_transform_edt(~(far & (yy > 840)), return_distances=False, return_indices=True)
    B[hole] = B[idx[0][hole], idx[1][hole]]
    return out, cy


def compose(ls):
    im = Image.new('RGBA', ls['architecture'].shape[1::-1])
    for n in ('terrain_far', 'architecture', 'terrain_near'):
        im.alpha_composite(Image.fromarray(ls[n]))
    return np.array(im)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rgb = np.array(Image.open(a.master).convert('RGB')); ref = matte(rgb); ls, cy = layers(ref, rgb)
    diff = int((compose(ls) != ref).any(-1).sum())
    Image.fromarray(ref).save(a.out / 'base_reference.png', optimize=True)
    for n, v in ls.items():
        Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    al = ref[..., 3]; f = ref.astype(int); spill = (np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 25) & (al > 0)
    print(json.dumps({'recompose_diff_pixels': diff, 'partial_alpha': int(((al > 0) & (al < 255)).sum()), 'transparent': int((al == 0).sum()), 'magenta_excess_gt25': int(spill.sum()),
                      'layer_pixels': {n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}}))

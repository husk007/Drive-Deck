#!/usr/bin/env python3
"""Skierniewice BASE: chroma matte, despill and registered native layers from the V5 RGB master.

Outputs terrain_far, terrain_near and architecture (straight-alpha RGBA, 1672x941) plus
base_reference.png. LAYERS order far -> architecture -> near reproduces base_reference exactly.
Hidden 3 px bleed below the facade is covered by terrain_near and prevents hairlines on scaling.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

KEY = np.array([252.6, 2.9, 251.8])
# facade/ground contact, measured on the native master (x, first ground row); beds are refined by colour
CONTACT = [(79, 709.5), (190, 709.5), (340, 709.5), (372, 711.5), (380, 713.5), (389, 714), (397, 716), (433, 716.5),
           (434, 720), (560, 720), (577, 717.5), (579, 717), (606, 717), (640, 716.5), (650, 714), (984, 718), (1000, 718.5),
           (1050, 720.5), (1127, 726.5), (1200, 724.5), (1300, 721), (1310, 721.5), (1420, 726), (1554, 731), (1607, 724.5)]
BEDS = [(80, 372), (655, 1535)]


def matte(rgb):
    c = rgb.astype(float); k = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    sky = k > 225
    lab, n = ndi.label(sky); size = ndi.sum(sky, lab, range(1, n + 1))
    main = lab == 1 + int(np.argmax(size))
    d = ndi.distance_transform_edt(~main)
    cup = np.zeros(sky.shape, bool); cup[200:309, 636:678] = True  # cross, cupola and its openings
    band = (d <= 4.2) | (cup & ((k > 14) | (d <= 6)))
    # foreground estimate: confidence-weighted neighbourhood, interior pixels first
    w = np.clip((14 - k) / 30, 0, 1) ** 2 * np.where(d >= 3.8, 1, .02) + 1e-9
    g = lambda a, s: ndi.gaussian_filter(a, s)
    def est(s):
        den = g(w, s); return np.stack([g(c[..., i] * w, s) for i in range(3)], -1) / den[..., None]
    F = np.where(cup[..., None], est(1.1), est(1.5))
    v = F - KEY
    alpha = np.clip(((c - KEY) * v).sum(-1) / (v * v).sum(-1), 0, 1)
    alpha = np.where(band, alpha, 1.); alpha[main] = 0
    alpha = np.where(alpha < .08, 0, np.where(alpha > .965, 1, alpha))
    # un-mix, then hold the edge chroma to the interior estimate (removes magenta and green rims)
    U = (c - (1 - alpha[..., None]) * KEY) / np.maximum(alpha, .25)[..., None]
    L = np.array([.299, .587, .114]); lu = (U @ L).clip(0, 255); lf = F @ L
    lum = np.clip(lu, lf * .4, lf * 1.25)
    E = F * (lum / np.maximum(lf, 1))[..., None]
    out = np.where(band[..., None], E, c)
    near_sky = (d <= 7) | cup  # residual magenta excess in soft interior pixels
    ex = np.clip(np.minimum(out[..., 0], out[..., 2]) - out[..., 1] - 3, 0, None) * near_sky
    out[..., 0] -= ex; out[..., 2] -= ex
    # bleed colour under fully transparent pixels stays zero to keep PNG small
    out[alpha == 0] = 0
    return np.dstack([out.round().clip(0, 255), (alpha * 255).round()]).astype(np.uint8)


def contact_rows(rgb):
    x = np.arange(rgb.shape[1]); y = np.interp(x, *zip(*CONTACT))
    c = rgb.astype(float); soil = (c.sum(-1) < 270) & (c[..., 0] > c[..., 1] + 4) & (c[..., 0] > c[..., 2])
    for a, b in BEDS:
        for i in range(a, b):
            r0 = int(y[i]) - 4; hit = np.nonzero(soil[r0:r0 + 9, i] & soil[r0 + 1:r0 + 10, i])[0]
            if len(hit):
                y[i] = r0 + hit[0]
        y[a:b] = ndi.median_filter(y[a:b], 3)
    return np.ceil(y).astype(int)


def layers(rgba, rgb):
    h, w = rgba.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    cy = contact_rows(rgb)
    in_x = (xx >= 79) & (xx <= 1607)
    # vertical building edge against the distant lawn
    left = (xx < 80) & (yy >= 690); right = (xx > 1606) & (yy >= 698)
    left &= ~((xx == 79) & (yy < 696)); right &= ~((xx == 1607) & (yy < 700))
    far = (left & (yy < 712 - np.clip(xx - 40, 0, 40) * .03)) | (right & (yy < 717 + (xx - 1607) * .025))
    far &= rgba[..., 3] > 0
    # curb of the left bed rises towards the wall: everything not lawn is near ground
    G = rgb.astype(int); green = (G[..., 1] > G[..., 0] + 4)
    far &= ~(left & (yy >= 709) & ~green)
    near = (in_x & (yy >= cy[None])) | (~in_x & (yy > 690) & ~far & (rgba[..., 3] > 0))
    near |= (left | right) & ~far & (rgba[..., 3] > 0)
    arch = ~far & ~near & (rgba[..., 3] > 0)
    out = {}
    for n, m in (('terrain_far', far), ('terrain_near', near), ('architecture', arch)):
        a = np.zeros_like(rgba); a[m] = rgba[m]; out[n] = a
    # hidden bleed: architecture 3 px under near ground (nearest facade pixel above)
    A = out['architecture']
    for i in range(80, 1607):
        r = cy[i]
        if A[r - 1, i, 3] == 255:
            A[r:r + 3, i] = A[r - 1, i]
    # hidden bleed: distant lawn continues 4 px behind both building corners
    B = out['terrain_far']
    for i, s in ((79, 1), (1607, -1)):
        while B[704, i, 3] == 0:
            i -= s
        for q in range(1, 5):
            col = B[:, i].copy(); sel = (col[:, 3] > 0) & (A[:, i + s * q, 3] == 255)
            B[sel, i + s * q] = col[sel]
    return out, cy


def compose(ls):
    im = Image.new('RGBA', (1672, 941))
    for n in ('terrain_far', 'architecture', 'terrain_near'):
        im.alpha_composite(Image.fromarray(ls[n]))
    return np.array(im)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rgb = np.array(Image.open(a.master).convert('RGB')); ref = matte(rgb); ls, cy = layers(ref, rgb)
    comp = compose(ls); diff = int((comp != ref).any(-1).sum())
    Image.fromarray(ref).save(a.out / 'base_reference.png', optimize=True)
    for n, v in ls.items():
        Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    al = ref[..., 3]; f = ref.astype(int); spill = (np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 25) & (al > 0)
    print(json.dumps({'recompose_diff_pixels': diff, 'partial_alpha': int(((al > 0) & (al < 255)).sum()), 'transparent': int((al == 0).sum()), 'magenta_excess_gt25': int(spill.sum())}))

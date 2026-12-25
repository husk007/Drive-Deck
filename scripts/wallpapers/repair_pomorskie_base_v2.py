#!/usr/bin/env python3
"""Pojezierze Pomorskie, Lake Drawsko from the Warnileg-Uraz viewpoint BASE V2: the project's own master of 10 December 2026 taken apart. No generation, no outside pixels.

1. Painted sky -> true alpha along the hills and the two headlands.
2. The belt of trees below the viewpoint is lifted off as its own matte (gaps between leaves keep their transparency); it belongs to the seasons.
3. Under the trees lies continuous ground: the lake runs on with ripples growing towards the viewer, then a reed fringe and a slope.
4. The grass slope keeps its blades: they are cut out of the leaves behind them.
Planes: back = hills beyond the lake, main = lake, headlands and near shore, front = grass slope.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_mazury_base_v2 as M
from repair_mazury_base_v2 import H, L, REPO, W, X, Y, g, line, noise, over, ss

SRC = REPO / 'assets/wallpapers/candidates/region-pojezierze-pomorskie-local-intake-3fa0404700e767a2/master.png'; HOR = 250.; x_ = X[0]
CREST = [(0, 872), (60, 868), (150, 862), (210, 855), (300, 850), (350, 846), (420, 839), (520, 826), (620, 818), (700, 806), (800, 784), (880, 770), (950, 753), (1050, 729), (1130, 708), (1200, 691), (1300, 668), (1400, 640), (1480, 616), (1560, 594), (1672, 580)]      # solid turf; blades rise above it
BANK = [(0, 736), (200, 742), (420, 730), (620, 706), (800, 676), (1000, 632), (1200, 588), (1400, 538), (1540, 500), (1672, 474)]                                 # near waterline under the trees
NEAR_R = [(1440, 482), (1462, 474), (1476, 455), (1494, 440), (1508, 436), (1508, 424), (1522, 412), (1540, 408), (1553, 397), (1570, 400), (1584, 392), (1606, 390), (1624, 398), (1640, 404), (1656, 400), (1673, 406), (1673, 960), (1440, 960)]                                  # near crowns before the right headland


def curve(p, s=9): return ndi.gaussian_filter1d(np.interp(x_, *zip(*p)), s, mode='nearest').astype(np.float32)


def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255


def big(m, n): lab, _ = ndi.label(m, np.ones((3, 3))); k = np.bincount(lab.ravel()); k[0] = 0; return k[lab] > n


def fill(c, ok): j = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); return c[j[0], j[1]]


def split(c):
    """Mattes of the sky, the near trees and the grass slope."""
    lu = c @ L; bg = c[..., 2] - c[..., 1]; warm = c[..., 0] - c[..., 1]; sky = np.array([158, 202, 244], np.float32)
    ok = ndi.binary_erosion(lu < 128, iterations=1) & (Y > 240) | (Y > 300); solid = fill(c, ok); d = ((sky - c) * (sky - solid)).sum(2) / np.maximum(((sky - solid) ** 2).sum(2), 1); land = np.where(Y > 300, 1, np.clip((d - .06) / .86, 0, 1)); land[:236] = 0; core = ndi.binary_opening(land > .95, np.ones((3, 5))); land = np.maximum(land, np.maximum.accumulate(core, 0))      # bright fields below the skyline are land
    cr = curve(CREST, 8); tur = np.clip(Y - cr[None] + .5 + 1.2 * line(4, 3)[None], 0, 1); up = ss(-52, -34, Y - cr[None]); lift = lu - g(lu, (7, 7)); blade = np.clip((warm + 9 + .10 * lift) / 16, 0, 1) * np.clip((lu - 66) / 34, 0, 1) * up * (x_ > 128); blade = np.where(big(blade > .35, 14) | ndi.binary_dilation(big(blade > .35, 14)), blade, 0); front = np.maximum(tur, blade)
    wat = np.array([134, 162, 189], np.float32); wl = np.interp(Y[:, 0], [312, 400, 620], [152, 160, 158])[:, None]; a = np.maximum(np.clip((26 - bg - 7) / 22, 0, 1), np.clip((wl - 24 - lu) / 34, 0, 1))
    right = poly(NEAR_R); open_ = (Y > np.interp(x_, [0, 1330, 1440, 1492, 1500, 1501, 1672], [440, 440, 440, 434, 432, 380, 380])[None]) * 1.; ragged = g(right, .8); jag = np.clip(.5 + (g(lu, 1) - g(lu, 5)) / 26, 0, 1); ragged = np.clip((g(right, 2.2) - .5) * 3.2 + jag, 0, 1) * (g(right, 2.2) > .06)
    on_head = (x_[None] > 1500) & (Y < 424); tree = np.where(on_head, ragged, a * open_ * np.where(x_[None] > 1506, np.maximum(ragged, 1), 1)); tree = np.where(big(tree > .3, 60) | ndi.binary_dilation(big(tree > .3, 60), iterations=2), tree, 0)
    tree = np.where(Y > np.interp(x_, [0, 1672], [640, 640])[None], np.maximum(tree, ss(.25, .8, tree)), tree); tree[tree < .04] = 0; bot = np.clip(cr[None] + 14 - Y, 0, 1); tree = tree * bot
    rgb = np.clip((c - (1 - tree[..., None]) * wat) / np.maximum(tree, .22)[..., None], 0, 235); rgb = np.where(on_head[..., None], c, rgb); rgb[..., 2] = np.minimum(rgb[..., 2], rgb[..., 1] * .84); clean = (front < .08) & (tree > .5) & (Y < cr[None] - 2); rgb = np.where(((front > .04) & (tree > 0))[..., None], fill(g(rgb, (.5, .5, 0)), clean), rgb)
    return land, tree, rgb, front, cr, solid


def lake(c, seen, free):
    """Water of the master where it is visible; under the trees the same water, magnified as the distance shrinks."""
    ok = seen; w = ok * 1.; hi = np.zeros_like(c); sm = lambda s: g(c * w[..., None], (*s, 0)) / np.maximum(g(w, s), 1e-3)[..., None]
    row = np.array([np.median(c[y, ok[y]], 0) if ok[y].sum() > 60 else [np.nan] * 3 for y in range(H)]); good = np.isfinite(row[:, 0]) & (np.arange(H) < 560); r = np.stack([np.interp(np.arange(H), np.nonzero(good)[0], row[good, i]) for i in range(3)], 1); k = ss(520, 860, Y[:, 0])[:, None]; r = ndi.gaussian_filter1d(r, 14, axis=0) * (1 - k) + np.array([112, 141, 162]) * k
    z = np.maximum((Y - HOR) / 172, .3); src = c[395:452, 500:1220]; src = src - g(src, (9, 40, 0)); sh, sw = src.shape[:2]; yy = np.cumsum(1 / z, 0); fold = lambda v, n: np.abs((v % (2 * n - 2)) - (n - 1)); q = 0
    for i, zi in enumerate((1.15, 1.6, 2.2, 3.0)):      # bands of constant width scale: no streaks running to a point
        near = ss(.32, .05, np.abs(np.log(z / zi))) if 0 < i < 3 else ss(.32, .05, (np.log(z / zi)) * (1 if i == 0 else -1)); q = q + near[..., None] * cv2.remap(src, fold(X / zi + 173 * i, sw).astype(np.float32), fold(yy + 19 * i, sh).astype(np.float32), cv2.INTER_CUBIC)
    syn = r[:, None] + q * 1.15 + 1.6 * noise((3, 60), 11)[..., None]
    near = np.clip(g(w, (10, 26)) * 1.6, 0, 1)[..., None]; low = sm((10, 40)); syn = syn + (np.nan_to_num(low) - r[:, None]) * near * .9; m = (seen * ss(0, 14, free))[..., None]; o = c * m + syn * (1 - m)
    t = (o @ L)[..., None]; return (o * .52 + t * .48 * np.array([.98, 1.0, 1.03])) * .90      # quieter blue: colour of the sky must not stay in the water


def shore_reeds(bank):
    mc = np.array(Image.open(M.SRC).convert('RGB')).astype(np.float32); ra, rf = M.reeds(mc); P = np.dstack([rf * ra[..., None], ra]).astype(np.float32); parts = [P[560:836, 2:250], P[540:840, 1400:1668]]; r = np.random.default_rng(4); thin = line(48, 12) + .5 * line(17, 13); out = np.zeros((H, W, 4), np.float32)
    for lay in range(3):
        for x in range(-60, W, 17):
            q = parts[r.integers(2)]; q = q[:, ::-1] if r.random() < .5 else q; p = thin[int(np.clip(x + 20, 0, W - 1))]; z = np.interp(x, [0, 1672], [.19, .10]) * r.uniform(.6, 1.1) * float(np.clip(1 + .22 * p, .45, 1.25))
            if r.random() > .75 + .45 * p: continue
            q = cv2.resize(q, None, fx=z * 1.1, fy=z, interpolation=cv2.INTER_AREA); h, w = q.shape[:2]; q = q * np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 7, 0, 1)[None, :, None]; y = int(bank[int(np.clip(x + w / 2, 0, W - 1))] + 2 + lay * 4 + r.integers(-2, 4) - h); a, b = max(x, 0), min(x + w, W)
            if b > a: s = q[:, a - x:b - x]; d = out[y:y + h, a:b]; out[y:y + h, a:b] = s + d * (1 - s[..., 3:])
    al = np.clip(out[..., 3:], 0, 1); rgb = out[..., :3] / np.maximum(al, .03); t = (rgb @ L)[..., None]; return np.dstack([(rgb * .4 + t * np.array([1.06, 1.0, .72]) * .6) * 1.0, al])


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); land, tree, leaf, front, cr, solid = split(c); bg = c[..., 2] - c[..., 1]; lu = c @ L; end = 311.
    # headlands: greener than the hazy hills and the water; the right one runs on behind the near trees
    green = g(-bg, 1.0); left = (green > 7) | (lu < 62); left &= (x_ < 500) & (Y > 236) & (Y < 432); left = ndi.binary_fill_holes(ndi.binary_opening(big(left, 3000), iterations=1)); right = ((green > 7) | (lu < 62)) & (x_ > 1210) & (Y > 236) & (Y < 424) & (tree < .5); right = ndi.binary_fill_holes(ndi.binary_opening(big(right, 3000), iterations=1)); foot = curve([(1500, 418), (1560, 419), (1672, 420)], 4) + .8 * line(5, 6); top = Y > 300; right |= (x_ > 1500) & (Y < foot[None]) & top
    left |= (x_ < 60) & (Y > 252) & (Y < 418); right |= (x_ > 1560) & (Y > 300) & (Y < 420); head = np.clip((g((left | right) * 1., .8) - .2) / .6, 0, 1) * land
    hid = ndi.binary_dilation(tree > .04, iterations=3) & right; own = c.copy(); mir = cv2.remap(c, np.clip(2 * 1492 - X, 0, W - 1).astype(np.float32), np.clip(Y - .05 * (X - 1492) - 2, 0, H - 1), cv2.INTER_LINEAR); k = g(hid * 1., 1.5)[..., None]; own = own * (1 - k) + mir * k      # reed edge and wood mirrored under the near crowns
    seen = ~ndi.binary_dilation((tree > .02) | (front > .02), iterations=4) & (head < .45) & (Y > end + 2); seen &= ~ndi.binary_dilation((bg < 14) & (Y > 436), iterations=4); w = lake(c, seen, ndi.distance_transform_edt(~ndi.binary_dilation(((tree > .02) | (front > .02)) | (bg < 14) & (Y > 436), iterations=4)))
    fr = fill(c, ~ndi.binary_dilation(head > .02, iterations=4) & (land > .98) & (Y < 310) & ((green < 3) | (x_ > 520) & (x_ < 1200)) & (x_ > 170) & (x_ < 1570)); far = np.where(((head > .02) | (Y > 309) | (land < .98))[..., None], fr, c); far = np.where(((head < .02) & (land < 1))[..., None], solid, far); far = far * .96 + 3
    # near shore: turf of the master, darker and browner, laid under the trees
    bank = curve(BANK, 30) + 3 * line(60, 21) + 1.2 * line(9, 22); d = Y - bank[None]; tur = c[800:935, 700:1660]; th, tw = tur.shape[:2]; fold = lambda v, n: np.abs((v % (2 * n - 2)) - (n - 1)); q = cv2.remap(tur, fold(X * 1.25, tw).astype(np.float32), fold((Y + .27 * X) * 1.5, th).astype(np.float32), cv2.INTER_AREA); t = (q @ L)[..., None]; soil = (q * .30 + t * np.array([1.04, .98, .74]) * .70) * (.72 + .08 * noise((9, 26), 23))[..., None]; dirt = np.array([96, 85, 64]) * (1 + .10 * noise((1.2, 2.), 24))[..., None]; m = ss(-.4, 1.1, noise((6, 17), 25))[..., None] * .45; soil = soil * (1 - m) + dirt * m; soil = soil * (1 - .22 * ss(16, 0, d))[..., None]
    lm = np.clip(d + .5, 0, 1); reed = shore_reeds(bank); shade = np.maximum(ss(16, 0, -d) * .40 * (d < 1), 0); w = w * (1 - shade[..., None] * np.array([.9, .85, .85])); n = np.dstack([w, np.clip(Y - end + .5, 0, 1) * (Y > 300)]); full = over(over(n.astype(np.float32), np.dstack([own, head])), np.dstack([soil, lm])); full = over(full, reed)
    f = c.copy(); f = np.where(((front > 0) & (front < .97))[..., None], fill(c, (front > .97) & (c[..., 0] - c[..., 1] > -2)), f)
    lf = f @ L; low = np.maximum(g(lf, (6, 9)) * .82 / np.maximum(lf, 8), 1); f = np.where(((np.abs(Y - cr[None] + 2) < 14) & (front > 0))[..., None], f * np.minimum(low, 3)[..., None], f)      # no black crumbs of leaf shade along the crest
    rgba = lambda v, q: (lambda z: np.where(z[..., 3:] == 0, 0, z))(np.dstack([np.clip(v, 4, 246), np.where(q < .02, 0, q) * 255]).round().clip(0, 255).astype(np.uint8)); F, N, A = rgba(far, land * (Y < end + 6)), rgba(full[..., :3], full[..., 3]), rgba(f, front); im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); im.alpha_composite(Image.fromarray(A)); B = np.array(im); B[B[..., 3] == 0] = 0; im = Image.fromarray(N); im.alpha_composite(Image.fromarray(A)); NA = np.array(im); NA[NA[..., 3] == 0] = 0
    return dict(base=B, far=F, near=NA, main=N, occ=dict(back=F[..., 3] / 255., main=N[..., 3] / 255., front=A[..., 3] / 255.), water=(Y > end) & (head < .5) & (lm < .5) & (reed[..., 3] < .5) & (A[..., 3] < 128), head=head, reed=reed[..., 3], soil=lm * (1 - reed[..., 3]), front=A[..., 3] / 255., tree=tree, leaf=leaf, crest=cr, bank=bank, d=Y - cr[None])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum()), 'tree_px': int((r['tree'] > .5).sum())}))

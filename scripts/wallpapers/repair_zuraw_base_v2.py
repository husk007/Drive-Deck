#!/usr/bin/env python3
"""Gdansk Crane BASE V2: bounded repair of the field-batch-v1 master. Own masters only: no generation, no photo pixels.

1. Green/magenta chroma-key residue on roof edges, chimneys and gables is removed; pinholes inside walls are closed.
2. The broken weather vane becomes a gilded crane on an iron spindle, the landmark's real emblem (drawn small, 8x oversampled).
3. The nearly black timber gets the weathered brown of the restored crane; grain and shading stay.
4. The pale baroque house north of the crane, where no such house stands, becomes a second brick bay with large
   windows built from the neighbouring brick front of the same master.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, Q = 941, 1672, 8
LUM = np.array([.299, .587, .114])
CRANE = [(757, 262), (893, 84), (992, 206), (970, 270), (966, 480), (1017, 598), (1010, 612), (958, 625), (957, 728), (828, 728), (827, 625), (750, 612), (748, 598), (806, 480), (800, 250)]


def poly(pts, q=4):
    im = Image.new('L', (W * q, H * q)); ImageDraw.Draw(im).polygon([(x * q, y * q) for x, y in pts], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) / 255.


def over(a, src, m):
    m = m[..., None]; sa, da = src[..., 3:] / 255 * m, a[..., 3:] / 255; o = sa + da * (1 - sa)
    a[..., :3] = np.where(o > 0, (src[..., :3] * sa + a[..., :3] * da * (1 - sa)) / np.maximum(o, 1e-6), 0); a[..., 3:] = o * 255


def clean(a):
    """Natural materials of the skyline are warm or grey (R >= G >= B); anything greener or more violet beside the sky is key residue."""
    al = a[..., 3]; al[ndi.binary_fill_holes(al > 250) & (al < 255)] = 255; al[al < 40] = 0
    lab, n = ndi.label(al > 0); size = ndi.sum(al > 0, lab, range(n + 1)); al[(size < 400)[lab]] = 0          # detached crumbs
    c = a[..., :3]; near = ndi.distance_transform_edt(al >= 250); yy = np.mgrid[0:H, 0:W][0]; zone = (al > 0) & (yy < 470) & (near < 11); lu = c @ LUM
    odd = np.maximum(np.clip(c[..., 1] - c[..., 0], 0, None), np.clip(c[..., 2] - c[..., 1], 0, None))
    core = (near > 7) & (al == 255) & (lu > 45); sm = lambda v: ndi.gaussian_filter(np.where(core, v, 0.), 4) / np.maximum(ndi.gaussian_filter(core.astype(float), 4), 1e-4)
    ref = np.dstack([sm(c[..., i]) for i in range(3)]); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); ref /= np.maximum(ref @ LUM, 1)[..., None]; ref = ref[idx[0], idx[1]]
    w = np.where(zone, np.clip(odd / 14 + np.clip((4.5 - near) / 4, 0, .75), 0, 1), 0)[..., None]
    a[..., :3] = c * (1 - w) + np.minimum(lu, 215)[..., None] * ref * w


def timber(a):
    c = a[..., :3]; lu = c @ LUM; sat = c.max(-1) - c.min(-1); m = (sat < 34) & (lu < 125) & (poly(CRANE) > .5)
    m = ndi.binary_opening(ndi.binary_closing(m, iterations=1), iterations=1); w = ndi.gaussian_filter(m.astype(float), .8)[..., None] * .9
    a[..., :3] = c * (1 - w) + (lu * 1.16 + 3)[..., None] * np.array([1.29, .93, .72]) * w


def bay(a):
    src = a.copy(); yy, xx = np.mgrid[0:H, 0:W].astype(float); X0, D0, SX, SY, B = 1317, 1470, 136 / 140, .97, 704
    roof = src[384:430, 285:365].copy()                                              # tiles seen from the front, own master
    old = poly([(1467, 380), (1606, 380), (1606, 733), (1467, 733)]) > .5
    a[(xx >= 1471) & (xx < 1566) & (yy < 408) | (xx >= 1455) & (xx < 1482) & (yy < 419)] = 0                                   # old gable top and the sliver of roof beside it
    t = np.tile(roof, (3, 2, 1))[:70, :100]; patch = np.zeros_like(a); patch[408:478, 1510:1610] = t; patch[..., :3] *= .97
    light = (abs(src[..., 0] - src[..., 2]) < 60) & (src[..., :3] @ LUM > 95) | (xx < 1572); over(a, patch, ((xx >= 1530) & (xx < np.where(yy < 440, 1590, 1606)) & (yy >= 408) & (yy < 478) & ndi.binary_dilation(light, iterations=2) & old).astype(float))
    sx, sy = X0 + (xx - D0) / SX, np.where(yy < B, B - (B - yy) / SY, yy); p = np.dstack([src[..., :3] * src[..., 3:] / 255, src[..., 3]])
    s = np.dstack([ndi.map_coordinates(p[..., i], [sy, sx], order=3, mode='nearest') for i in range(4)]).clip(0, 255); s[..., :3] = np.where(s[..., 3:] > 0, s[..., :3] * 255 / np.maximum(s[..., 3:], 1e-6), 0).clip(0, 255)
    s[..., :3] = s[..., :3] * [.93, .96, .99]                                          # a slightly cooler brick tells the two bays apart
    f = lambda x, y: (D0 + (x - X0) * SX, y if y >= B else B - (B - y) * SY)
    m = poly([f(*q) for q in ((1299, 436), (1328, 383), (1374, 368), (1374, 346), (1396, 346), (1396, 362), (1456, 446), (1457, 733), (1317, 733), (1317, 462), (1299, 462))]); m[(xx < 1470) & (yy > 440)] = 0; m[xx >= 1606] = 0
    over(a, s, m)
    c = 1466                                                                        # the street lamp and pipe funnel stood half against the pale wall: their right halves mirror the left ones
    for y0, y1, n in ((466, 486, 7), (636, 700, 9), (700, 735, 5)): a[y0:y1, c + 1:c + 1 + n] = src[y0:y1, c - n:c][:, ::-1]
    a[486:636, 1469:1471] = src[486:636, 1462:1464]                                  # pale rim along the downpipe


def vane(a):
    a[:86, 880:920] = 0; a[108:140, 838:852][(a[108:140, 838:852, 3] < 250)] = 0
    im = Image.new('RGBA', (60 * Q, 80 * Q)); g = ImageDraw.Draw(im); ox, oy = 863, 14; P = lambda *p: [((x - ox) * Q, (y - oy) * Q) for x, y in p]
    iron, gold, dark = (52, 48, 44, 255), (196, 158, 78, 255), (140, 106, 48, 255); g.rectangle(P((892.2, 50), (893.8, 90)), fill=iron); g.ellipse(P((889.8, 72), (896.2, 78.4)), fill=iron); g.polygon(P((891, 80), (895, 80), (898, 91), (888, 91)), fill=iron)
    g.rectangle(P((883, 60.5), (903, 65)), fill=dark); g.polygon(P((883, 60.5), (878.5, 62.7), (883, 65)), fill=dark); g.rectangle(P((884, 61.3), (902, 62.6)), fill=gold)      # date plate
    g.line(P((892, 60), (892.6, 48)), fill=dark, width=Q); g.line(P((895, 60), (894.6, 48)), fill=dark, width=Q)                                                              # legs
    g.polygon(P((887.2, 41.5), (889, 39.4), (893, 39.6), (899, 42.5), (906.5, 50.5), (902.5, 50), (899, 49.8), (893.5, 49.4), (889.5, 47)), fill=gold); g.polygon(P((895, 44.5), (906.5, 50.5), (902.5, 50), (897, 49)), fill=dark)
    g.line(P((888.8, 43), (886.2, 38), (886.4, 33), (888, 29.6), (886.6, 27)), fill=gold, width=round(1.9 * Q), joint='curve'); g.ellipse(P((884, 24.8), (888.4, 28.8)), fill=gold); g.polygon(P((885, 26), (885, 28.4), (878.4, 29.6)), fill=dark)
    r = np.array(im).astype(float); r[..., :3] *= r[..., 3:] / 255; r = r.reshape(80, Q, 60, Q, 4).mean((1, 3)); v = np.zeros_like(a); v[oy:oy + 80, ox:ox + 60] = np.dstack([np.where(r[..., 3:] > 0, r[..., :3] * 255 / np.maximum(r[..., 3:], 1e-6), 0), r[..., 3]])
    over(a, v, np.ones((H, W)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    a = np.array(im).astype(float); clean(a); timber(a); bay(a); vane(a)
    a[..., 3][a[..., 3] < 6] = 0; a[..., 3][a[..., 3] > 250] = 255; o = a.round().clip(0, 255).astype(np.uint8); o[o[..., 3] == 0] = 0
    Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))

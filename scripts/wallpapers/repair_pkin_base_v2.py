#!/usr/bin/env python3
"""Warsaw PKiN BASE V2: bounded repair of the field-batch-v1 master. No generation, no photo pixels.

1. Chroma-key residue: green/magenta cast on finials, roof edges and glass is limited; edge pixels of the
   palace take stone chroma, the spire gets its muted gold back instead of key-tinted yellow-green.
2. Top margin: above y=440, x>=940 holds only the palace tower. It is resampled vertically (440 -> 416),
   so the spire tip keeps a clear margin; everything else stays pixel for pixel in place.
3. The rear lamps at x 487 and 1529 had no heads and the right one had a bent post; both get the head of
   the own lamp at x 1256, reduced to their distance.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

H, W = 941, 1672
SEAM, TOP_SHIFT, TOWER_X = 440, 24, 940
LUM = np.array([.299, .587, .114])
STONE, GOLD, BRONZE = np.array([1.13, .98, .80]), np.array([1.22, .98, .52]), np.array([1.10, 1.0, .75])


def limit(a, k, lo, hi):
    """Keep green-versus-magenta deviation inside lo..hi where k."""
    m = a[..., 1] - (a[..., 0] + a[..., 2]) / 2
    up = np.where(k, np.clip(m - hi, 0, None), 0); dn = np.where(k, np.clip(lo - m, 0, None), 0)
    a[..., 1] -= up; a[..., 0] -= dn; a[..., 2] -= dn


def build(ls):
    im = Image.new('RGBA', (W, H))
    for l in ls: im.alpha_composite(l)
    a = np.array(im).astype(float); yy, xx = np.mgrid[0:H, 0:W]; al = a[..., 3]
    built = np.array(ls[1])[..., 3] > 0; edge = ndi.binary_dilation(al < 250, iterations=4) & built & (yy < 720)
    pal = built & (xx > 640) & (xx < 1486) & (yy < 640) & ~((xx > 1050) & (xx < 1090) & (yy > 620)); spire = pal & (yy < 160) & (xx > 1070) & (xx < 1125)
    # pink signs/roof specks on the skyline, then glass and lamp edges, then stone
    limit(a, built & ~pal, -7, 14); limit(a, edge & ~pal, -4, 6); limit(a, pal & ~spire, -5, 4)
    lu = (a[..., :3] @ LUM)
    def tint(k, col, w): a[..., :3] = np.where(k[..., None], a[..., :3] * (1 - w) + lu[..., None] * col * w, a[..., :3])
    tint(edge & pal & ~spire, STONE, .75)
    par = pal & (yy > 232) & (yy < 300) & (xx > 1015); hot = (edge & pal & ~spire | par) & (lu > 168)
    a[..., :3] = np.where(hot[..., None], (168 + (lu - 168) * .5)[..., None] * STONE, a[..., :3])
    tint(spire & (yy < 108), GOLD, .9); tint(spire & (yy >= 108), BRONZE, .75)
    # rear lamps: straighten the right post, then add the missing heads
    a[667:684, 1527:1529, :3] = a[667:684, 1524:1526, :3]; a[671:685, 1529:1531, :3] = a[688:702, 1529:1531, :3]
    head = np.dstack([a[652:662, 1246:1265, :3], np.zeros((10, 19))])
    for r, (p, q) in enumerate([(1, 18), (1, 18), (2, 17), (3, 16), (4, 15), (5, 13), (6, 13), (7, 12), (8, 12), (8, 12)]): head[r, p:q, 3] = 255
    head[0, :, 3] = 0; sm = np.array(Image.fromarray(head.round().astype(np.uint8)).resize((11, 6), Image.BOX)).astype(float)
    for cx, y in ((487, 662), (1530, 666)):
        r = a[y:y + 6, cx - 5:cx + 6]; w = sm[..., 3:] / 255; oa = w + r[..., 3:] / 255 * (1 - w)
        r[..., :3] = (sm[..., :3] * w + r[..., :3] * r[..., 3:] / 255 * (1 - w)) / np.maximum(oa, 1e-6); r[..., 3:] = oa * 255
    t = a[:SEAM, TOWER_X:].astype(np.float32); t[..., :3] *= t[..., 3:] / 255
    ch = [np.array(Image.fromarray(t[..., i]).resize((W - TOWER_X, SEAM - TOP_SHIFT), Image.LANCZOS)) for i in range(4)]
    ta = np.clip(ch[3], 0, 255); a[:SEAM, TOWER_X:] = 0
    a[TOP_SHIFT:SEAM, TOWER_X:, :3] = np.stack(ch[:3], -1) * 255 / np.maximum(ta, 1)[..., None]; a[TOP_SHIFT:SEAM, TOWER_X:, 3] = ta
    a[..., 3][a[..., 3] < 6] = 0; a[..., 3][a[..., 3] > 250] = 255
    o = a.round().clip(0, 255).astype(np.uint8); o[o[..., 3] == 0] = 0
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    m = build([Image.open(p).convert('RGBA') for p in (q.far, q.architecture, q.near)])
    Image.fromarray(m).save(q.out / 'master.png', optimize=True); al = m[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))

#!/usr/bin/env python3
"""Lodz Manufaktura TRUNKS: bare shrubs in the four planters, registered to BASE V2.

Position and size of each shrub follow the project's field-batch-v1 master, from which BASE V2 cleared them. The twigs are the crown of
the project's own generated vegetation_tree_bare_01.png with real alpha, rooted below the rim of the box; no outside pixels.
Order: BASE main, trunks_front, crowns_<season>_front, BASE front (the planter walls hide the feet of the stems).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, over, save, ss

# planter id: root x, rim of the box, crown width, height above the rim, mirrored, part of the crown used (smaller shrubs show fewer, thicker boughs)
SHRUBS = {'planter_1': (257, 783.5, 98, 76, 0, .84), 'planter_2': (710, 762.5, 60, 48, 1, .66), 'planter_3': (862, 757.5, 50, 42, 0, .62), 'planter_4': (1061, 748.5, 31, 30, 1, .56)}
CROWN, ROOT = (238, 105, 1012, 668), (625, 640)            # crown box and joint of the boughs in the 1254 px sprite


def shrub(sp, cx, rim, w, h, flip, z=1., squeeze=1., lean=0.):
    """Area-averaged crown; thin twigs keep their weight. Boughs are bent upright towards the root, as in a many-stemmed shrub."""
    k = 4; x0, y0, x1, y1 = CROWN; a = np.asarray(sp).astype(float); a[..., :3] *= a[..., 3:] / 255.; yy, xx = np.mgrid[0:H * k, 0:W * k]; X, Y = (xx + .5) / k, (yy + .5) / k
    bx = slice(int((rim - h - 6) * k), int((rim + 4) * k)), slice(int((cx - w) * k), int((cx + w) * k)); X, Y = X[bx], Y[bx]; t = np.clip((rim + 1 - Y) / h, 0, 1.2); u = (X - cx - lean * t * w) / (w * squeeze) * (-1 if flip else 1)
    u = u / (.30 + .70 * ss(0, .62, t)); sx, sy = ROOT[0] + z * u * (x1 - x0), ROOT[1] - 14 - z * t * (ROOT[1] - 14 - y0)
    end = np.hypot(u / .52, (t - .35) / .68) + .09 * np.sin(9 * np.arctan2(t - .35, u) + cx) + .06 * np.sin(23 * np.arctan2(t - .35, u))          # uneven ends where the crown is cut shorter

    pre = [ndi.gaussian_filter(a[..., i], .8) for i in range(4)]; q = np.dstack([ndi.map_coordinates(p, [sy, sx], order=1) for p in pre]); q[Y > rim + 1.5] = 0; q *= ss(1.03, .86, end)[..., None] if z < 1 else 1
    c = np.zeros((H * k, W * k, 4)); c[bx] = q; c = c.reshape(H, k, W, k, 4).mean((1, 3)); al = c[..., 3:]; rgb = np.where(al > .2, c[..., :3] * 255 / np.maximum(al, .2), 0); return np.dstack([rgb, 255 * (1 - np.exp(-1.9 * al / 255.))])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--tree', type=Path, required=True); ap.add_argument('--out', type=Path); q = ap.parse_args(); o = q.out or q.scene; o.mkdir(parents=True, exist_ok=True)
    sp = Image.open(q.tree).convert('RGBA'); front = np.asarray(Image.open(q.scene / 'occlusion_front.png'))[..., 3] / 255.; y = np.mgrid[0:H, 0:W][0] + .5; out = np.zeros((H, W, 4)); box = {}
    for n, (cx, rim, w, h, f, z) in SHRUBS.items():
        v = np.zeros((H, W, 4))
        for dx, hh, fl, sq, le in ((.07, .88, 1 - f, .86, .03), (-.02, 1., f, 1., 0)): v = over(v, shrub(sp, cx + dx * w, rim, w, h * hh, fl, z, sq, le))
        v[..., :3] *= (.52 + .36 * ss(rim, rim - h, y))[..., None] * np.array([1.0, .90, .84]); out = over(out, v); box[n] = [int(b) for b in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()]
    out[..., 3] *= 1 - front; out[..., 3][out[..., 3] < 5] = 0; save(out, o / 'trunks_front.png'); print(json.dumps(box))

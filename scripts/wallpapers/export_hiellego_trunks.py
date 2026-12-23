#!/usr/bin/env python3
"""Hiellego TRUNKS: the row of small clipped standards with wooden stakes in the grates of the right pavement, registered to BASE V8.

Both the tree and the wood come from the project's own generated vegetation_tree_bare_01.png; no third-party pixels.
Proportions (slim clear stem, small ball crown, three stakes) follow the MWFC street photograph, used as a reference only.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, place, save, ss

HORIZON = 668
# id, foot x, foot y, height relative to the distance below the horizon, mirrored, haze, warp phase, stake spread; far trees first
TREES = [('maple_5', 864, 715, 2.86, True, .10, 4.4, .072), ('maple_4', 952, 731, 2.94, False, .06, 2.9, .070), ('maple_3', 1119, 757, 2.84, True, .02, 1.6, .058),
         ('maple_2', 1249, 780, 2.96, False, .0, 5.3, .078), ('maple_1', 1478, 822, 2.88, True, .0, .5, .080)]
FORK, FOOT, CX = 615, 1138, 619                       # rows and column of the source tree
SH, CW = 1543 + 60, 1254                              # sprite: crown at source size, stem stretched 2x (slimmer), padded
fork_y, foot_y = FORK - 118 + 40, FORK - 118 + 40 + 2 * (FOOT - FORK)


def tree(im):
    v = np.asarray(im.convert('RGBA')).astype(float); y = np.arange(SH, dtype=float)
    src = np.where(y < fork_y, y - 40 + 118, FORK + (y - fork_y) / 2); p = v.copy(); p[..., :3] *= p[..., 3:] / 255.
    slim = 1 + .34 * ss(fork_y - 10, fork_y + 170, y) - .30 * ss(foot_y - 130, foot_y, y)          # young stem, slightly flared at the foot
    q = np.dstack([ndi.map_coordinates(p[..., i], [np.broadcast_to(src[:, None], (SH, CW)), CX + (np.arange(CW) - CX) * slim[:, None]], order=1) for i in range(4)]); q[foot_y:] = 0
    q[..., :3] *= 255 / np.maximum(q[..., 3:], 1)
    lu = (q[..., :3] @ L)[..., None]; low = ss(fork_y - 40, fork_y + 60, y)[:, None, None]; calm = lu * (1 - .72 * low) + 96 * .72 * low   # flaking plane bark becomes the plain grey bark of a young maple
    q[..., :3] = calm * np.array([1.07, .97, .885]) * .84; return q


def stakes(spread, seed):
    """Three round softwood stakes and cross rails; grain is the stem texture itself, lightened."""
    out = np.zeros((SH, CW, 4)); total = foot_y - 40.; r = 11.; rng = np.random.default_rng(seed); g = ndi.gaussian_filter(rng.standard_normal((SH, CW)), (26, 1.6)); g /= g.std()
    yy, xx = np.mgrid[0:SH, 0:CW].astype(float); d = spread * total; top = foot_y - .60 * total
    feet = [(CX + .12 * d, foot_y - .020 * total, .80), (CX - d, foot_y + .006 * total, .98), (CX + d, foot_y - .002 * total, 1.0)]; tops = [(CX + .08 * d + rng.normal() * 4, top - 6), (CX - .80 * d + rng.normal() * 6, top + rng.normal() * 10), (CX + .82 * d + rng.normal() * 6, top + rng.normal() * 10)]
    def bar(x0, y0, x1, y1, rad, tone):
        n = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n; s = (xx - x0) * ux + (yy - y0) * uy; t = -(xx - x0) * uy + (yy - y0) * ux
        a = np.clip(rad - np.abs(t) + .5, 0, 1) * np.clip(s + .5, 0, 1) * np.clip(n - s + .5, 0, 1); u = t / rad * np.sign(uy if abs(uy) > .5 else 1)
        lit = (1.05 - .30 * u ** 2 + .16 * (u if abs(uy) > .5 else -u)) * tone * (1 + .07 * g); return np.dstack([np.array([151, 126, 101]) * lit[..., None], a * 255])
    at = lambda i, k: (feet[i][0] + (tops[i][0] - feet[i][0]) * k, feet[i][1] + (tops[i][1] - feet[i][1]) * k); parts = [bar(*feet[0][:2], *tops[0], r * .92, .74)]
    for i, k in ((1, .93), (2, .93)): parts.append(bar(*at(0, k), *at(i, k), r * .72, .70))
    back = parts; front = [bar(*feet[1][:2], *tops[1], r, .98), bar(*feet[2][:2], *tops[2], r, .92), bar(*(np.array(at(1, .90)) - (r, 0)), *(np.array(at(2, .90)) + (r, 0)), r * .78, .94)]
    b = np.zeros_like(out); f = np.zeros_like(out)
    for v in back: b = over(b, v)
    for v in front: f = over(f, v)
    return b, f, [(x, y) for x, y, _ in feet]


def warp(s, ph):
    """Crown boughs bend a little differently in each tree; the stem stays straight."""
    yy, xx = np.mgrid[0:SH, 0:CW].astype(float); u = np.clip((fork_y - yy) / 500, 0, 1); dx = u * (34 * np.sin(yy / 95 + ph) + 26 * np.sin(xx / 120 + 2 * ph)); dy = u * (26 * np.sin(xx / 105 + 1.7 * ph) + 14 * np.sin(yy / 70 + ph))
    p = s.copy(); p[..., :3] *= p[..., 3:] / 255.; q = np.dstack([ndi.map_coordinates(p[..., i], [yy + dy, xx + dx], order=1) for i in range(4)]); q[..., :3] *= 255 / np.maximum(q[..., 3:], 1); return q


def contact(pts, r):
    yy, xx = np.mgrid[0:H, 0:W]; m = np.zeros((H, W))
    for x, y, k in pts: m = np.maximum(m, k * np.exp(-(((xx - x) / (r * k)) ** 2 + ((yy - y) / (r * k * .24 + .5)) ** 2)))
    return np.dstack([np.full((H, W, 3), (22., 20., 19.)), m * 165])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--tree', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    s = tree(Image.open(a.tree)); out = np.zeros((H, W, 4)); anchors = []
    for n, (i, x, y, rel, flip, haze, ph, sp) in enumerate(TREES):
        h = rel * (y - HORIZON); k = h / (foot_y - 40.); w = warp(s, ph); b, f, feet = stakes(sp, 20 + n); put = lambda v: place(v, (CX, foot_y), k, 1., (x, y), flip); m = -1 if flip else 1
        t = put(over(over(b, w), f)); t[..., :3] = t[..., :3] * (1 - haze) + np.array([150, 147, 144]) * haze
        out = over(over(out, contact([(x, y, 1.)] + [(x + m * (px - CX) * k, y + (py - foot_y) * k, .7) for px, py in feet], .032 * h)), t)
        at = lambda px, py: [round(x + m * (px - CX) * k, 1), round(y + (py - foot_y) * k, 1)]; c = put(w)
        anchors.append(dict(id=i, layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=round(h, 1), mirrored=flip, sprite_bbox_xyxy=[int(v) for v in Image.fromarray((c[..., 3] > 25).astype(np.uint8)).getbbox()],
                            first_fork_xy=at(CX, fork_y), crown_center_xy=at(CX, fork_y - 250), leader_top_xy=at(CX, 60), stake_feet_xy=[at(*v) for v in feet]))
    save(out, a.out / 'trunks_front.png'); (a.out / 'anchors.json').write_text(json.dumps(anchors)); print(json.dumps(anchors))

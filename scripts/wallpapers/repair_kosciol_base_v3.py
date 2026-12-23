#!/usr/bin/env python3
"""Zyrardow church BASE V3: bounded repair of the recovered V1 master. No generation, no photo pixels.

1. Alpha: the 1-15 sky haze goes to 0 and the 240-254 masonry goes to 255; true soft edges stay.
2. Top margin: rows above y=462 hold only the church. They are resampled vertically by K, so the
   crosses keep a clear margin; everything below stays pixel for pixel in place.
3. Painted shrubs behind the six churchyard fence panes are replaced with open wrought bars, and one
   rear yard (clipped evergreen hedge + lawn, donor: own Mszczonow BASE) closes the view under the horizon.
4. Magenta cast on the lamp ironwork and one lit sliver in the right belfry are neutralised.
Outputs foreground.png, yard.png and master.png (yard + foreground).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

H, W = 941, 1672
SEAM, TOP_SHIFT = 462, 24
# x0, x1, spike top, plinth top
PANES = [(336.8, 372.2, 809, 834.0), (388.2, 458.4, 809, 833.8), (547.6, 597.0, 806, 828.8),
         (1077.6, 1126.8, 806, 828.6), (1216.0, 1286.0, 809, 835.2), (1302.2, 1336.8, 809, 835.2)]
IRON = np.array([43, 41, 42.])
LAMPS = [(170, 528, 298, 892), (462, 672, 530, 858), (1140, 670, 1212, 858), (1372, 528, 1502, 892)]


def premul_resize(a, h):
    f = a.astype(np.float32); f[..., :3] *= f[..., 3:] / 255
    ch = [np.array(Image.fromarray(f[..., i]).resize((a.shape[1], h), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 255)
    rgb = np.stack(ch[:3], -1) * 255 / np.maximum(al, 1)[..., None]
    return np.dstack([np.clip(rgb, 0, 255), al])


def bars(x0, x1, top, bot, s=8):
    """Coverage of wrought bars with alternating spikes and two rails, supersampled."""
    w = int(np.ceil(x1) - np.floor(x0)); h = int(np.ceil(bot) - np.floor(top)) + 1; ox, oy = int(np.floor(x0)), int(np.floor(top))
    yy, xx = np.mgrid[0:h * s, 0:w * s]; yy = (yy + .5) / s + oy; xx = (xx + .5) / s + ox
    n = max(1, round((x1 - x0) / 3.4)); p = (x1 - x0) / n
    i = np.floor((xx - x0) / p); c = np.abs((xx - x0) - (i + .5) * p); t = top + np.where(i % 2, 0, 1.6)
    m = (c < .52) & (yy > t + 1.5); m |= (c < np.clip((yy - t) * .55, 0, .8)) & (yy > t) & (yy < t + 2.4)
    m |= np.abs(yy - top - 5) < .5; m |= np.abs(yy - bot + 2.4) < .5
    m |= (xx < x0 + 1.1) | (xx > x1 - 1.1)
    m &= (xx >= x0) & (xx <= x1) & (yy <= bot) & (yy >= top + (((xx < x0 + 1.1) | (xx > x1 - 1.1)) * 1.0))
    return oy, ox, m.reshape(h, s, w, s).mean((1, 3))


def yard(don):
    """Hedge and lawn strip from the Mszczonow rear yard, reduced to this distance."""
    o = np.zeros((H, W, 4)); f = don.astype(np.uint8)
    hedge = Image.fromarray(f[817:857, 215:438, :3]).resize((134, 25), Image.LANCZOS)
    lawn = Image.fromarray(f[862:875, 215:438, :3]).resize((167, 12), Image.LANCZOS)
    def run(im, n):
        a = np.array(im).astype(float); r = np.concatenate([a, a[:, ::-1]], 1); return np.concatenate([r] * n, 1)
    hr, lr = run(hedge, 7)[:, :W], run(lawn, 6)[:, :W]
    air = np.array([150, 160, 160.])
    rng = np.random.default_rng(7)
    edge = ndi.gaussian_filter1d(rng.normal(size=W), 5) * 2.2 + ndi.gaussian_filter1d(rng.normal(size=W), 1) * .7
    for x0, x1 in ((330, 612), (1062, 1344)):
        n = x1 - x0; o[801:826, x0:x1, :3] = hr[:, :n] * .84 + air * .16
        y = np.arange(801, 826)[:, None]; o[801:826, x0:x1, 3] = 255 * np.clip(y - (803.4 + edge[None, x0:x1]), 0, 1)
        o[826:838, x0:x1, :3] = lr[:, :n] * .9 + air * .1; o[826:838, x0:x1, 3] = 255
        o[824:828, x0:x1, :3] *= np.array([.86, .74, .8, .93])[:, None, None]
    return o.round().clip(0, 255).astype(np.uint8)


def build(src, don):
    a = src.astype(float)
    a[..., 3] = np.clip((a[..., 3] - 16) / (238 - 16), 0, 1) * 255
    top = premul_resize(a[:SEAM], SEAM - TOP_SHIFT); a[:SEAM] = 0; a[TOP_SHIFT:SEAM] = top
    a[..., 3][a[..., 3] < 6] = 0
    # ironwork cast
    lu = a[..., :3].mean(-1)
    for x0, y0, x1, y1 in LAMPS:
        r = a[y0:y1, x0:x1]; ex = np.clip(np.minimum(r[..., 0], r[..., 2]) - r[..., 1], 0, None) * np.clip((120 - lu[y0:y1, x0:x1]) / 30, 0, 1)
        r[..., 0] -= ex; r[..., 2] -= ex
    # sky seen through a side opening of the right belfry was painted opaque green
    r = a[262:352, 910:919]; g = (r[..., 1] > r[..., 0] * .72) & (r[..., 1] > r[..., 2] + 6) & (r[..., :3].mean(-1) > 38)
    r[g, :3] = r[g, :3].mean(-1, keepdims=True) * .2 + np.array([24, 15, 12])
    for x0, x1, t, b in PANES:
        oy, ox, m = bars(x0, x1, t, b); h, w = m.shape
        xs = np.arange(ox, ox + w); cx = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1)
        ys = np.arange(797, 797 + 45); cy = np.clip(b - ys, 0, 1)
        clear = cy[:, None] * cx[None]; clear[:, (cx < .5)] = 0; clear[:, cx >= .5] = cy[:, None]
        a[797:842, ox:ox + w, 3] *= 1 - clear
        reg = a[oy:oy + h, ox:ox + w]; ra = reg[..., 3] / 255; oa = m * .94 + ra * (1 - m * .94)
        reg[..., :3] = (IRON * (m * .94)[..., None] + reg[..., :3] * (ra * (1 - m * .94))[..., None]) / np.maximum(oa, 1e-6)[..., None]
        reg[..., 3] = oa * 255
    fg = a.round().clip(0, 255).astype(np.uint8); fg[fg[..., 3] == 0] = 0
    return fg, yard(don)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('master', 'donor', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    src = np.array(Image.open(q.master).convert('RGBA')); fg, yd = build(src, np.array(Image.open(q.donor).convert('RGBA')))
    m = Image.fromarray(yd); m.alpha_composite(Image.fromarray(fg)); m = np.array(m); m[m[..., 3] == 0] = 0
    for n, v in (('foreground', fg), ('yard', yd), ('master', m)): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True)
    al = m[..., 3]; ys = np.where(al.max(1) > 0)[0]
    print(json.dumps({'first_visible_row': int(ys[0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum()), 'rgb_changed_below_seam': int((np.abs(m[SEAM:, :, :3].astype(int) - src[SEAM:, :, :3]).max(-1) > 2)[al[SEAM:] == 255].sum())}))

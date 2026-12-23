#!/usr/bin/env python3
"""Hiellego SPRING, SUMMER, AUTUMN, WINTER: clipped ball crowns on the TRUNKS anchors, evergreen tufts in the dome planters, fallen leaves.

Leaves: photographed lime foliage (ImreKiss, "Tilia cordata, Lipa2009.jpg", Wikimedia Commons, CC BY 3.0), cut into small clumps and laid into a dense ball.
Planter tufts: the low juniper of Piotr Kozurno's photograph (Wikimedia Commons, CC BY-SA 3.0), matted as in export_skierniewice_seasons.py.
Order: BASE front (paving), trunks_front, crowns_<season>_front, ground_<season>.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_town_seasons import crown, noise, season
from export_skierniewice_seasons import CX as PX, CY as PY, JUNIPER, plant, scatter, tint
from export_hiellego_trunks import TREES, HORIZON

SEASONS = ('spring', 'summer', 'autumn', 'winter')
DOMES = [(713, 690, 8), (739.5, 692.5, 10), (773, 697.5, 15), (819, 703.5, 20), (908, 717.5, 24), (1030, 735, 30), (1182, 758, 40), (1334, 781, 48), (1628, 820, 62)]   # cap centre x, cap top y, tuft width


def ball(sp, tw, th, k, seed):
    """Dense clipped crown, tw x th native px, on a 3x canvas; k is the leaf scale. Clumps are laid from the shaded underside up."""
    n = 3; w, h = round(tw * n * 1.24), round(th * n * 1.30); rng = np.random.default_rng(seed); out = np.zeros((h, w, 4)); big = Image.fromarray(sp.round().clip(0, 255).astype(np.uint8))
    big = big.resize((round(sp.shape[1] * k * n), round(sp.shape[0] * k * n)), Image.LANCZOS); T = np.asarray(big).astype(float); a, b = tw * n / 2, th * n / 2; r = .30 * min(a * 1.15, b * 1.5); R = int(r * 1.5); yy, xx = np.mgrid[-R:R, -R:R].astype(float)
    spots = []
    for ring, m in ((0, 5), (.42, 13), (.80, 26)):
        for j in range(m): t = 2 * np.pi * (j + rng.uniform(-.3, .3)) / m; q = ring + rng.uniform(-.06, .06); spots.append((q * np.cos(t), q * np.sin(t) * (1 if np.sin(t) < 0 else .86)))
    spots += [tuple(v) for v in rng.normal(0, .36, (14, 2))]; spots.sort(key=lambda v: -v[1] - .55 * (1 - np.hypot(*v)))
    for u, v in spots:
        while 1:                                                            # lit foliage well inside the photographed crown
            sx, sy = rng.uniform(330, 760) * k * n, rng.uniform(190, 620) * k * n; c = T[int(sy) - R:int(sy) + R, int(sx) - R:int(sx) + R]
            if c.shape == (2 * R, 2 * R, 4) and c[..., 3].mean() > 240 and (c[..., :3] @ L).mean() > 62: break
        if rng.random() < .5: c = c[:, ::-1]
        lu = c[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu, 6 * k * n)) / 24.; rr = r * rng.uniform(.82, 1.12); d = rr - np.hypot(xx, yy * 1.12) + r * .20 * noise(xx.shape, r * .16, int(rng.integers(1 << 30))) + r * .17 * rel.clip(-1.4, 1.4)
        m = ss(-.6, 1.4, ndi.gaussian_filter(d, .8)) * c[..., 3] / 255.; y0, x0 = int(h / 2 + v * (b - r * .55)) - R, int(w / 2 + u * (a - r * .55)) - R
        ys, xs = slice(max(y0, 0), min(y0 + 2 * R, h)), slice(max(x0, 0), min(x0 + 2 * R, w)); q = (slice(ys.start - y0, ys.stop - y0), slice(xs.start - x0, xs.stop - x0))
        sh = np.roll(ndi.gaussian_filter(m, r * .16), int(r * .20), 0)[q]; out[ys, xs, :3] *= (1 - .42 * sh * (1 - m[q]))[..., None]     # shade cast on the clumps below
        tone = 1.10 - .30 * (v + .75) / 1.5 - .05 * u + rng.uniform(-.06, .06); g = np.dstack([(lu.mean() ** -.55 * 78 ** .55) * c[..., :3] * tone, m * 255])
        out[ys, xs] = over(out[ys, xs], g[q])
    low = ss(-.1, 1.0, (np.arange(h) - h / 2) / b)[:, None, None]; c = out[..., :3] * (1 - .24 * low); c[..., 2] = np.minimum(c[..., 2], .80 * c[..., 1])      # last sky-tinted gaps
    c[..., 0] = np.minimum(c[..., 0], 1.05 * c[..., 1]); lu = (c @ L)[..., None]
    t = 66 * (np.maximum(lu, 1) / 66) ** np.where(lu > 66, .52, .86); c = c / np.maximum(lu, 1) * t; out[..., :3] = t + (c - t) * .80; return out, n    # overcast light of BASE: no sun highlights


def down(v, n, cx, cy):
    """Premultiplied box reduction of the 3x canvas with its centre at (cx, cy)."""
    c = np.zeros((H * n, W * n, 4)); h, w = v.shape[:2]; y, x = round(cy * n - h / 2), round(cx * n - w / 2); c[y:y + h, x:x + w] = v; c[..., :3] *= c[..., 3:] / 255.
    c = c.reshape(H, n, W, n, 4).mean((1, 3)); c[..., :3] = np.where(c[..., 3:] > .2, c[..., :3] * 255 / np.maximum(c[..., 3:], .2), 0); return c


def tufts(ph, s):
    """Low spreading evergreens over the dome caps, a different stretch of the photographed plant in each."""
    c = np.asarray(ph.crop((PX, PY, PX + 1020, PY + 880))).astype(float); j = plant(c, JUNIPER, 4, 8, 5); ys, xs = np.nonzero(j[..., 3] > 60); j = j[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    j = tint(j, *dict(spring=([1.06, 1.10, .92], 1.0, 3), summer=([.96, 1.02, .92], 1.0, 0), autumn=([.98, .95, .88], .92, 0), winter=([.88, .89, .90], .80, 0))[s]); out, rng, n = np.zeros((H, W, 4)), np.random.default_rng(17), 4
    for x, y, w in DOMES:
        ln = 190; x0 = int(rng.integers(10, j.shape[1] - ln - 10)); p = j[:, x0:x0 + ln]; p = p[:, ::-1] if rng.random() < .5 else p; k = w * n / ln; hh = w * .46
        p = np.pad(p, ((4, 4), (4, 4), (0, 0))); q = p.copy(); q[..., :3] *= q[..., 3:] / 255.; sz = (round(p.shape[1] * k), round(hh * n * 1.15)); q = np.dstack([np.asarray(Image.fromarray(q[..., i].astype(np.float32)).resize(sz, Image.BICUBIC if k > 1 else Image.BOX)) for i in range(4)]).clip(0, 255)
        q[..., :3] = (q[..., :3] * 255 / np.maximum(q[..., 3:], 1)).clip(0, 255); hq, wq = q.shape[:2]; yy, xx = np.mgrid[0:hq, 0:wq]; u = (xx - wq / 2) / (wq / 2); lu = q[..., :3] @ L; rel = ((lu - ndi.gaussian_filter(lu, 5)) / 20).clip(-1.5, 1.5)
        topline = hq * (.10 + .52 * np.abs(u) ** 2.3); base = hq * (.86 + .06 * np.sin(5 * u + x) - .10 * u ** 2); e = hq * .10 * (noise((hq, wq), 2.2, int(x)) * .7 + rel)      # mound that hangs a little over the cap
        m = ss(-1.5, 2, np.minimum.reduce([yy - topline, base - yy, (1 - np.abs(u)) * wq * .5 - hq * .20]) + e); q[..., 3] *= m; q[..., :3] *= (1.08 - .34 * ss(.45, .95, yy / hq))[..., None]
        yg, xg = np.mgrid[0:H, 0:W]; o = np.exp(-(((xg - x) / (.42 * w)) ** 2 + ((yg - y - .22 * w) / (.12 * w)) ** 2)); out = over(out, np.dstack([np.full((H, W, 3), (22., 22., 20.)), 120 * o]))
        out = over(out, down(q, n, x, y + .02 * w))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--juniper', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True); sp = crown(Image.open(a.photo)); lay = {s: np.zeros((H, W, 4)) for s in SEASONS[:3]}; box = {}
    for n, (i, x, y, rel, flip, haze, ph, _) in enumerate(TREES):
        h = rel * (y - HORIZON); b, z = ball(sp, .475 * h, .345 * h, 1.12 * h / 443, 300 + n); full = down(b[:, ::-1] if flip else b, z, x, y - .815 * h)
        for s in SEASONS[:3]:
            v = season(full, s, 210 + 7 * n, (-.2, .35, -.05, .3, .0)[n]); v[..., :3] *= dict(spring=.92, summer=1.06, autumn=1.0)[s]; v[..., :3] = v[..., :3] * (1 - haze) + np.array([150, 156, 158]) * haze; lay[s] = over(lay[s], v)
        box[i] = [int(q) for q in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
    for s, v in lay.items(): save(v, a.out / f'crowns_{s}_front.png')
    rd = lambda n: np.asarray(Image.open(a.scene / n).convert('RGBA')).astype(float); arch = ndi.binary_dilation(rd('architecture.png')[..., 3] > 40, np.ones((9, 13))) | ndi.binary_dilation(np.asarray(Image.open((a.out if (a.out / 'trunks_front.png').exists() else a.scene) / 'trunks_front.png'))[..., 3] > 150, np.ones((5, 13))); ground = (rd('terrain_near.png')[..., 3] > 250) & ~arch
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); lv = [at.crop((q[1].start, q[0].start, q[1].stop, q[0].stop)) for q in ndi.find_objects(lab) if min(q[0].stop - q[0].start, q[1].stop - q[1].start) > 24]
    rng = np.random.default_rng(23); spots = []
    for _, x, y, *_r in TREES:                                              # thickest under each crown, thinning out over the paving
        d = y - HORIZON
        for _ in range(120):
            px, py = x + rng.normal() * .85 * d, y + rng.normal() * .10 * d + .02 * d; spots.append((px, py))
    for _ in range(150):                                                    # drifted to the wall foot
        px = rng.uniform(830, 1540); py = np.interp(px, [830, 1000, 1200, 1500], [692, 708, 727, 757]) + 1.5 + rng.exponential(.05) * 90; spots.append((px, py))
    sp2 = sorted([(px, py, .068 * (py - HORIZON) * rng.uniform(.7, 1.25)) for px, py in spots if 0 < px < W - 12 and HORIZON + 20 < py < H - 6 and ground[int(py), int(px)]], key=lambda v: v[1]); fallen = scatter(lv, sp2, 24, .40, .45)
    ph = Image.open(a.juniper).convert('RGB')
    for s in SEASONS:
        g = tufts(ph, s); save(over(fallen, g) if s == 'autumn' else g, a.out / f'ground_{s}.png')
    print(json.dumps(dict(crowns=box, fallen_leaves=len(sp2))))

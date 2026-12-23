#!/usr/bin/env python3
"""Seasonal crowns and ground plants registered to the TRUNKS anchors of a town scene (first scene: Grodzisk Mazowiecki).

Foliage is the matted, despilled and relit crown of one photographed lime (ImreKiss, "Tilia cordata, Lipa2009.jpg", Wikimedia Commons,
CC BY 3.0). Spring and autumn are leaf-density and colour versions of that photograph; winter trees are the bare TRUNKS layers.
The evergreen hedge is the project's own material cut from the scene master.
Order: trunks_back, crowns_back, BASE main, trunks_front, crowns_front, BASE front, ground_<season>.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, polym, save, ss

HAZE = np.array([150, 156, 158])
# tree id -> parts: centre x, top y, width, height, mirrored, bend amplitude, phase
CROWNS = {'grodzisk-mazowiecki-kosciol': {
    'lime_left_near': dict(layer='front', haze=0, tone=1.0, turn=.0, twigs=(0, 280, 334, 672), parts=[(140, 284, 352, 392, False, 26, .6)]),
    'ash_right_near': dict(layer='front', haze=0, tone=.93, turn=.35, twigs=(1430, 255, 1672, 640), parts=[
        (1636, 300, 214, 250, True, 34, 2.2), (1536, 268, 170, 190, False, 30, 4.1), (1648, 248, 150, 170, False, 34, 5.2),
        (1496, 420, 132, 116, True, 26, 1.0), (1590, 400, 190, 190, False, 36, 3.0), (1552, 535, 118, 92, True, 24, .2), (1660, 470, 170, 170, True, 30, 1.7)]),
    'lime_by_tower': dict(layer='back', haze=.12, tone=.97, turn=-.25, twigs=(200, 425, 530, 716), parts=[(364, 430, 334, 290, True, 40, 3.4)]),
    'lime_behind_presbytery': dict(layer='back', haze=.20, tone=1.0, turn=.2, twigs=(1268, 495, 1540, 730), parts=[(1405, 498, 268, 232, True, 38, 5.0)])}}


def noise(shape, sig, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sig, mode='wrap'); return n / n.std()


def crown(photo):
    """Straight-alpha lime crown, cropped to its outline. Leaves are greener than blue or much darker than the sky."""
    c = np.asarray(photo.convert('RGB')).astype(float); h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; lu = c @ L; bg = c[..., 2] - c[..., 1]
    a = np.maximum(ss(150, 88, lu), ss(-10, -28, bg) * ss(215, 175, lu)); a = np.where(lu < 60, 1, a)
    # the lower crown stands before meadow shrubs: hand outline, then a leafy uneven edge
    m = polym((h, w), [(0, 0), (w, 0), (w, 800), (840, 842), (780, 846), (738, 872), (742, 930), (734, 1000), (680, 1062), (590, 1052), (520, 1088), (440, 1056),
                       (380, 1082), (300, 1040), (236, 1052), (196, 990), (180, 930), (150, 912), (128, 926), (100, 926), (30, 880), (0, 850)])
    d = ndi.distance_transform_edt(m > .5) - ndi.distance_transform_edt(m <= .5); low = ss(860, 940, yy)
    rag = 13 * noise((h, w), 7, 3) + 7 * noise((h, w), 2.6, 4); d = np.minimum(d + low * (rag - 6), 1066 - yy + rag); a *= np.clip(d / 2 + .5, 0, 1)
    a *= 1 - ss(820, 860, yy) * ss(70, 84, lu) * ss(-14, -6, bg)              # distant hills seen through the lower boughs
    lab, _ = ndi.label(a > .3, np.ones((3, 3))); a = np.where(ndi.binary_dilation(lab == lab[600, 500], np.ones((3, 3)), 2), a, 0)
    core = (a > .97) & ((bg < -4) | (lu < 70)); wt = ndi.gaussian_filter(core * 1., 2.2); f = np.dstack([ndi.gaussian_filter(np.where(core, c[..., i], 0), 2.2) for i in range(3)]) / np.maximum(wt, 1e-3)[..., None]
    k = np.where(core, 1, 0)[..., None]; rgb = np.where(wt[..., None] > .02, c * k + f * (1 - k), [58, 74, 34])        # sky-tinted pixels take the colour of nearby leaves
    lu = rgb @ L; fl = ndi.gaussian_filter(lu * a, 60) / np.maximum(ndi.gaussian_filter(a, 60), .05); rgb = rgb * ((88 / np.maximum(fl, 30)) ** .55)[..., None]  # softer sun
    ys, xs = np.nonzero(a > .3); q = np.dstack([rgb, a * 255])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; return np.pad(q, ((60, 60), (90, 90), (0, 0)))


def put(sp, cx, top, w, h, flip, amp, ph):
    """Bent, area-averaged placement; the visible crown fills w x h."""
    p = sp[:, ::-1].copy() if flip else sp.copy(); H0, W0 = p.shape[:2]; yy, xx = np.mgrid[0:H0, 0:W0].astype(float); p[..., :3] *= p[..., 3:] / 255.
    dx = amp * np.sin(yy / 150 + ph) + .6 * amp * np.sin(xx / 110 + 2 * ph); dy = amp * np.sin(xx / 170 + 1.7 * ph) + .4 * amp * np.sin(yy / 90 + ph)
    p = np.dstack([ndi.map_coordinates(p[..., i], [yy + dy, xx + dx], order=1) for i in range(4)])
    ys, xs = np.nonzero(p[..., 3] > 60); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; k = 3; sx, sy = w / (x1 - x0), h / (y1 - y0)
    pre = max(1 / (sx * k), 1); p = np.dstack([ndi.gaussian_filter(p[..., i], .35 * (pre - 1) if pre > 1.3 else 0) for i in range(4)])
    M = (1 / sx / k, 0, x0 - (cx - w / 2) / sx, 0, 1 / sy / k, y0 - top / sy)
    q = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).transform((W * k, H * k), Image.AFFINE, M, Image.BILINEAR).resize((W, H), Image.BOX)) for i in range(4)])
    al = q[..., 3:]; q[..., :3] = np.where(al > .2, q[..., :3] * 255 / np.maximum(al, .2), 0); return q


def leaf_out(full, twigs, sp, prt, bottom, seed):
    """Leaves on the photographed twigs that reach past the crown: foliage texture at crown scale, masked by local twig density."""
    k = prt[2] / 830.; tex = sp[260:620, 390:760, :3]; tex = np.asarray(Image.fromarray(tex.clip(0, 255).astype(np.uint8)).resize((round(370 * k), round(360 * k)), Image.BOX)).astype(float)
    h, w = tex.shape[:2]; tex = np.pad(tex, ((0, 2 * H), (0, 2 * W), (0, 0)), mode='symmetric')[:H, :W]
    d = ndi.gaussian_filter(twigs, 3.2) + .030 * noise((H, W), 4.5, seed) + .035 * noise((H, W), 1.5, seed + 1); m = ss(.09, .17, d) * (ndi.gaussian_filter(twigs, 5) > .02)
    m *= ss(bottom - 9, bottom - 13, np.mgrid[0:H, 0:W][0] + 9 * noise((H, W), 8, seed + 2)); return over(np.dstack([tex, m * 255]), full)


def season(t, name, seed, turn):
    rgb, a = t[..., :3], t[..., 3] / 255.; lu = rgb @ L; f = ndi.gaussian_filter(a, 9); loc = ndi.gaussian_filter(lu * a, 9) / np.maximum(f, .02)
    rel = (lu - loc) / 26.; big, mid = noise((H, W), 17, seed), noise((H, W), 2.2, seed + 1); v = np.clip(lu / 92., .16, 1.9)
    if name == 'summer': return np.dstack([rgb * [.98, 1.0, .92] + [2, 3, 0], a * 255])
    if name == 'spring':                                                    # small fresh leaves: shaded inner mass opens and boughs show
        keep = ss(-.75, .55, rel + .55 * mid + .30 * big); col = np.array([126, 141, 66]) * (.40 + .60 * v[..., None])
        return np.dstack([col * (1 + .05 * big[..., None]), a * keep * .92 * 255])
    mix = np.clip(.5 + .20 * big + .08 * mid + .5 * turn, 0, 1)[..., None]
    pal = np.where(mix < .5, np.array([134, 128, 46]) * (1 - 2 * mix) + np.array([192, 146, 44]) * 2 * mix, np.array([192, 146, 44]) * (2 - 2 * mix) + np.array([176, 98, 38]) * (2 * mix - 1))
    keep = ss(-1.25, .15, rel + .5 * mid + .35 * big); q = pal * (.28 + .60 * v[..., None]); return np.dstack([q * .86 + (q @ L)[..., None] * .14, a * keep * 255])


def hedge(h, name):
    q = h.copy(); g = {'spring': ([1.10, 1.14, .92], 5), 'summer': ([1., 1.03, .95], 0), 'autumn': ([1.02, .97, .90], 0), 'winter': ([.90, .88, .92], 0)}[name]
    q[..., :3] = (q[..., :3] * g[0] + g[1]).clip(0, 255)
    if name == 'winter': lu = (q[..., :3] @ L)[..., None]; q[..., :3] = q[..., :3] * .78 + lu * .22
    return q


def leaves(leaf, zones, seed):
    """Fallen leaves: tiny resampled leaves of the shared atlas, flattened by perspective, dense along the wall foot."""
    rng = np.random.default_rng(seed); at = np.asarray(leaf.convert('RGBA')).astype(float); lab, n = ndi.label(at[..., 3] > 30); boxes = [b for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24]
    out = np.zeros((H, W, 4)); im = Image.new('RGBA', (W * 2, H * 2))
    for x0, x1, y0, depth, count in zones:
        for _ in range(count):
            x, u = rng.uniform(x0, x1), rng.beta(1.0, 3.2); y = y0 + depth * u; s = (4.6 + 5.0 * (y - 868) / 73.) * rng.uniform(.75, 1.25)
            b = boxes[rng.integers(len(boxes))]; sp = Image.fromarray(at[b].astype(np.uint8)).rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC)
            k = 2 * s / max(sp.size); sp = sp.resize((max(2, round(sp.width * k)), max(2, round(sp.height * k * .42))), Image.BOX)
            sh = Image.new('RGBA', sp.size, (30, 26, 24, 0)); sh.putalpha(sp.getchannel('A').point(lambda z: int(z * .40))); px = (round(2 * x), round(2 * y))
            im.alpha_composite(sh, (max(0, px[0]), min(H * 2 - 20, px[1] + 1))); im.alpha_composite(sp, (max(0, px[0]), min(H * 2 - 20, px[1])))
    p = np.asarray(im).astype(float); p[..., :3] *= p[..., 3:] / 255.; p = p.reshape(H, 2, W, 2, 4).mean((1, 3)); out[..., 3] = p[..., 3]; out[..., :3] = p[..., :3] * 255 / np.maximum(p[..., 3:], 1); return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True)
    ap.add_argument('--hedge', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args()
    o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); sp = crown(Image.open(a.photo)); lay, box = {}, {}
    Image.fromarray(sp.round().clip(0, 255).astype(np.uint8)).save(o / '_sprite.png') if a.out else None
    for n, (tid, t) in enumerate(CROWNS[a.scene.name].items()):
        full = np.zeros((H, W, 4))
        for prt in t['parts']: full = over(full, put(sp, *prt))
        x0, y0, x1, y1 = t['twigs']; tw = np.zeros((H, W)); src = np.asarray(Image.open(a.scene / f"trunks_{t['layer']}.png"))[..., 3] / 255.; tw[y0:y1, x0:x1] = src[y0:y1, x0:x1]
        full = leaf_out(full, tw, sp, t['parts'][0], y1, 90 + n)
        for s in ('spring', 'summer', 'autumn'):
            v = season(full, s, 40 + 7 * n, t['turn']); v[..., :3] = (v[..., :3] * t['tone']) * (1 - t['haze']) + HAZE * t['haze']
            lay[s, t['layer']] = over(lay.get((s, t['layer']), np.zeros((H, W, 4))), v)
        box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
    for (s, l), v in lay.items(): save(v, o / f'crowns_{s}_{l}.png')
    hd = np.asarray(Image.open(a.hedge).convert('RGBA')).astype(float); hd[..., :3] *= hd[..., 3:] / 255.   # the hedge runs on past the frame edge
    hd = np.dstack([ndi.map_coordinates(hd[..., i], np.stack(np.broadcast_arrays(np.arange(H)[:, None], (1434 + (np.arange(W) - 1434) * .955)[None])), order=1) for i in range(4)])
    hd[..., :3] = hd[..., :3] * 255 / np.maximum(hd[..., 3:], 1)
    for s in ('spring', 'summer', 'autumn', 'winter'):
        g = hedge(hd, s)
        if s == 'autumn': g = over(leaves(Image.open(a.leaves), [(0, 232, 874, 40, 210), (338, 420, 874, 24, 45), (1070, 1450, 878, 34, 150), (1400, 1672, 884, 50, 150)], 5), g)
        save(g, o / f'ground_{s}.png')
    print(json.dumps(box))

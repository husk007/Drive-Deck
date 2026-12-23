#!/usr/bin/env python3
"""Seasonal crowns, facade conifers, flower beds and lawn for Wiskitki, registered to the TRUNKS anchors (method and lime foliage: export_town_seasons.py).

Conifers and bed shrubs are plants matted for Skierniewice from Piotr Kozurno's photograph (Wikimedia Commons, CC BY-SA 3.0).
Order (preview_seasons.py): BASE back, trunks_back, crowns_back, BASE main, trunks_front, crowns_front, BASE front, ground_<season>.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_town_seasons import HAZE, crown, leaf_out, noise, put, season
from export_skierniewice_seasons import CONIFER, CX, CY, GOLD, HEDGE, JUNIPER, YEW, on, plant, scatter, shade, tint

TREES = {   # painted in the order of the trunks: far trees first
    'lime_right_far': dict(layer='back', haze=.22, tone=1.0, turn=.3, twigs=(1514, 493, 1672, 706), parts=[(1642, 498, 262, 212, True, 34, 2.6)]),
    'lime_behind_belfry': dict(layer='back', haze=.10, tone=.98, turn=-.2, twigs=(173, 422, 474, 694), parts=[(322, 428, 296, 268, True, 34, 5.0)]),
    'lime_gap_left': dict(layer='back', haze=.20, tone=.97, turn=.1, twigs=(437, 470, 684, 694), parts=[(560, 476, 238, 220, False, 38, 1.0)]),
    'lime_gap_right': dict(layer='back', haze=.14, tone=1.0, turn=-.3, twigs=(622, 371, 922, 670), parts=[(770, 378, 290, 292, True, 28, .6)]),
    'lime_right': dict(layer='back', haze=.05, tone=1.0, turn=.0, twigs=(1402, 387, 1672, 688), parts=[(1543, 392, 286, 296, False, 40, 3.4)]),
    'ash_front': dict(layer='front', haze=.0, tone=.94, turn=.4, twigs=(440, 316, 813, 668), parts=[
        (556, 566, 150, 104, True, 26, 2.0), (704, 566, 126, 92, False, 26, 3.7),
        (640, 322, 200, 200, True, 30, 2.2), (612, 534, 150, 104, True, 24, 1.2), (552, 412, 128, 150, False, 26, 4.1), (522, 424, 74, 96, True, 30, 2.9), (732, 344, 128, 170, True, 24, .9), (512, 500, 128, 104, True, 28, 1.7),
        (612, 452, 190, 150, False, 34, 5.2), (716, 470, 150, 134, False, 30, 3.0), (672, 398, 170, 160, False, 26, .3)])}


def trees(sp, tr):
    lay, box = {}, {}
    for n, (tid, t) in enumerate(TREES.items()):
        full = np.zeros((H, W, 4))
        for prt in t['parts']: full = over(full, put(sp, *prt))
        x0, y0, x1, y1 = t['twigs']; tw = np.zeros((H, W)); tw[y0:y1, x0:x1] = tr[t['layer']][y0:y1, x0:x1, 3] / 255.; own = full[..., 3:] / 255.
        if t['layer'] == 'front': tw *= 1 - np.clip(ndi.gaussian_filter(ndi.grey_dilation(ndi.grey_opening(tw, (7, 7)), (7, 7)), 1.5) * 1.5, 0, 1)      # boughs carry no leaves
        if t['layer'] == 'back': tw *= ss(34, 12, ndi.distance_transform_edt(own[..., 0] < .5))     # twigs of the neighbouring tree are not ours
        full = leaf_out(full, tw, sp, t['parts'][2 if t['layer'] == 'front' else 0], y1, 210 + n); al = full[..., 3] / 255.; loc = ndi.gaussian_filter((full[..., :3] @ L) * al, 7) / np.maximum(ndi.gaussian_filter(al, 7), .05)
        full[..., :3] *= 1 + (np.clip((74 / np.maximum(loc, 20)) ** .85, .55, 1.6)[..., None] - 1) * (1 - own)      # twig-tip leaves get the tone of the crown
        for s in ('spring', 'summer', 'autumn'):
            v = season(full, s, 110 + 7 * n, t['turn']); v[..., :3] = v[..., :3] * t['tone'] * (1 - t['haze']) + HAZE * t['haze']
            k = s, t['layer']; lay[k] = over(lay[k], v) if k in lay else v
        box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
    return lay, box


# conifers before the facade: kind, foot x, height, width, mirrored; the way to the gate (x 1060-1185) stays free
FOOT = 824
CONIFERS = [('thuja', 866, 196, 74, False), ('yew', 925, 104, 50, True), ('thuja', 982, 142, 58, True), ('thuja', 1236, 146, 60, False), ('yew', 1290, 100, 48, False), ('thuja', 1348, 188, 72, True)]
# shrubs in the beds: kind, centre x, foot y, width, height, mirrored
SHRUBS = [('juniper', 262, 866, 96, 15, False), ('gold', 330, 870, 31, 26, False), ('gold', 128, 873, 32, 27, True), ('juniper', 1176, 885, 150, 21, True), ('gold', 1012, 882, 34, 29, True), ('gold', 1330, 890, 36, 31, False)]
HEADS = {'spring': [(236, 196, 52), (240, 232, 222), (112, 74, 150)], 'summer': [(196, 38, 44), (214, 96, 120), (238, 230, 222)], 'autumn': [(206, 146, 38), (166, 72, 34), (136, 66, 96)]}


def stand(q, cx, foot, w, h, flip=False, n=3):
    """Area-averaged placement: the visible plant fills w x h and stands on (cx, foot)."""
    p = q[:, ::-1].copy() if flip else q.copy(); ys, xs = np.nonzero(p[..., 3] > 100); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; kx, ky = w / (x1 - x0), h / (y1 - y0)
    p[..., :3] *= p[..., 3:] / 255.; p = np.dstack([ndi.gaussian_filter(p[..., i], (.30 / ky / n, .30 / kx / n)) for i in range(4)]); M = (1 / kx / n, 0, x0 - (cx - w / 2) / kx, 0, 1 / ky / n, y1 - foot / ky)
    o = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).transform((W * n, H * n), Image.AFFINE, M, Image.BILINEAR).resize((W, H), Image.BOX)) for i in range(4)])
    o[..., :3] = np.where(o[..., 3:] > .2, o[..., :3] * 255 / np.maximum(o[..., 3:], .2), 0); return o


def plants(c):
    """Crop-registered sprites. The yew hid the foot of the photographed thuja: its own widest boughs, mirrored and lowered, close the skirt."""
    con = plant(c, CONIFER, 1, 30, 4); con[..., 3] *= 1 - ss(256, 262, np.arange(1020)) * ss(74, 66, np.arange(880))[:, None]
    mv = lambda q, dy: np.pad(q, ((dy, 0), (0, 0), (0, 0)))[:880]; m = np.pad(con[:, :500][:, ::-1], ((0, 0), (0, 520), (0, 0)))
    t = over(over(mv(m, 166), mv(con, 80)), con); t[640:] = 0; yew = plant(c, YEW, 2, 12, 3); yew[683:] = 0
    return dict(thuja=t, yew=yew, gold=plant(c, GOLD, 3, 12, 4), juniper=plant(c, JUNIPER, 4, 8, 5), hedge=plant(c, HEDGE, 7, 8, 5))


def conifers(sp, s):
    ev = dict(spring=([1.05, 1.08, .95], 1.0, 2), summer=([.98, 1.0, .95], .95, 0), autumn=([.98, .94, .90], .92, 0), winter=([.90, .92, .93], .92, 0))[s]; o = np.zeros((H, W, 4)); y = np.arange(H)
    for n, (k, x, h, w, flip) in enumerate(CONIFERS):
        v = tint(stand(sp[k], x, FOOT, w, h, flip), *ev); v[..., :3] *= (1.12 if k == 'yew' else 1) * (1 - .36 * ss(FOOT - h * .3, FOOT, y))[:, None, None]; v[..., 3] = np.where(v[..., 3] < 8, 0, v[..., 3])
        o = on(v, on(shade(x, FOOT, w * .62, 5, .6), o))
    return o


def bars(base, front, con):
    """DEPTH V1 keeps slivers of sunlit facade beside the railing bars; before a conifer they take its colour."""
    lu = base[..., :3] @ L; y, x = np.mgrid[0:H, 0:W]; m = ss(70, 125, lu) * (y > 766) * (y < 825) * front[..., 3] / 255. * con[..., 3] / 255.
    for x0, x1 in ((768, 808), (916, 958), (1040, 1082), (1162, 1202), (1351, 1392)): m[:, x0:x1] = 0                  # brick pillars
    return np.dstack([con[..., :3] * .92, m * 255])


def soil(base):
    """The two earth beds of BASE: warm dark brown inside the kerbs."""
    r, g, b = (base[..., i] for i in range(3)); y, x = np.mgrid[0:H, 0:W]; m = (r - b > 22) & (r < 150) & (y > 855) & (y < 915) & (((x < 470) & (y < 892)) | ((x > 830) & (x < 1450) & (y > 866)))
    m = ndi.binary_opening(ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((3, 5)), 2), np.ones((3, 3)))[9:-9, 9:-9]; lab, n = ndi.label(m); return ndi.binary_fill_holes(np.isin(lab, np.nonzero(np.bincount(lab.ravel())[1:] > 2500)[0] + 1))


def head(col, rng, k=8):
    """A bloom a few pixels wide in the picture: uneven petals, darker heart, light from above."""
    yy, xx = np.mgrid[-16:16, -16:16]; an, r = np.arctan2(yy, xx), np.hypot(xx, yy * 1.25); e = 11 + 2.6 * np.cos(5 * an + rng.uniform(0, 6)); v = (.80 + .22 * ss(6, -10, yy)) * (1 - .35 * ss(5, 1, r)) * rng.uniform(.82, 1.08)
    return Image.fromarray(np.dstack([np.clip(col[0] * v, 0, 255), np.clip(col[1] * v, 0, 255), np.clip(col[2] * v, 0, 255), 255 * ss(1, -1.5, r - e)]).astype(np.uint8))


def bed(sp, m, s, seed):
    """Low planting: leafy cushions cut from the photographed hedge, blooms on them, shrubs between; every foot stands on earth."""
    rng = np.random.default_rng(seed); n = 4; Y0 = 800; im = Image.new('RGBA', (W * n, (H - Y0) * n)); jobs = []; inner = ndi.distance_transform_edt(np.pad(m, ((0, 0), (20, 0)), mode='edge'))[:, 20:]
    ev = dict(spring=([1.10, 1.12, .95], 1.0, 4), summer=([.98, 1.02, .95], .95, 0), autumn=([1.02, .93, .85], .80, 0), winter=([.92, .90, .94], .72, 0))[s]
    sh = {k: tint(sp[k], *ev) for k in ('gold', 'juniper', 'hedge')}; cols = HEADS.get(s)
    if cols:                                                                # rows along the near edge of each bed, colour by drift
        low = H - 1 - np.argmax(m[::-1], 0); has = m.any(0); drift = noise((W,), 34, seed + 1)
        for row, (lift, step) in enumerate(((3.0, 9.), (8.5, 10.), (14., 11.))):
            for x in np.arange(2, W - 2, step) + rng.uniform(-3, 3, len(np.arange(2, W - 2, step))):
                xi = int(np.clip(x, 0, W - 1)); y = low[xi] - lift * (1.15 if x > 800 else .8) + rng.uniform(-1, 1)
                if has[xi] and m[int(y), xi] and inner[int(y), xi] > 2.2: jobs.append((y, 'cushion', x, (x > 800) * 1.0, drift[xi]))
    for k, x, y, w, h, fl in SHRUBS: jobs.append((y, k, x, (w, h, fl), 0))
    src = sh['hedge']; o = np.zeros((H, W, 4))
    def flush():
        p = np.asarray(im).astype(float); p[..., :3] *= p[..., 3:] / 255.; p = p.reshape(H - Y0, n, W, n, 4).mean((1, 3)); p[..., :3] *= 255 / np.maximum(p[..., 3:], 1); v = np.zeros((H, W, 4)); v[Y0:] = p; return v
    for y, k, x, q, dr in sorted(jobs, key=lambda j: j[0]):
        if k != 'cushion':
            o = on(flush(), o); im = Image.new('RGBA', im.size); w, h, fl = q; v = stand(sh[k], x, y + (4 if k == 'juniper' else 0), w, h, fl); v[..., 3] *= np.clip(y + .8 * noise((W,), 2, 7) - np.arange(H)[:, None] + .5, 0, 1); v[..., :3] *= (1 - .40 * ss(y - h * .45, y, np.arange(H)))[:, None, None]; o = on(v, on(shade(x, y - 1, w * (.52 if k == 'juniper' else .56), 3.6, .62), o)); continue
        w, h = rng.uniform(15, 20) * (.82 + .18 * q), rng.uniform(8.5, 11.5) * (.80 + .20 * q); px, py = rng.integers(500, 840), rng.integers(716, 770); t = src[py:py + 60, px:px + 96].copy(); yy, xx = np.mgrid[0:60, 0:96]
        d = 1 - np.hypot((xx - 48) / 46., (yy - 34) / np.where(yy < 34, 32, 25)) + .13 * noise((60, 96), 4, int(rng.integers(1 << 30))) + .07 * noise((60, 96), 1.6, int(rng.integers(1 << 30)))
        t[..., :3] *= (1.10 - .62 * ss(16, 58, yy))[..., None]; t[..., 3] = 255 * ss(0, .10, d); t = Image.fromarray(t.clip(0, 255).astype(np.uint8)).resize((round(w * n), round(h * n)), Image.BOX)
        sd = Image.new('RGBA', (round(w * n * 1.1), 5 * n)); g = np.mgrid[0:sd.height, 0:sd.width]; r = np.hypot((g[1] / sd.width - .5) * 2, (g[0] / sd.height - .5) * 2); sd = Image.fromarray(np.dstack([np.full(r.shape, z) for z in (24, 18, 14)] + [150 * ss(1, .3, r)]).astype(np.uint8))
        at = lambda i, ax, ay: im.alpha_composite(i, (max(0, min(im.width - i.width, round(ax * n - i.width / 2))), max(0, min(im.height - i.height, round((ay - Y0) * n - i.height)))))
        at(sd, x, y + 2.2); at(t, x, y)
        c = np.asarray(cols[int(np.clip(1.5 + dr * 1.1, 0, 2.99))], float)
        for _ in range(rng.integers(5, 9)):
            u, z = rng.uniform(-.42, .42), rng.uniform(.38, .98); z *= np.sqrt(max(0, 1 - (u * 1.9) ** 2)) * .35 + .65; z0 = rng.uniform(2.6, 3.8) * (.82 + .18 * q); at(head(c * rng.uniform(.88, 1.08, 3), rng).rotate(rng.uniform(0, 360), Image.BICUBIC).resize((max(3, round(z0 * n)), max(3, round(z0 * n * .85))), Image.BOX), x + u * w, y - z * h + z0 * .5)
    return on(flush(), o)


def lawn(base, s):
    """Turf behind the fence: BASE's own pixels recoloured, picked by hue so bars and coping stay as they are."""
    c = base[..., :3]; lu = (c @ L)[..., None]; r, g, b = (np.maximum(c[..., i], 1) for i in range(3)); y, x = np.mgrid[0:H, 0:W]
    m = ss(.98, 1.08, g / r) * ss(1.18, 1.45, g / b) * ss(18, 34, g - b) * (y > 798) * (y < 842) * (x > 170) * base[..., 3] / 255.; n = noise((H * 3, W), 10, 71)[::3]
    if s == 'spring': o = c * [1.10, 1.14, .98] + [4, 6, 1]
    elif s == 'summer': o = c * [.98, 1.0, .95]
    elif s == 'autumn': o = (c * .74 + lu * .26) * [1.12, 1.0, .86]
    else: t = (.40 + .22 * ss(-1.4, 1.4, n))[..., None]; o = (c * .58 + lu * .42) * [.96, .93, .94] * (1 - t) + lu / 92 * np.array([132, 118, 86]) * t
    return np.dstack([o.clip(0, 255), m * 255])


def fallen(lv, seed):
    """Leaves blown against the wall foot, on the square and the beds under the trees; benches, lamp and pillars stay clear."""
    rng = np.random.default_rng(seed); sp = []
    for x0, x1, y0, y1, n, k in [(172, 372, 842.5, 851, 44, 6.), (484, 676, 843.5, 854, 60, 6.), (708, 756, 846, 854, 14, 6.), (858, 1070, 848.5, 857, 26, 6.), (1190, 1326, 850, 860, 12, 6.), (1424, 1660, 853, 866, 52, 6.4),
                                 (60, 900, 858, 936, 95, 8.), (900, 1660, 916, 938, 30, 8.5)]:
        for _ in range(n):
            x, y = rng.uniform(x0, x1), y0 + (y1 - y0) * rng.beta(1, 1.6)
            if not (676 < x < 712 and y < 878): sp.append((x, y, k * rng.uniform(.75, 1.25)))
    return scatter(lv, sorted(sp, key=lambda v: v[1]), seed + 1, .45, .45)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--conifer', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True)
    ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / n).convert('RGBA')).astype(float)
    base, tr = rd('base_reference.png'), {k: rd(f'trunks_{k}.png') for k in ('back', 'front')}; lay, box = trees(crown(Image.open(a.photo)), tr)
    sp = plants(np.asarray(Image.open(a.conifer).convert('RGB').crop((CX, CY, CX + 1020, CY + 880))).astype(float))
    fr, con = rd('occlusion_front.png'), {}
    for s in ('spring', 'summer', 'autumn', 'winter'): v = con[s] = conifers(sp, s); lay[s, 'front'] = over(lay[s, 'front'], v) if (s, 'front') in lay else v
    for (s, l), v in lay.items(): save(v, o / f'crowns_{s}_{l}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    m = soil(base); print('soil', int(m.sum()))
    for s in ('spring', 'summer', 'autumn', 'winter'):
        g = lawn(base, s); g[..., 3] *= (1 - tr['front'][..., 3] / 255.) * (1 - lay[s, 'front'][..., 3] / 255.)      # drawn last, yet the ash and the conifers stand before the turf
        g = on(bars(base, fr, con[s]), g)
        if s == 'autumn': g = on(fallen(lv, 81), g)
        save(on(bed(sp, m, s, 91), g), o / f'ground_{s}.png')
    print(json.dumps(box))

#!/usr/bin/env python3
"""Seasonal crowns, facade shrubs and lawn for Skierniewice, registered to the TRUNKS anchors.

Tree foliage: the photographed lime crown used for Grodzisk (ImreKiss, CC BY 3.0), see export_town_seasons.py.
Shrubs at the facade: the palace's own planting, matted from Piotr Kozurno's photograph of this very place (Wikimedia Commons, CC BY-SA 3.0).
They stand in the flower beds, that is on BASE front, so they belong to ground_<season>, which is painted after BASE front.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, polym, save, ss
from export_town_seasons import HAZE, crown, leaf_out, noise, put, season

TREES = {
    'ash_behind_left_wing': dict(haze=.13, tone=.95, turn=.35, twigs=(23, 199, 395, 560), parts=[
        (196, 212, 190, 230, True, 30, 2.2), (300, 224, 150, 180, False, 30, 4.1), (130, 286, 230, 240, False, 34, 5.2), (236, 205, 110, 130, False, 24, .9), (148, 280, 130, 170, True, 18, 2.8), (244, 330, 230, 200, True, 28, 1.0)]),
    'lime_behind_link': dict(haze=.20, tone=1.0, turn=-.1, twigs=(1025, 268, 1353, 600), parts=[(1192, 272, 312, 330, True, 38, 5.0)]),
    'lime_right_far': dict(haze=.14, tone=.97, turn=.2, twigs=(1387, 232, 1672, 600), parts=[(1562, 238, 336, 360, False, 40, 3.4)]),
    'lime_left': dict(haze=.04, tone=1.0, turn=-.2, twigs=(0, 251, 198, 610), parts=[(34, 256, 322, 366, False, 28, .6)]),
    'ash_right': dict(haze=.05, tone=.92, turn=.4, twigs=(1476, 204, 1672, 610), parts=[
        (1650, 214, 180, 220, True, 32, 1.7), (1540, 224, 150, 190, False, 20, 2.4), (1572, 330, 150, 170, False, 30, 3.0), (1662, 392, 170, 200, True, 34, .2)])}
CX, CY = 2540, 1100          # photo crop origin at 3840 px width; all outlines below are in that crop
CONIFER = [(236, 12), (288, 55), (266, 90), (306, 170), (290, 215), (326, 250), (320, 290), (336, 330), (332, 370), (364, 400), (352, 440), (364, 470), (342, 520),
           (306, 555), (292, 600), (240, 645), (225, 560), (200, 455), (140, 415), (130, 350), (146, 300), (138, 250), (176, 235), (164, 140), (188, 60)]
YEW = [(72, 412), (88, 465), (110, 402), (142, 428), (200, 452), (224, 520), (240, 600), (234, 683), (54, 683), (42, 600), (50, 500), (60, 450)]
GOLD = [(395, 495), (440, 518), (472, 580), (488, 640), (482, 672), (298, 672), (298, 610), (322, 540), (350, 508)]
JUNIPER = [(470, 692), (500, 652), (560, 658), (640, 676), (760, 666), (850, 668), (900, 694), (896, 700), (470, 700)]
HEDGE = [(445, 708), (520, 698), (640, 690), (760, 692), (860, 694), (940, 696), (972, 712), (988, 745), (988, 785), (966, 803), (880, 832), (780, 853), (700, 861), (600, 852), (520, 838), (445, 818)]
EGG_L = [(94, 40), (118, 58), (136, 92), (149, 120), (147, 150), (120, 163), (80, 163), (57, 146), (55, 112), (70, 70)]
EGG_R = [(656, 36), (676, 60), (690, 100), (691, 145), (672, 165), (628, 164), (602, 140), (599, 108), (618, 66)]


def on(top, below): return over(below, top)


def plant(c, poly, seed, solid=14, rag=3.5):
    """Straight-alpha plant: hand outline, leafy ragged edge, plaster removed by tone and hue, edge colour taken from the foliage."""
    h, w = c.shape[:2]; m = polym((h, w), poly) > .5; d = ndi.distance_transform_edt(m) - ndi.distance_transform_edt(~m)
    a = np.clip((d + rag * noise((h, w), 2.2, seed)) / 1.6 + .5, 0, 1); r, g, b = (c[..., i] + 4 for i in range(3)); lu = c @ L
    leaf = np.maximum(ss(120, 84, lu), np.maximum(ss(.87, .93, g / r) * ss(.80, .66, b / r), ss(.44, .32, b / r))); leaf = ndi.gaussian_filter(leaf, .7)
    a *= np.maximum(leaf, ss(solid, solid + 14, d)); lab, n = ndi.label(a > .25); a = np.where(ndi.binary_dilation(lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]), np.ones((3, 3))), a, 0); core = (a > .95) & (leaf > .9); wt = ndi.gaussian_filter(core * 1., 3)
    f = np.dstack([ndi.gaussian_filter(np.where(core, c[..., i], 0), 3) for i in range(3)]) / np.maximum(wt, 1e-3)[..., None]
    rgb = np.where(core[..., None], c, np.where(wt[..., None] > .01, f, c)); lu = rgb @ L
    base = ndi.gaussian_filter(lu * a, 28) / np.maximum(ndi.gaussian_filter(a, 28), .05); rgb = base[..., None] ** .8 * 2.85 + (rgb - base[..., None]) * .78   # studio-soft daylight of BASE
    return np.dstack([rgb.clip(0, 255), a * 255])


def place(q, k, x0, y0, flip=False, shear=0.):
    """Area-averaged placement of a crop-registered plant; (x0, y0) is where crop (0, 0) lands (its mirror image when flipped)."""
    p = q[:, ::-1].copy() if flip else q.copy(); p[..., :3] *= p[..., 3:] / 255.; n = 3; X0 = x0 - q.shape[1] * k if flip else x0
    p = np.dstack([ndi.gaussian_filter(p[..., i], .30 / k / n) for i in range(4)]); M = (1 / k / n, 0, -X0 / k, -shear / k / n, 1 / k / n, -(y0 - shear * 1200) / k)
    o = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).transform((W * n, H * n), Image.AFFINE, M, Image.BILINEAR).resize((W, H), Image.BOX)) for i in range(4)])
    o[..., :3] = np.where(o[..., 3:] > .2, o[..., :3] * 255 / np.maximum(o[..., 3:], .2), 0); return o


def shade(cx, cy, rx, ry, s):
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - cx) / rx, (yy - cy) / ry); return np.dstack([np.full((H, W), v) for v in (24, 20, 16)] + [ss(1, .35, r) * s * 255])


def tint(q, mul, sat=1., add=0.):
    o = q.copy(); c = o[..., :3] * mul + add; g = (c @ L)[..., None]; o[..., :3] = (g + (c - g) * sat).clip(0, 255); return o


def shrubs(c, d, s):
    ev = {'spring': ([1.02, 1.05, .95], 1.0, 2), 'summer': ([.96, 1.0, .95], .95, 0), 'autumn': ([1.0, .95, .90], .92, 0), 'winter': ([.90, .88, .94], .74, 0)}[s]
    con, yew, gold, jun, eggl, eggr = (tint(plant(*z), *ev) for z in ((c, CONIFER, 1, 30, 4), (c, YEW, 2, 12, 3), (c, GOLD, 3, 12, 4), (c, JUNIPER, 4, 8, 5), (d, EGG_L, 5, 8, 2.5), (d, EGG_R, 6, 8, 2.5)))
    gold, eggl, eggr = tint(gold, 1.30), tint(eggl, 1.15), tint(eggr, 1.15); hed = plant(c, HEDGE, 7, 8, 5); h, w = c.shape[:2]
    if s == 'winter':                                                       # leafless hedge: the dry twigs photographed beside it
        src, rng = c[742:832, 190:392], np.random.default_rng(12); t = np.zeros((h, w, 3)); best = np.full((h, w), -9.)       # quilted, no mirrored tiles
        for y in range(640, 870, 34):
            for x in range(380, 1000, 52):
                y1, x1 = min(y + 84, h), min(x + 120, w); oy, ox = rng.integers(0, 90 - 84), rng.integers(0, 202 - 120); q = src[oy:oy + 84, ox:ox + 120][:, ::rng.choice([-1, 1])][:y1 - y, :x1 - x]
                yy, xx = np.mgrid[0:y1 - y, 0:x1 - x]; k = 1 - np.hypot((xx - 60) / 60, (yy - 42) / 42) + .12 * rng.standard_normal() + .10 * noise(yy.shape, 3, int(rng.integers(1 << 30)))
                hit = k > best[y:y1, x:x1]; t[y:y1, x:x1][hit] = q[hit]; best[y:y1, x:x1][hit] = k[hit]
        al = polym((h, w), [(x, y - 14 * (y < 720)) for x, y in HEDGE]) > .5; dd = ndi.distance_transform_edt(al) - ndi.distance_transform_edt(~al)
        hed = np.dstack([t * [.84, .82, .84] + 8, 255 * ss(-4, 3, dd + 4 * noise((h, w), 2, 8) + 3 * noise((h, w), .8, 10))])
    elif s == 'autumn': lu = (hed[..., :3] @ L)[..., None]; mx = ss(-1.2, 1.2, noise((h, w), 16, 9))[..., None]; hed[..., :3] = lu / 72. * (np.array([112, 92, 32]) * mx + np.array([84, 86, 34]) * (1 - mx))
    else: hed = tint(hed, [.94, 1.0, 1.0] if s == 'spring' else [.92, 1.0, 1.0], .88)
    o = shade(978, 729, 50, 7, .62); K = .41; to = lambda dy: dict(k=K, x0=985 - 150 * K, y0=722 + dy - 690 * K); Q = .47
    o = on(o, shade(1040, 730, 60, 7, .5)); o = on(place(con, .435, 1024 - 245 * .435, 723 - 643 * .435), o); o = on(place(gold, **to(13)), o); o = on(place(yew, **to(10)), o)
    x = np.arange(W); hill = np.zeros((H, W, 4)); hill[..., :3] = (24, 20, 16); kerb = np.interp(x, [1000, 1125, 1195, 1400, 1480], [733, 738.5, 742.5, 749, 751]); foot = kerb - 4; yy = np.arange(H)[:, None]
    hill[..., 3] = 150 * ss(9, 0, np.abs(yy - foot)) * ss(1046, 1075, x) * ss(1470, 1435, x); o = on(hill, o)
    r = dict(k=Q, x0=1466 - 990 * Q, y0=749 - 862 * Q, shear=.036); l = dict(k=Q, x0=1088 + 990 * Q, y0=750 - 862 * Q, flip=True, shear=.036)
    for q in (jun, hed):                                                    # the hedge stays inside the kerb of the bed
        v = over(place(q, **r), place(q, **l)); v[..., 3] *= ss(1.2, -1.2, yy - kerb + 3 + 1.1 * noise((H, W), 1.6, 41)); o = on(v, o)
    for q, cx, mid in ((eggl, 411, 102), (eggr, 598, 645)): o = on(place(q, K, cx - mid * K, 721 - 163 * K), on(shade(cx, 720, 24, 4.5, .6), o))
    return o


def lawn(base, trunks, s):
    r, g, b = (base[..., i] for i in range(3)); y = np.arange(H)[:, None]; m = (g - b > 16) & (g > r - 3) & (y > 694) & (base[..., 3] > 128)
    m = ndi.binary_opening(m, np.ones((2, 2))); lab, n = ndi.label(ndi.binary_closing(np.pad(m, 12, mode='edge'), np.ones((5, 5)), 2)[12:-12, 12:-12]); big = np.bincount(lab.ravel()); big[0] = 0
    m = np.isin(lab, np.nonzero(big > 250)[0])
    q = np.pad(m, 40, mode='edge'); q[-20:, 40:40 + np.flatnonzero(m[-1]).max()] = 1; q[-60:, 20:41] = 1; m = ndi.binary_fill_holes(q)[40:-40, 40:-40]
    m = ndi.binary_dilation(m, np.ones((3, 3)), 9, mask=m | ((g - b > 26) & (g > r - 14) & (y > 694))); m = ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((3, 3)), 2)[9:-9, 9:-9]; m = ndi.gaussian_filter(m * 1., .7) * (1 - trunks[..., 3] / 255.); c = base[..., :3]; lu = (c @ L)[..., None]
    n1 = noise((H * 3, W), 26, 21)[::3]; n2 = noise((H * 3, W), 7, 22)[::3]
    if s == 'spring': o = c * [1.0, 1.07, .92] + [3, 5, 0]
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .75 + lu * .25) * [1.04, .97, .92]; o = o * (1 - .45 * t) + lu / 96 * np.array([128, 108, 62]) * .45 * t
    else: t = (.34 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .62 + lu * .38) * [.94, .92, .95] * (1 - t) + lu / 96 * np.array([122, 110, 82]) * t
    return np.dstack([o.clip(0, 255), m * 255])


def scatter(sprites, spots, seed, flat, shadow):
    """Small sprites laid on the lawn: (x, y, size px); flattened by perspective, soft contact shadow."""
    rng = np.random.default_rng(seed); im = Image.new('RGBA', (W * 2, H * 2))
    for x, y, s in spots:
        sp = sprites[rng.integers(len(sprites))].rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC); k = 2 * s / max(sp.size); sp = sp.resize((max(2, round(sp.width * k)), max(2, round(sp.height * k * flat))), Image.BOX)
        sh = Image.new('RGBA', sp.size, (26, 28, 14, 0)); sh.putalpha(sp.getchannel('A').point(lambda z: int(z * shadow))); p = (min(max(0, round(2 * x)), 2 * W - 30), min(round(2 * y), 2 * H - 30))
        im.alpha_composite(sh, (p[0], p[1] + 1)); im.alpha_composite(sp, p)
    p = np.asarray(im).astype(float); p[..., :3] *= p[..., 3:] / 255.; p = p.reshape(H, 2, W, 2, 4).mean((1, 3)); p[..., :3] *= 255 / np.maximum(p[..., 3:], 1); return p


def spots(mask, count, seed, size, bias):
    """Positions on the lawn with perspective density; bias favours the far left, under the trees."""
    rng = np.random.default_rng(seed); out = []
    while len(out) < count:
        x, y = rng.uniform(0, W), 746 + 195 * rng.beta(1.0, 1.5)
        if mask[int(y), int(x)] > 250 and rng.uniform() < np.exp(-x / bias): out.append((x, y, size * (.38 + .62 * (y - 746) / 195) * rng.uniform(.75, 1.25)))
    return sorted(out, key=lambda z: z[1])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--palace', type=Path, required=True)
    ap.add_argument('--leaves', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / n).convert('RGBA')).astype(float); base, tr = rd('base_reference.png'), rd('trunks_back.png'); sp = crown(Image.open(a.photo)); lay, box = {}, {}
    for n, (tid, t) in enumerate(TREES.items()):
        full = np.zeros((H, W, 4))
        for prt in t['parts']: full = over(full, put(sp, *prt))
        x0, y0, x1, y1 = t['twigs']; tw = np.zeros((H, W)); tw[y0:y1, x0:x1] = tr[y0:y1, x0:x1, 3] / 255.; own = full[..., 3:] / 255.; full = leaf_out(full, tw, sp, t['parts'][0], y1, 130 + n); al = full[..., 3] / 255.; loc = ndi.gaussian_filter((full[..., :3] @ L) * al, 7) / np.maximum(ndi.gaussian_filter(al, 7), .05)
        full[..., :3] *= 1 + (np.clip((74 / np.maximum(loc, 20)) ** .85, .55, 1.6)[..., None] - 1) * (1 - own)      # twig-tip leaves get the tone of the crown
        for s in ('spring', 'summer', 'autumn'):
            v = season(full, s, 60 + 7 * n, t['turn']); v[..., :3] = v[..., :3] * t['tone'] * (1 - t['haze']) + HAZE * t['haze']; lay[s] = on(v, lay[s]) if s in lay else v
        box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
    for s, v in lay.items(): save(v, o / f'crowns_{s}_back.png')
    ph = Image.open(a.palace).convert('RGB'); c = np.asarray(ph.crop((CX, CY, CX + 1020, CY + 880))).astype(float); d = np.asarray(ph.crop((900, 1660, 1660, 1860))).astype(float)
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); lv = [at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24]
    warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in lv if warm(q) > .5]   # limes and ashes turn yellow, not red
    print(len(lv), 'leaf sprites')
    yy, xx = np.mgrid[-32:32, -32:32]; an, rr = np.arctan2(yy, xx), np.hypot(xx, yy); al = ss(1, -2, rr - 25 - 5 * np.cos(17 * an)); v = (.86 + .14 * np.cos(17 * an)) * (1 - .22 * ss(14, 0, rr))
    dand = Image.fromarray(np.dstack([232 * v, 190 * v, 38 * v, al * 255]).clip(0, 255).astype(np.uint8))
    for s in ('spring', 'summer', 'autumn', 'winter'):
        g = np.zeros((H, W, 4)) if s == 'summer' else lawn(base, tr, s); m = lawn(base, tr, 'spring')[..., 3]                 # summer lawn is BASE itself
        if s == 'spring': g = on(scatter([dand], spots(m, 170, 31, 5.0, 900), 32, .55, .5), g)
        if s == 'autumn': g = on(scatter(lv, spots(m, 620, 33, 11.5, 420), 34, .45, .45), g)
        save(on(shrubs(c, d, s), g), o / f'ground_{s}.png')
    print(json.dumps(box))

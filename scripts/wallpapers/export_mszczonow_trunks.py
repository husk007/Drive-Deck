#!/usr/bin/env python3
"""Mszczonow TRUNKS: bare trunks and boughs behind the church and one low tree before the facade, registered to BASE V3.

Large limes: matte, despill and recolour of a CC BY-SA 4.0 photo (Horst Bechtel, Wikimedia Commons), so
trunks_back.png is a CC BY-SA 4.0 adaptation. Low round tree: the project's own generated vegetation_tree_bare_01.png.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); W, H = 1672, 941
# id, foot x, foot y, height px, mirrored, haze of a farther tree, horizontal stretch, bend (amplitude, wavelength, phase, lean)
LIMES = [('lime_left_far', 222, 842, 352, True, .20, 1.06, (34, 150, .4, 30)), ('lime_right_far', 1462, 842, 402, False, .20, .94, (38, 170, 2.2, -34)),
         ('lime_left', 366, 845, 462, False, .0, .98, (26, 210, 1.3, -22)), ('lime_right', 1330, 845, 556, True, .0, .92, (30, 185, 3.6, 26))]
SMALL = dict(id='small_round_tree', foot=(1216, 861), scale=.315, trunk_cut=235)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))  # b < a gives a falling ramp


def polym(shape, pts, k=4):
    im = Image.new('L', (shape[1] * k, shape[0] * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX)) / 255.


def lime(photo):
    """Straight-alpha lime sprite. Sky is bright and smooth, bark almost black: alpha is the relative darkening of the sky."""
    c = np.asarray(photo.convert('RGB')).astype(float); lu = c @ L; h, w = lu.shape; yy, xx = np.mgrid[0:h, 0:w]
    sky = ndi.gaussian_filter(ndi.percentile_filter(lu[::4, ::4], 90, size=(15, 15)), 4)
    sky = np.asarray(Image.fromarray(sky.astype(np.float32)).resize((w, h), Image.BICUBIC))
    a = np.clip((sky - lu - 18) / (sky - 18 - 62), 0, 1)
    trunk = polym((h, w), [(476, 640), (497, 640), (499, 700), (497, 860), (496, 1000), (495, 1140), (499, 1215), (507, 1252), (438, 1252), (448, 1215), (451, 1140), (455, 1000), (458, 860), (461, 715)])
    crown = 1 - ss(800, 850, yy)                                      # houses, signs and the road start below the crown
    crown *= 1 - polym((h, w), [(742, 719), (781, 719), (781, 736), (759, 736), (768, 900), (757, 900), (747, 736), (742, 736)])  # street lamp, head and pole only
    crown *= 1 - polym((h, w), [(400, 838), (459, 838), (459, 900), (400, 900)])
    # The photo crops the outermost twigs: a slightly uneven crown outline thins them out instead of a straight cut.
    th = np.arctan2(yy - 470., (xx - 480.) * .98); r = np.hypot((xx - 480.) / 476., (yy - 470.) / np.where(yy < 470, 466., 420.))
    r = r + .034 * np.sin(5 * th + 1) + .026 * np.sin(11 * th + 2.1) + .022 * np.sin(23 * th) + .016 * np.sin(41 * th + .7)
    rim = np.minimum(np.minimum(xx, w - 1 - xx), yy) + 14 * np.sin(7 * th) + 9 * np.sin(17 * th + 1)   # never reach the photo frame
    f = np.maximum(.97 * ss(.80, 1.0, r), ss(62, 14, rim)).clip(0, .98); a = np.clip((a - f) / (1 - f), 0, 1) * (1 - ss(.92, 1., r)) * ss(8, 34, rim)   # faintest twigs end first, boughs taper last
    a = np.maximum(a * crown, trunk)
    lab, n = ndi.label(a > .10, np.ones((3, 3))); keep = ndi.binary_dilation(lab == lab[900, 476], np.ones((3, 3)), 2); a = np.where(keep, a, 0)  # drop detached twigs
    # bark: source shading lifted out of the backlight; it fades in along the stem so there is no tone step at the crown
    low = ss(560, 900, yy) * (trunk > .1); bark = lu < 75; wt = ndi.gaussian_filter(bark * 1., .8)   # sky at the outline must not tint bark
    lb = np.where(wt > .15, ndi.gaussian_filter(np.where(bark, lu, 0), .8) / np.maximum(wt, .15), 26.)
    tex = np.clip((lb - 26) * 1.3, -18, 26) * np.maximum(low, .5 * (a > .9))
    side = np.clip((xx - 476.) / 24., -1, 1) * low * -16
    rgb = (np.array([80, 70, 60]) + low[..., None] * [10, 9, 7]) * (1 + (tex + side) / 100.)[..., None]
    return np.dstack([rgb, a * 255])


def bend(s, amp, wave, phase, lean):
    """Smooth sideways displacement growing with height, zero at the foot: boughs of repeated trees stop matching."""
    h, w = s.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(float); u = np.clip((1090 - yy) / 1000, 0, 1)
    dx = u * (amp * np.sin(yy / wave + phase) + .55 * amp * np.sin(xx / (wave * .8) + 2 * phase)) + lean * u ** 1.5
    dy = u * .6 * amp * np.sin(xx / (wave * 1.15) + phase + 1)
    p = s.copy(); p[..., :3] *= p[..., 3:] / 255.; q = np.dstack([ndi.map_coordinates(p[..., i], [yy + dy, xx + dx], order=1) for i in range(4)])
    q[..., :3] *= 255 / np.maximum(q[..., 3:], 1); return q


def place(sprite, foot_src, scale, sx, foot, flip=False):
    """Premultiplied resample of the sprite onto the native canvas with its foot point at an exact position."""
    p = sprite.copy(); p[..., :3] *= p[..., 3:] / 255.
    if flip: p = p[:, ::-1]; foot_src = (p.shape[1] - foot_src[0], foot_src[1])
    kx, ky = scale * sx, scale; k = 3; out = []
    m = (1 / kx / k, 0, foot_src[0] - foot[0] / kx, 0, 1 / ky / k, foot_src[1] - foot[1] / ky)
    for i in range(4):
        im = Image.fromarray(p[..., i].astype(np.float32)).transform((W * k, H * k), Image.AFFINE, m, Image.BILINEAR)
        out.append(np.asarray(im.resize((W, H), Image.BOX)))
    q = np.dstack(out); al = q[..., 3:]; q[..., :3] = np.where(al > .2, q[..., :3] * 255 / np.maximum(al, .2), 0); return q


def over(dst, src):
    a, b = src[..., 3:] / 255., dst[..., 3:] / 255.; o = a + b * (1 - a)
    return np.dstack([(src[..., :3] * a + dst[..., :3] * b * (1 - a)) / np.maximum(o, 1e-6), o * 255])


def save(v, p):
    v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] < 3] = 0; Image.fromarray(v).save(p, optimize=True)
    b = Image.fromarray(v).getchannel('A').getbbox(); print(p.name, b)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True)
    ap.add_argument('--small', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene
    s = np.pad(lime(Image.open(a.photo)), ((90, 0), (120, 120), (0, 0))); back = np.zeros((H, W, 4)); anchors = {}
    MARKS = dict(first_fork=(478, 690), boughs_low=(484, 600), boughs_mid=(486, 505), leader_mid=(474, 380), leader_top=(494, 150), crown_center=(478, 410))
    box = lambda t: [int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()]
    for i, x, y, h, flip, haze, sx, b in LIMES:
        t = place(bend(s, *b), (593, 1334), h / 1236., sx, (x, y), flip); t[..., :3] = t[..., :3] * (1 - haze) + np.array([139, 137, 134]) * haze
        back = over(back, t); q = anchors[i] = dict(trunk_foot_xy=[x, y], sprite_bbox_xyxy=box(t), mirrored=flip)
        for m, (mx, my) in ((k, (x_ + 120, y_ + 90)) for k, (x_, y_) in MARKS.items()):                       # the same bend and placement moves the anchor points
            d = np.zeros(s.shape); d[my - 7:my + 8, mx - 7:mx + 8] = 255; d = place(bend(d, *b), (593, 1334), h / 1236., sx, (x, y), flip)[..., 3]
            cy, cx_ = ndi.center_of_mass(d); q[m + '_xy'] = [round(cx_ + .5, 1), round(cy + .5, 1)]
    save(back, o / 'trunks_back.png')
    v = np.asarray(Image.open(a.small).convert('RGBA')).astype(float); ys, xs = np.nonzero(v[..., 3] > 40); fy = ys.max() + 1; cx = xs[ys > fy - 30].mean()
    cut = SMALL['trunk_cut']; ya = 690                                 # shorten the clear stem: the crown of the real tree starts low
    v = np.vstack([v[:ya], v[ya + cut:]]); v[..., :3] = v[..., :3] * .80 + np.array([6, 4, 0])
    small = place(v, (cx, fy - cut), SMALL['scale'], 1.0, SMALL['foot']); yy = np.mgrid[0:H, 0:W][0]
    edge = SMALL['foot'][1] - 1.2 - 2.2 * ndi.gaussian_filter1d(np.random.default_rng(7).random(W), .8); small[..., 3] *= np.clip(edge - yy + 1, 0, 1)  # grass blades over the foot
    save(small, o / 'trunks_front.png')
    k = SMALL['scale']; at = lambda x, y: [round(SMALL['foot'][0] + (x - cx) * k, 1), round(SMALL['foot'][1] + (y - (fy - cut)) * k, 1)]
    anchors[SMALL['id']] = dict(trunk_foot_xy=list(SMALL['foot']), sprite_bbox_xyxy=box(small), mirrored=False, first_fork_xy=at(620, 590), crown_center_xy=at(620, 370))
    print(json.dumps(anchors))

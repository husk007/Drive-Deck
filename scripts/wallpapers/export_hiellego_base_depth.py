#!/usr/bin/env python3
"""Hiellego BASE V8 layers and DEPTH V1 from the repaired RGBA master.

terrain_far -> architecture -> terrain_near reproduces base_reference.png exactly.
Planes: back = everything behind the skybridge seen through or above it; main = both mills, skybridge and
right tower; front = pavements and road up to the bridge, railing with its plinth, bollards, racks, post box.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_hiellego_base_v8 import poly, H, W, VL, VY, xx, yy

FOOT = [(0, 877), (47, 857), (123, 823), (197, 795), (280, 762), (326, 740), (356, 726.5), (376, 717), (399, 706.5), (400, 705), (410, 704.5), (410, 698), (420, 697.5), (440, 688.5), (470, 675), (490, 668)]
PLATES = [(10, 864, 55, 881), (187, 787, 209, 796.5), (272, 756, 289, 764.5), (319, 734, 335, 742), (350, 722, 363, 728.5), (371, 712, 382, 718.5), (388, 705, 399, 710.5)]
# bollards: centre x, base y, half width, height
BOLL = [(1622, 902, 51, 88), (1334, 840, 40, 64), (1182, 806, 32, 52), (1030, 773, 24, 41), (908, 747, 19, 33), (818, 729, 16, 28), (773, 718, 13, 24), (738, 712, 11, 20), (712, 705, 9, 17)]
BOX = [(1062, 706, 1108, 757), (1316, 740, 1492, 810), (1515, 650, 1595, 790)]
ARCH_L = [(299, 672), (299, 524), (303, 515), (310, 509), (320, 503), (333, 500), (346, 500), (349, 508), (360, 503), (370, 499), (380, 500), (390, 506), (396, 513), (396, 672)]
ARCH_R = [(419.3, 698), (419.3, 525), (424, 512), (434, 503), (448, 497), (470, 494), (720, 497), (740, 499), (760, 504), (772, 511), (781, 520), (786, 530), (787.4, 545), (787, 689)]
ABOVE = [(328, 379.5), (328, 122), (344, 122), (343, 116), (327, 78), (420, 70), (430, 379.5)]


def bollard(cx, by, hw, h):
    return ((np.abs(xx - cx) <= hw) & (yy <= by) & (yy >= by - .47 * h)) | ((np.abs(xx - cx) <= hw * .78) & (yy < by - .47 * h) & (yy >= by - h))


def layers(m, roles, farm):
    vis = m[..., 3] > 0; x = np.arange(W)
    is_g = lambda a: (np.abs(roles[..., :3].astype(int) - a).max(-1) < 3)
    ground = is_g((33, 196, 226)) | is_g((255, 166, 64))
    # holes in the paving that are tree wells, not street furniture
    top = np.where(ground.any(0), ground.argmax(0), H); keep = np.zeros((H, W), bool)
    for cx, by, hw, h in BOLL:
        keep |= bollard(cx, by, hw, h)
    for x0, y0, x1, y1 in BOX:
        keep |= (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
    ground |= (xx > 600) & (yy >= 700) & (yy > top[None] + 1) & ~ground & ~keep
    foot = np.interp(x, *zip(*FOOT)); left = (xx < 490) & (yy >= foot[None])
    for x0, y0, x1, y1 in PLATES:
        dark = (m[..., :3].astype(float) @ [.299, .587, .114]) < 88
        left &= ~((xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1) & dark)
    ground = np.where(xx < 490, left, ground | ((yy >= 668) & (xx < 530))) & vis
    far = farm & (yy < 668) & vis & ~ground; arch = vis & ~ground & ~far; out = {}
    for n, k in (('terrain_far', far), ('architecture', arch), ('terrain_near', ground)):
        a = np.zeros_like(m); a[k] = m[k]; out[n] = a
    return out


def masks(m, ls):
    a = m[..., 3] / 255.; ground = ls['terrain_near'][..., 3] > 0
    hole = np.maximum.reduce([poly(ARCH_L), poly(ARCH_R), poly(ABOVE)])
    x = xx; cop = np.where(x < 409, 696.6 - .0858 * x, VY + .0685 * (VL - x)); foot = np.interp(np.arange(W), *zip(*FOOT))[None]
    rail = np.clip(yy - cop + .5, 0, 1) * (yy <= foot + 6) * (x < 402)
    pierline = np.interp(np.arange(W), [420, 790], [697.5, 689.5])[None]
    front = np.maximum(rail, ground & ((yy >= pierline) | (x < 419) | (x > 790)))
    front = np.where((ls['architecture'][..., 3] > 0) & (x > 530) & (yy > 668), 0, front)
    furn = np.zeros((H, W), bool)
    for cx, by, hw, h in BOLL:
        furn |= bollard(cx, by, hw, h)
    for x0, y0, x1, y1 in BOX:
        furn |= (x >= x0) & (x <= x1) & (yy >= y0) & (yy <= y1)
    solid = (ls['architecture'][..., 3] > 0) & furn
    lum = m[..., :3].astype(float) @ [.299, .587, .114]; line = facade_line()[None]; red = m[..., 0].astype(int) - m[..., 2]
    rack = (lum < 62) & (np.abs(red) < 26) & (((x > 1067) & (x < 1106) & (yy > 709)) | ((x > 1318) & (x < 1364) & (yy > 744)) | ((x >= 1364) & (x < 1492) & (yy > line - 2)))
    post = poly([(1521, 658), (1590, 658), (1590, 668), (1587, 672), (1586, 786), (1528, 786), (1527, 672), (1521, 668)]) > .5
    # above the foot of the facade only racks and the post box stand in front of it
    front = np.where(solid & ((yy >= line) | rack | post), 1, front)
    arch = ls['architecture'][..., 3] > 0
    front = np.where(arch & (x < 60) & (yy > foot - 2), 1, front)      # foot plate of the nearest railing post
    front = np.where(arch & (x > 530) & (x < 786) & (yy >= pierline), 1, front) * a  # small bollards this side of the bridge
    back = np.where(front > 0, 0, hole) * a
    back = np.maximum(back, np.where(ground & (front == 0), a, 0))
    main = np.where(front > 0, a - front, a * (1 - np.where(ground, 1, hole)))
    back = np.maximum(back, 0); lack = a - np.maximum.reduce([back, main, front])
    main = np.where((lack > 0) & (main >= back), a, main); lack = a - np.maximum.reduce([back, main, front]); back = np.where(lack > 0, a, back)
    return {'occlusion_back': back, 'occlusion_main': main, 'occlusion_front': front}


def facade_line():
    """Foot of the right facade; the paving starts below it."""
    return np.interp(np.arange(W), [790, 820, 910, 1010, 1110, 1205, 1290, 1365, 1480, 1590, 1671], [688, 691, 701, 712, 723, 735, 742, 750, 760, 775, 778])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for k in ('master', 'rise', 'roles', 'out'): ap.add_argument('--' + k, type=Path, required=True)
    z = ap.parse_args(); z.out.mkdir(parents=True, exist_ok=True); rd = lambda p: np.array(Image.open(p).convert('RGBA'))
    m = rd(z.master); ls = layers(m, rd(z.roles), rd(z.rise)[..., 0] > 0); im = Image.new('RGBA', (W, H))
    for n in ('terrain_far', 'architecture', 'terrain_near'): im.alpha_composite(Image.fromarray(ls[n])); Image.fromarray(ls[n]).save(z.out / f'{n}.png', optimize=True)
    Image.fromarray(m).save(z.out / 'base_reference.png', optimize=True)
    q = {n: (v * 255).round().astype(np.uint8) for n, v in masks(m, ls).items()}
    for n, v in q.items():
        o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(z.out / f'{n}.png', optimize=True)
    err = np.abs(np.maximum.reduce(list(q.values())).astype(int) - m[..., 3])
    print(json.dumps({'recompose_diff_pixels': int((np.array(im) != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(err.max()),
                      **{n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}, **{n: int((v > 0).sum()) for n, v in q.items()}}))

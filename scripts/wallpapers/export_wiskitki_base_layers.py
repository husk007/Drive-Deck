#!/usr/bin/env python3
"""Wiskitki BASE: chroma matte, despill and registered native layers from the V5 RGB master.

terrain_far -> architecture -> terrain_near reproduces base_reference.png exactly.
Hidden bleed: architecture 3 px under the paving, churchyard ground up to 4 px behind the fence bars.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import export_grodzisk_base_layers as gm

L = gm.L
# thin metal seen against the sky: crosses, street lamp, fence finials, downpipes (post caps excluded)
gm.FINE = [(905, 24, 934, 64), (1314, 52, 1343, 93), (428, 322, 459, 368), (1105, 289, 1136, 335), (676, 578, 713, 606), (676, 634, 713, 766),
           (544, 763, 575, 775), (610, 763, 641, 775), (653, 763, 738, 775), (757, 763, 771, 775), (796, 690, 805, 753), (1512, 628, 1522, 648)]
# first paving row along the house, fence wall, posts and gate, measured on the native master
CONTACT = [(0, 823), (142.9, 819.2), (143, 841.2), (167, 841.8), (342, 842.4), (367, 842.8), (480, 843.6), (575, 844.6), (599, 845), (772, 846), (922, 847.4),
           (947, 848), (1046, 848.8), (1074, 849), (1075, 846.4), (1167, 846.4), (1168, 850), (1195, 851), (1360, 852.6), (1554, 854), (1587, 854.8), (1671, 855.6)]
LAMP = [(686, 812), (702, 812), (702.6, 856), (704, 858), (707.8, 866), (707.8, 872.6), (679, 872.6), (679, 866), (682.6, 858), (684.4, 856)]
BENCH_FEET = [(379, 842, 398, 850), (465, 842, 482, 850), (757, 845, 775, 853), (842, 845, 857, 853), (1328, 852, 1336, 860), (1412, 852, 1420, 860)]


def paving_objects(rgb):
    lu = rgb.astype(float) @ L; m = gm.pmask(lu.shape, LAMP)
    for x0, y0, x1, y1 in BENCH_FEET:
        m[y0:y1, x0:x1] |= lu[y0:y1, x0:x1] < 62
    return m


def ground_far(rgb, vis):
    """Visible churchyard ground and the distant tree line in the fence bays (no bars, no masonry)."""
    h, w = vis.shape; yy, xx = np.mgrid[0:h, 0:w]; c = rgb.astype(int); R, G, B = c[..., 0], c[..., 1], c[..., 2]; lu = c @ L
    lawn = (yy >= 795) & (yy < 834) & (xx > 285) & (G > R + 8) & (G > B + 20) & (lu > 62)
    bay = ((xx >= 511) & (xx < 576)) | ((xx >= 606) & (xx < 776))
    # solid objects standing in those bays: two back posts, the lamp and the near post faces
    solid = ((xx >= 519) & (xx < 541)) | ((xx >= 641) & (xx < 651)) | ((xx >= 741) & (xx < 755)) | ((xx >= 686) & (xx < 699))
    trees = bay & ~solid & (yy >= 768) & (yy < 806) & (R < G + 14) & (lu > 48)
    path = (xx >= 1588) & (yy >= 807) & (yy < 834) & (R < G + 16) & (lu > 85)
    path |= (xx >= 1079) & (xx < 1166) & (yy >= 818) & (yy < 846) & (lu > 92)
    street = (xx >= 176) & (xx < 343) & (yy < 824) & (yy > np.interp(xx, [176, 290, 343], [819, 809, 804])) & (R < G + 14) & (lu > 50)
    return (lawn | trees | path | street) & vis


def layers(rgba, rgb):
    h, w = rgba.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; vis = rgba[..., 3] > 0
    cy = np.floor(np.interp(np.arange(w), *zip(*CONTACT))).astype(int); obj = paving_objects(rgb)
    near = (yy >= cy[None]) & ~obj & vis; far = ground_far(rgb, vis) & ~near; arch = vis & ~far & ~near
    out = {}
    for n, m in (('terrain_far', far), ('terrain_near', near), ('architecture', arch)):
        a = np.zeros_like(rgba); a[m] = rgba[m]; out[n] = a
    A = out['architecture']
    for i in range(w):
        r = cy[i]
        if A[r - 1, i, 3] == 255 and not obj[r:r + 3, i].any() and (rgba[r:r + 3, i, 3] == 255).all():
            A[r:r + 3, i] = A[r - 1, i]
    B = out['terrain_far']; solid = far & (B[..., 3] == 255); d, idx = ndi.distance_transform_edt(~solid, return_indices=True)
    hole = ~far & (d <= 4) & (A[..., 3] == 255) & (yy > 768) & (yy < cy[None])
    B[hole] = B[idx[0][hole], idx[1][hole]]
    return out, cy


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rgb = np.array(Image.open(a.master).convert('RGB')); ref = gm.matte(rgb); ls, _ = layers(ref, rgb)
    diff = int((gm.compose(ls) != ref).any(-1).sum())
    Image.fromarray(ref).save(a.out / 'base_reference.png', optimize=True)
    for n, v in ls.items():
        Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    al = ref[..., 3]; f = ref.astype(int); spill = (np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 25) & (al > 0)
    print(json.dumps({'recompose_diff_pixels': diff, 'partial_alpha': int(((al > 0) & (al < 255)).sum()), 'transparent': int((al == 0).sum()), 'magenta_excess_gt25': int(spill.sum()),
                      'layer_pixels': {n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}}))

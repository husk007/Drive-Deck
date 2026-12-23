#!/usr/bin/env python3
"""Grodzisk Mazowiecki DEPTH: coverage masks for three physical planes, registered to frozen BASE V5.

back  - town houses, distant rise and the yard seen through the gate (behind the churchyard wall)
main  - the church with porch, steps and downpipes
front - churchyard wall, brick posts, wrought gate, street lamp and the paved square
A plane mask is the visible coverage of that plane, not a material class. Back continues under the
thin gate bars. RGBA with mask in alpha; white RGB. max(back, main, front) equals the BASE alpha.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from repair_grodzisk_base_v5 import poly

L = np.array([.299, .587, .114]); H, W = 941, 1672
POST = [(1329.5, 768.5), (1350.5, 756.3), (1372.4, 768.4), (1370.4, 770), (1370.4, 777), (1370.6, 855), (1373.5, 862), (1374, 883), (1336, 883), (1336, 862), (1335, 855), (1333.6, 777), (1333, 770)]
WALLS = [
    [(0, 760), (8, 762), (24.5, 772), (20.4, 774), (20.4, 780.5), (18.3, 781), (18.3, 791), (195, 789.6), (195, 776), (193, 768), (190, 766.6), (190, 765.4), (215.5, 754), (248, 767.6), (248, 768.6), (243.5, 769.5), (243.5, 776), (242, 777), (240, 873.5), (240, 876), (0, 876)],
    [(331.6, 765.8), (331.6, 764.4), (358, 752), (389, 765.6), (389, 767), (384, 768), (384, 775), (383.4, 788.6), (424, 788.6), (424, 795), (421, 812), (419, 828), (419, 875), (334, 875), (334, 862), (336.4, 855), (336.4, 767)],
    [(1069.6, 791), (1672, 790.6), (1672, 883), (1078, 879), (1078, 868), (1069.6, 862)],
    [(x - 207.6, y + .6) for x, y in POST], POST, [(x + 209, y) for x, y in POST]]
LAMP = [(54.4, 690), (60.2, 690), (60.2, 815), (63.6, 823), (63.8, 871), (66, 878), (68, 882), (68, 889.6), (43.6, 889.6), (43.6, 882), (46, 878), (48.6, 871), (48.8, 823), (54.4, 815)]


def masks(base, near):
    a = base[..., 3] / 255.; lu = base[..., :3].astype(float) @ L; yy, xx = np.mgrid[0:H, 0:W]
    wall = np.maximum.reduce([poly((H, W), p) for p in WALLS])
    lamp = np.maximum(poly((H, W), LAMP), ((xx >= 53) & (xx <= 101) & (yy >= 526) & (yy < 600)) | ((xx >= 53) & (xx <= 62) & (yy >= 590) & (yy < 691)))
    bars = np.clip((84 - lu) / 26, 0, 1) * ((xx >= 236) & (xx <= 337) & (yy >= 771) & (yy < 874)) * ~((xx > 286) & (xx < 325))
    eave = (yy >= 782) & (yy <= 787) & (xx > 242) & (xx < 325); bars[eave] *= (((xx - 251) % 5.4 < 2.2) | (xx > 281))[eave]
    fence = np.maximum(wall, bars)
    front = np.maximum(np.maximum(fence, lamp), near[..., 3] > 0) * a
    church = ((xx >= np.where(yy < 700, 380, 390)) & (xx <= 1342)) & ~((xx < 404) & (yy >= 766)) & ~((xx <= 405) & (yy > 700))
    # presbytery outline against the houses at its right foot
    church &= ~((xx > 1330) & (yy > 738) & (xx - 1339 > (yy - 738) * .62))
    main = np.where(church, a * (1 - front / np.maximum(a, 1e-6)), 0)
    back = np.where(church, 0, a * (1 - np.where(bars > wall, 0, np.maximum(wall, np.maximum(lamp, near[..., 3] > 0)))))
    # soft shared edges: whichever plane is behind completes the BASE coverage
    lack = a - np.maximum.reduce([back, main, front])
    back = np.where(~church & (lack > 0) & (front < 1), np.maximum(back, a), back); main = np.where(church & (lack > 0), a, main)
    return {'occlusion_back': back, 'occlusion_main': main, 'occlusion_front': front}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png')); near = np.array(Image.open(a.scene / 'terrain_near.png'))
    ms = masks(base, near); q = {n: (m * 255).round().astype(np.uint8) for n, m in ms.items()}
    for n, m in q.items():
        im = np.zeros((H, W, 4), np.uint8); im[m > 0, :3] = 255; im[..., 3] = m; Image.fromarray(im).save(o / f'{n}.png', optimize=True)
    err = np.abs(np.maximum.reduce(list(q.values())).astype(int) - base[..., 3])
    print(json.dumps({'union_vs_base_alpha_max_error': int(err.max()), **{n: int((m > 0).sum()) for n, m in q.items()}}))

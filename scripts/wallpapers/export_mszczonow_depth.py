#!/usr/bin/env python3
"""Mszczonow DEPTH: coverage masks of three physical planes, registered to frozen BASE V3.

back  - outbuildings, rear hedge, churchyard ground
main  - the church
front - street fence, pillars with urns, gate, low wall, steps and street paving
Bars keep their real alpha; planes behind them continue, so max(back, main, front) equals the BASE alpha.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_grodzisk_base_v5 import poly
from export_mszczonow_base_layers import H, W, YY, XX, L

# gate pillars in front of the church: cap, neck and body outline
PIL_L = [(567.2, 740), (595, 737.6), (640, 738), (658.5, 746.5), (657, 748), (652.6, 754), (652.6, 884), (574.6, 884), (574.6, 753), (568.6, 742)]
PIL_R = [(1108.4, 741), (1107, 742.6), (1101.4, 753), (1101.4, 884), (1023.4, 884), (1023.4, 753), (1019, 748.4), (1016.8, 746), (1036, 738.6), (1080, 737.6)]


def urns(rgb):
    """white stone against the plain yellow wall"""
    m = np.zeros((H, W))
    for x0, x1 in ((578, 654), (1022, 1101)):
        z = (slice(668, 741), slice(x0, x1)); q = rgb[z].astype(float); s = np.clip((96 - (q[..., 0] - q[..., 2])) / 40, 0, 1)
        lab, n = ndi.label(s > .3); k = 1 + int(np.argmax(ndi.sum(s > .3, lab, range(1, n + 1)))); body = ndi.binary_fill_holes(lab == k)
        inner = ndi.binary_erosion(body, iterations=2); m[z] = np.where(inner, 1, s * ndi.binary_dilation(body, iterations=1))
    return m


def gate(rgb):
    c = rgb.astype(float); lu = c @ L; warm = c[..., 0] - c[..., 2]; bg = ndi.grey_closing(ndi.gaussian_filter(lu, .3), (9, 9))
    iron = np.clip((bg - lu) / np.maximum(bg - 26, 30) * 1.15 - .1, 0, 1) * np.clip((52 - warm) / 22, 0, 1)
    iron = np.maximum(iron, np.clip((62 - lu) / 26, 0, 1) * np.clip((24 - warm) / 12, 0, 1))
    m = np.where((XX >= 652) & (XX < 1024) & (YY >= 738) & (YY < 878), iron, 0)
    # before the dark door only the bars and the arched top rail count, not the panel mouldings
    arc = np.where(XX < 838, np.interp(XX + .5, [798.4, 834.6], [768.6, 763.4]), np.interp(XX + .5, [843, 878.2], [763.4, 769.4]))
    bar = np.minimum.reduce([np.abs(XX + .5 - x) for x in (799, 811, 822.8, 854.4, 866.6, 878.4)]) < 2.6
    door = (XX >= 795) & (XX < 882) & (YY < 846); m = np.where(door & ~((bar & (YY >= 750)) | (np.abs(YY + .5 - arc) < 2.6)), 0, m)
    # wide stiles are solid
    for x0, x1, y0 in ((653.4, 657.6, 764), (732.6, 738.4, 764), (834, 842.6, 748), (937.6, 943.6, 764), (1018, 1022.6, 764)):
        m = np.maximum(m, poly((H, W), [(x0, y0), (x1, y0), (x1, 877), (x0, 877)]))
    return m


def masks(base, bars):
    a = base[..., 3] / 255.; rgb = base[..., :3]
    f = np.maximum.reduce([poly((H, W), PIL_L), poly((H, W), PIL_R), urns(rgb), gate(rgb), bars[..., 3] / 255.])
    f = np.maximum(f, YY >= 878)
    # low wall and the two outer pillars, which stand against sky, hedge and outbuildings
    f = np.maximum(f, (YY >= 865) & ((XX < 576) | (XX >= 1101)))
    for l, r, bl, br in ((82, 187.5, 88.8, 180.6), (1492, 1598, 1498.8, 1590.6)):
        f = np.maximum(f, poly((H, W), [(bl, 745), (br, 745), (br, 866), (bl, 866)])); f = np.where((XX >= l - 2) & (XX < r + 2) & (YY >= 664) & (YY < 752), 1, f)
    f = np.minimum(np.where((a < 1) & (f > .5) & (bars[..., 3] == 0), 1, f), a)
    church = (YY < 851) & (XX >= np.where(YY < 803, 465, np.where(YY < 813, 477, 471))) & (XX < np.where(YY < 803, 1212, np.where(YY < 813, 1200, 1204)))
    under = (f * 255).round() < (a * 255).round()
    return {'occlusion_back': np.where(~church & under, a, 0), 'occlusion_main': np.where(church & under, a, 0), 'occlusion_front': f}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--bars', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png')); q = {k: (m * 255).round().astype(np.uint8) for k, m in masks(base, np.array(Image.open(a.bars))).items()}
    for k, m in q.items():
        im = np.zeros((H, W, 4), np.uint8); im[m > 0, :3] = 255; im[..., 3] = m; Image.fromarray(im).save(o / f'{k}.png', optimize=True)
    err = np.abs(np.maximum.reduce(list(q.values())).astype(int) - base[..., 3])
    print(json.dumps({'union_vs_base_alpha_max_error': int(err.max()), **{k: int((m > 0).sum()) for k, m in q.items()}}))

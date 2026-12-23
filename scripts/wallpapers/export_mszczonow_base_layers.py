#!/usr/bin/env python3
"""Mszczonow BASE: matte, despill and registered native layers from the V3 components.

terrain_far (rear churchyard: hedge, lawn, paved apron) -> architecture -> terrain_near (street paving).
base_reference.png is by construction the exact composite of these three files. The yard is complete behind
the bars; architecture runs 3 px under the paving.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import export_grodzisk_base_layers as gm

L = gm.L
gm.FINE = [(818, 6, 856, 40)]
H, W = 941, 1672
YY, XX = np.mgrid[0:H, 0:W]


def contact(rgb):
    """first paving row: last strongly coloured (plaster/brick) row above the bottom edge, plus one"""
    c = rgb.astype(float); sat = (c[..., 0] - c[..., 2]) > 40; y = np.array([H - 1 - int(np.argmax(sat[:H - 1, x][::-1][:60])) for x in range(W)])
    return np.clip(ndi.median_filter(y, 15), 900, 938)


def gate_ground(rgb):
    """paving seen between the gate bars (light, almost neutral), no iron and no church"""
    c = rgb.astype(float); lu = c @ L; sat = c.max(-1) - c.min(-1)
    return (XX >= 658) & (XX < 1020) & (YY >= 851) & (YY < 877) & (lu > 96) & (sat < 60)


def tidy(A):
    """key tint left inside opaque paint: pink cast on the two parapet stubs, lilac specks in the lantern"""
    o = A.astype(float); lu = (o[..., :3] @ L)[..., None]; k = np.minimum(o[..., 0], o[..., 2]) - o[..., 1]
    stub = (YY >= 498) & (YY < 516) & (((XX >= 532) & (XX < 578)) | ((XX >= 1098) & (XX < 1144)))
    ye = np.array([231, 187, 105.]); ye = ye / (ye @ L); warm = stub & (o[..., 0] - o[..., 2] > 32) & (lu[..., 0] > 110); o[warm, :3] = np.clip(lu * ye, 0, 255)[warm]
    box = stub | ((XX >= 800) & (XX < 872) & (YY >= 150) & (YY < 215)); t = box & (k > -4) & ~warm; e = np.clip(k + 4, 0, None)
    o[..., 0] -= e * t; o[..., 2] -= e * t; o[A[..., 3] == 0] = 0
    # key noise in the open sky: islands smaller than 60 px are not part of the picture
    lab, n = ndi.label(o[..., 3] > 0, np.ones((3, 3))); size = ndi.sum(o[..., 3] > 0, lab, range(1, n + 1)); o[np.isin(lab, 1 + np.nonzero(size < 60)[0])] = 0
    return o.round().clip(0, 255).astype(np.uint8)


def layers(plate, yard, bars):
    A = tidy(gm.matte(plate)); cy = contact(plate); near = (YY >= cy[None]) & (A[..., 3] > 0); g = gate_ground(plate)
    far = yard.copy(); far[g] = A[g]; idx = ndi.distance_transform_edt(~g, return_distances=False, return_indices=True)
    hid = (XX >= 658) & (XX < 1020) & (YY >= 851) & (YY < 877) & ~g; far[hid] = A[idx[0][hid], idx[1][hid]]; far[hid, 3] = 255
    arch = A.copy(); arch[near | g] = 0; tn = np.zeros_like(A); tn[near] = A[near]
    for x in range(W):
        arch[cy[x]:cy[x] + 3, x] = arch[cy[x] - 1, x]
    im = Image.fromarray(arch); im.alpha_composite(Image.fromarray(bars)); arch = np.array(im); arch[arch[..., 3] == 0] = 0
    far[far[..., 3] == 0] = 0
    return {'terrain_far': far, 'architecture': arch, 'terrain_near': tn}, A, cy


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--parts', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); rd = lambda n, m: np.array(Image.open(a.parts / f'{n}.png').convert(m))
    plate = rd('plate', 'RGB'); ls, A, cy = layers(plate, rd('yard', 'RGBA'), rd('bars', 'RGBA')); ref = gm.compose(ls); ref[ref[..., 3] == 0] = 0
    Image.fromarray(A).save(a.parts / 'plate-matte.png'); Image.fromarray(ref).save(a.out / 'base_reference.png', optimize=True)
    for n, v in ls.items(): Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    al = ref[..., 3]; f = ref.astype(int); spill = (np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 25) & (al > 0)
    k = np.array([252, 4, 250]); m = Image.new('RGBA', (W, H), (*map(int, k), 255)); m.alpha_composite(Image.fromarray(ref)); m.convert('RGB').save(a.parts / 'master.png', optimize=True)
    print(json.dumps({'partial_alpha': int(((al > 0) & (al < 255)).sum()), 'transparent': int((al == 0).sum()), 'magenta_excess_gt25': int(spill.sum()), 'contact': [int(cy.min()), int(cy.max())],
                      'layer_pixels': {n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}}))

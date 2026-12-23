#!/usr/bin/env python3
"""Mszczonow LIGHT: glazing mask of the three glazed openings, their spill on reveals and yard paving, soft glow.

The frozen BASE holds no lamp, so lamps_mask is waived and nothing is lit by an invented fixture or floodlight.
Yard paving uses an approximate metric model: fanlight = small vertical emitter, E ~ cos(e)*cos(r)/d^2.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_town_light import windows, glow, poly, ss

CFG = dict(win={'nave_left': (781, 586, 804, 612, 50, 150, 2), 'nave_right': (867, 586, 891, 612, 50, 150, 2),
                'door_fanlight': (802, 698, 874, 732, 50, 150, 2)}, panes={})
HORIZON, EYE, F, WALL_FOOT = 790., 1.42, 1400., 851.


def arch(shape, cx, cy, r, bottom):
    t = np.linspace(np.pi, 2 * np.pi, 41)
    return poly(shape, [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in t] + [(cx + r, bottom), (cx - r, bottom)])


def surfaces(base, pl, w):
    H, W = w.shape; yy, xx = np.mgrid[0:H, 0:W] + .5; sh = (H, W); back, main, front = pl['back'], pl['main'], pl['front']
    e = np.zeros(sh)
    for cx in (791., 879.):                                           # splayed yellow reveals and the ledge under each window
        g = w * (abs(xx - cx) < 14) * (yy < 613); d = ndi.distance_transform_edt(g < .5)
        z = np.maximum(arch(sh, cx, 602., 20., 612.), poly(sh, [(cx - 22, 612), (cx + 22, 612), (cx + 22, 615), (cx - 22, 615)]))
        e = np.maximum(e, .50 * np.exp(-d / 7.) * z)
    g = w * (yy > 690); d = ndi.distance_transform_edt(g < .5)       # portal intrados; jambs fade downwards
    z = arch(sh, 838.2, 732., 41.5, 845.) * (1 - poly(sh, [(803, 733), (874, 733), (874, 846), (803, 846)]))
    e = np.maximum(e, .50 * np.exp(-d / 16.) * z) * main * (1 - front)
    s = np.maximum(yy - HORIZON, 20) / EYE; s0 = (WALL_FOOT - HORIZON) / EYE; h = (WALL_FOOT - 716.) / s0
    X, dz = (xx - 838.) / s, np.maximum(F / s0 - F / s, 0); d2 = X ** 2 + dz ** 2 + h ** 2; E = dz * h / d2 ** 2
    k = np.linspace(.1, 12, 600); E = .46 * (E / (k * h / (k ** 2 + h ** 2) ** 2).max()) ** .72
    e = np.maximum(e, E * back * (1 - main) * (1 - front) * ss(WALL_FOOT - 1, WALL_FOOT + 1, yy))
    e = np.where(yy > 877, np.maximum(e, E * front * ss(877, 879, yy) * (yy < 884) * (abs(xx - 838) < 180)), e)  # top landing, same ground
    e *= (1 - w) * (base[..., 3] / 255.); e = np.where(e < .010, 0, e)
    return np.dstack([(base[..., :3] * [1.08, .90, .66] + [8, 4, 0]).clip(0, 255), e * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float)
    pl = {k: np.array(Image.open(a.scene / f'occlusion_{k}.png'))[..., 3] / 255. for k in ('back', 'main', 'front')}
    w, per = windows(base[..., :3], pl['front'], CFG); sf = surfaces(base, pl, w)
    gl = glow(w, np.zeros(w.shape), np.zeros(w.shape)); gl[..., 3] *= base[..., 3] / 255.   # window glow stays on the wall
    for n, v in dict(windows_mask=np.dstack([np.full(w.shape + (3,), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items():
        v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'window_px': per, 'surface_alpha_max': int(sf[..., 3].max()), 'glow_alpha_max': int(gl[..., 3].max())}))

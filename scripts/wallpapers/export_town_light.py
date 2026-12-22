#!/usr/bin/env python3
"""LIGHT for Wiskitki and Grodzisk: glazing mask, street lamp mask, lamp light on surfaces and soft glow.

Only sources painted in the frozen BASE are used: existing panes and one street lamp per scene; no facade floodlights.
Lamp light is a point source over an approximate metric model: ground rows give depth, vertical planes stand on their
base rows, irradiance follows cos/d^2. light_on_surfaces keeps the lit material colour with its strength in alpha.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114])
# window: id -> (x0, y0, x1, y1, darkest glass, brightest glass, max r-b)
SCENES = {
    'wiskitki-kosciol': dict(
        win={'nave_center': (1088, 478, 1160, 650, 44, 128, 12), 'nave_left': (1007, 540, 1038, 665, 44, 128, 12),
             'nave_right': (1207, 538, 1239, 663, 44, 128, 12), 'tower_left': (886, 489, 904, 553, 38, 150, 8),
             'tower_right': (1324, 491, 1341, 562, 38, 150, 8),
             'house_r3': (1615, 730, 1637, 772, 24, 140, 14)},
        panes={'house_l1': [(47, 744.5, 53, 761), (54.3, 744.5, 62, 761), (46, 765, 51.5, 795), (54.5, 765, 62, 795.5)],
               'house_l2': [(102, 746, 108, 761), (109.6, 746, 115.4, 761), (101.6, 765, 105.6, 795), (109.2, 765, 115.4, 795)],
               'house_r1': [(1538, 733, 1541.8, 744), (1543.2, 733, 1548, 744), (1538, 746.2, 1541.8, 758), (1543.2, 746.2, 1548, 758)],
               'house_r2': [(1568.8, 732.5, 1572.8, 743), (1574, 732.5, 1577.4, 743), (1568.8, 746, 1572.8, 752), (1574, 746, 1577.4, 752)]},
        lamp=dict(poly=[(680.5, 605), (708.5, 605), (703, 631.5), (686, 631.5)], lo=95, hi=140, src=(694.5, 618), foot=(693, 871),
                  post=[(676, 575), (713, 575), (713, 640), (704, 640), (704, 850), (710, 875), (677, 875), (683, 850), (683, 640), (676, 640)], up=(.25, .75)),
        horizon=773., eye=1.35, f=1400., ground=((145, 840), (1560, 854)), main_foot=817., back_foot=822., yard=.55, shade=[(0, 1), (1672, 1)], peak=.80),
    'grodzisk-mazowiecki-kosciol': dict(
        win={'oculus': (783, 435, 826, 482, 30, 118, 2), 'porch_lunette': (739, 602, 801, 636, 26, 100, 10),
             'door_fanlight': (742, 685, 815, 722, 26, 100, 10), 'presbytery': (1279, 651, 1292, 738, 26, 165, 12),
             'house_l1': (0, 730, 4, 762, 10, 130, 14), 'house_l2': (70, 734, 81, 767, 10, 130, 14), 'house_l3': (101, 737, 111, 769, 10, 130, 14),
             'house_l4': (127, 739, 133, 771, 10, 195, 12), 'house_l5': (152, 742, 157, 772, 10, 150, 14), 'house_l6': (170, 744, 176, 774, 10, 150, 14),
             'house_l7': (182, 746, 187, 774, 10, 150, 14), 'house_r': (1596, 758, 1615, 783, 10, 115, 14)}, panes={},
        lamp=dict(poly=[(72, 567), (96.5, 567), (96.5, 574), (94.5, 580), (89, 584.5), (84.5, 586), (80, 584.5), (74.5, 580), (72, 574)], lo=120, hi=165, src=(84.5, 575), foot=(56, 887),
                  post=[(50, 525), (101, 525), (101, 590), (68, 590), (62, 600), (62, 820), (70, 893), (42, 893), (51, 820), (51, 600)], up=(-.04, .14)),
        horizon=793., eye=1.9, f=1200., ground=((0, 874), (1672, 880)), main_foot=873., back_foot=856., yard=.55,
        shade=[(0, 1), (606, 1), (614, .45), (640, .7), (893, .7), (1000, 0), (1672, 0)], peak=.80,
        turned=[(894, 655), (958, 655), (958, 848), (894, 848)])}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(shape, pts, k=8):
    im = Image.new('L', (shape[1] * k, shape[0] * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX)) / 255.


def windows(c, front, cfg):
    lu = c @ L; w = c[..., 0] - c[..., 2]; m = np.zeros(lu.shape); per = {}
    for k, (x0, y0, x1, y1, lo, hi, warm) in cfg['win'].items():
        z = np.s_[y0:y1, x0:x1]
        g = ss(lo - 10, lo + 8, lu[z]) * (1 - ss(hi - 12, hi + 12, lu[z])) * (1 - ss(warm - 3, warm + 9, w[z]))
        lab, n = ndi.label(g > .45); keep = np.zeros(g.shape, bool)  # single stray pixels are sash noise, not panes
        for i in range(1, n + 1):
            if (lab == i).sum() >= 5: keep |= lab == i
        hole, n = ndi.label(~keep)                                    # pinholes inside a pane are texture; bars reach the edge
        for i in range(1, n + 1):
            if (hole == i).sum() <= 14: g = np.where(hole == i, 1, g); keep |= hole == i
        g = np.where(ndi.binary_dilation(keep), g, 0)
        if k == 'oculus': yy, xx = np.mgrid[y0:y1, x0:x1] + .5; g = g * np.clip(20.6 - np.hypot(xx - 804.8, (yy - 459.2) * .97), 0, 1)
        g = g * (1 - front[z]); m[z] = np.maximum(m[z], g); per[k] = int((g > .5).sum())
    for k, rects in cfg['panes'].items():                             # curtained panes: measured rectangles, not thresholds
        g = sum(poly(lu.shape, [(a, b), (c_, b), (c_, d), (a, d)]) for a, b, c_, d in rects) * (1 - front); m = np.maximum(m, g); per[k] = int((g > .5).sum())
    return m, per


def lamp_mask(c, cfg):
    q = cfg['lamp']; lu = c @ L; return poly(lu.shape, q['poly']) * ss(q['lo'] - 25, q['lo'] + 10, lu)


def surfaces(base, pl, lamp, win, cfg):
    H, W = lamp.shape; yy, xx = np.mgrid[0:H, 0:W] + .5; q = cfg['lamp']; yh, h, f = cfg['horizon'], cfg['eye'], cfg['f']; cx = W / 2
    sc = lambda row: (row - yh) / h                                   # pixels per metre at a ground row
    s0 = sc(q['foot'][1]); P = np.array([(q['src'][0] - cx) / s0, h - (q['src'][1] - yh) / s0, f / s0])  # x, height, depth
    def irr(X, Y, Z, n):
        d = np.stack([P[0] - X, P[1] - Y, P[2] - Z]); r = np.sqrt((d ** 2).sum(0)); el = -d[1] / r   # el>0: point above the lamp
        return np.clip(np.tensordot(n, d, 1) / r, 0, 1) / r ** 2 * (1 - ss(q['up'][0], q['up'][1], el))
    s = np.maximum(sc(yy), .5); G = irr((xx - cx) / s, 0 * s, f / s, np.array([0, 1., 0]))
    def wall(foot):
        s = sc(foot); return irr((xx - cx) / s, h - (yy - yh) / s, f / s + 0 * xx, np.array([0, 0, -1.]))
    (x0, y0), (x1, y1) = cfg['ground']; gl = y0 + (y1 - y0) * (xx - x0) / (x1 - x0)
    fr = np.where(yy > gl, G, wall(gl)); mn = np.where(yy > cfg['main_foot'] + 1, G * cfg['yard'], wall(cfg['main_foot'])) if cfg['main_foot'] < 850 else np.where(yy > gl, G, wall(cfg['main_foot']))
    mn = mn * np.interp(xx, *zip(*cfg['shade'])); bk = np.where(yy > cfg['back_foot'], G * cfg['yard'], wall(cfg['back_foot']))
    if 'turned' in cfg: mn = mn * (1 - .85 * poly((H, W), cfg['turned']))  # porch side faces away from the lamp
    b, m, r = pl['back'], pl['main'], pl['front']; e = bk * (1 - m) * (1 - r) + mn * m * (1 - r) + fr * r
    e = cfg['peak'] * (e / G.max()) ** .72
    e *= 1 - poly((H, W), q['post'])                                  # cap, arm and post are seen against their own lamp
    e *= (1 - lamp) * (1 - win) * (base[..., 3] / 255.); e = np.where(e < .010, 0, e)
    warm = (base[..., :3] * [1.08, .90, .66] + [8, 4, 0]).clip(0, 255)
    return np.dstack([warm, e * 255]), P


def glow(win, lamp, post):
    g = ndi.gaussian_filter; k = 200. / max(lamp.sum(), 1)            # same lamp energy in both scenes
    lp = k * (1.2 * g(lamp, 4) + 4 * g(lamp, 11) + 11 * g(lamp, 32)); wn = .16 * g(win, 3) + .13 * g(win, 10)
    lp *= 1 - .6 * post * (1 - lamp); a = 1 - (1 - .74 * (1 - np.exp(-lp / .74))) * (1 - wn); a = np.where(a < .006, 0, a); t = (lp / np.maximum(lp + wn, 1e-6))[..., None]
    return np.dstack([t * [255, 200, 120] + (1 - t) * [255, 208, 142], a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); cfg = SCENES[a.scene.name]
    base = np.array(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float); c = base[..., :3]
    pl = {k: np.array(Image.open(a.scene / f'occlusion_{k}.png'))[..., 3] / 255. for k in ('back', 'main', 'front')}
    w, per = windows(c, pl['front'], cfg); l = lamp_mask(c, cfg); sf, P = surfaces(base, pl, l, w, cfg)
    white = lambda m: np.dstack([np.full(m.shape + (3,), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=glow(w, l, poly(l.shape, cfg['lamp']['post']) * pl['front'])).items():
        v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'window_px': per, 'lamp_px': int((l > .5).sum()), 'lamp_xyz_m': [round(float(x), 2) for x in P], 'surface_alpha_max': int(sf[..., 3].max())}))

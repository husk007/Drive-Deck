#!/usr/bin/env python3
"""Beskidy, Babia Gora BASE V2 from the project's own master of 9 December 2026. No generation, no pixels of other people's photos.

1. Magenta sky removed: subpixel skyline and true alpha, edge colours taken from inside the mountain.
2. Massif raised (up to 1.34x in the middle, 1x at the frame edges) with a small stony top, as in the photos of Diablak listed in reference.json.
3. Vegetation belts: spruce forest, dwarf pine, then open grass and stones above the tree line. The texture of the open belt is the project's own turf from the foreground, scaled down.
4. Near ridge cut out with its grass blades (soft matte); straw gold of the turf brought down to a neutral dry tone.
Ownership: back = all mountains, main = far part of the grassy ridge, front = near part with tussocks and stones.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-beskidy-local-intake-14fcff1dde244174/master.png'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
CREST = [(0, 752), (100, 737), (200, 718), (300, 703), (400, 690), (500, 676), (600, 660), (700, 647), (800, 635), (900, 622), (1000, 609), (1100, 598), (1200, 585), (1300, 573), (1400, 562), (1500, 548), (1600, 535), (1672, 526)]


def noise(s, seed):
    v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); crest = np.interp(X[0], *zip(*CREST)).astype(np.float32)[None]
    # near ridge: warm turf against cold forest; blades above the crest by their own warmth and brightness
    warm = c[..., 0] - c[..., 2]; lu = c @ L; loc = g(ndi.median_filter(lu, (1, 41)), 6); lw = g(ndi.median_filter(warm, (1, 41)), 6); up = Y - crest; body = ss(-2, 7, g(warm, (.8, 2.5))) * ss(-11, -1, up); body = np.maximum(body, ss(9, 15, up))
    blades = np.maximum(ss(5, 20, warm - lw), ss(5, 20, lu - loc)) * ss(-24, -13, up); near = np.clip(np.maximum(body, blades), 0, 1); near[up > 15] = 1; near[near < .05] = 0
    # sky: coverage of the magenta key gives the skyline to a part of a pixel
    key = np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1]) / 255., 0, 1); key = np.clip(key / np.median(key[:300]), 0, 1); key[key > .9] = 1; top = (key * (Y < 560)).sum(0); med = ndi.median_filter(top, 9); top = np.where(np.abs(top - med) > 3, med, top); f = c.copy(); mir = np.where(Y < top[None] + 3, 2 * (top[None] + 3) - Y, Y); mir = np.where(up > 2, 2 * (crest + 2) - Y, mir); far = cv2.remap(f, X, np.maximum(mir, top[None] + 3).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # raise the massif: vertical scale around the crest line, strongest in the middle, small stony top
    x = X[0]; k = 1 + .34 * np.exp(-np.abs((x - 900) / 390.) ** 2.6); foot = crest[0] - 33; bump = 8 * np.exp(-((x - 846) / 30.) ** 4) + 4 * np.exp(-((x - 905) / 70.) ** 2)
    ntop = np.minimum(foot - (foot - top) * k - bump, foot - 4); ntop = ntop + ndi.gaussian_filter1d(np.random.default_rng(8).normal(size=W), 1.5) * 1.3 * np.exp(-((x - 850) / 60.) ** 2); sc = (foot - top) / (foot - ntop); m = cv2.remap(far, X, np.where(Y < foot[None], foot[None] - (foot[None] - Y) * sc[None], Y).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); m = m + (.5 * ss(-34, -60, up))[..., None] * (m - g(m, (1.2, .8, 0)))
    al = np.clip(Y - ntop[None] + .5, 0, 1); d = Y - ntop[None]                 # depth below the skyline
    # belts: tree line at one altitude, broken by tongues of forest and gullies
    ht = 446 - Y + .012 * (X - 850) + 11 * noise((14, 9), 11) + 5 * noise((4, 3), 12) + 13 * noise((36, 34), 13) + 2.5 * noise((1.2, 1.2), 24) - 90 * (ss(560, 440, X) + ss(1205, 1290, X)); open_ = ss(12, 34, ht) * al; pine = ss(-12, 4, ht) * al * (1 - open_)
    turf = c[640:930, 200:1500] @ L; t = cv2.resize(turf, (190, 34), interpolation=cv2.INTER_AREA); t = np.hstack([t, t[:, ::-1]]); t = np.vstack([t, t[::-1]]); t = np.tile(t, (14, 5))[:H, :W]; t2 = np.roll(t[:, ::-1], (29, 311), (0, 1)); mx = ss(-.5, .5, noise((9, 20), 14)); t = t * mx + t2 * (1 - mx); t = (t - g(t, 6)) / 9.
    ml = m @ L; form = g(ml, (7, 9)); form = (form - g(ml, 60)) * .7; wx = X + .35 * (Y - 330) * np.sign(850 - X) * np.minimum(np.abs(X - 850) / 200, 1); gul = cv2.remap(noise((30, 4), 15), wx.astype(np.float32), Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); slope = ss(700, 1100, X) * -13 + 6                # light of the master comes from the left
    hue = ss(-1, 1.6, noise((6, 16), 16))[..., None]; l_open = 98 + form + 3.6 * t + 4.5 * gul + slope; o = l_open[..., None] * (np.array([.98, 1.05, .74]) * (1 - hue) + np.array([1.08, 1.0, .74]) * hue)
    st = noise((.7, 1.2), 17); cap = np.exp(-((X - 850) / 80.) ** 2) * ss(30, 3, d); rub = noise((9, 20), 18); stones = ss(1.5, 2.4, st + .6 * rub + 1.6 * cap - .2) * open_; grit = ss(.15, .9, cap) * .7; o = o * (1 - grit[..., None]) + (108 + 11 * st + form)[..., None] * np.array([1.0, 1.0, .94]) * grit[..., None]; o = o * (1 - .7 * stones[..., None]) + (132 + 9 * noise(.8, 19))[..., None] * np.array([1.0, 1.0, .96]) * .7 * stones[..., None]
    # dwarf pine: the project's own forest at a third of its size, in ragged beds that thin out upwards
    w = f[520:640, 330:760]; w = cv2.resize(w, (172, 40), interpolation=cv2.INTER_AREA); w = np.hstack([w, w[:, ::-1]]); w = np.vstack([w, w[::-1]]); w = np.tile(w, (12, 5, 1))[:H, :W]; w = w + .6 * (w - g(w, (1.5, 1.5, 0)))
    kn = .8 * noise((1.1, 1.6), 20) + noise((3, 7), 21) + 1.2 * noise((9, 20), 23); tuft = ss(-.25, .55, kn + 2.6 * ss(74, 8, ht) - 1.75) * (1 - ss(.1, .4, cap)); pcol = (w * np.array([1.06, .98, .74]) + form[..., None] * .6 + 6)
    belt = np.maximum(open_, pine); a = o * (1 - tuft[..., None]) + pcol * tuft[..., None]; haze = .16; a = a * (1 - haze) + np.array([108, 130, 146.]) * haze; m = m * (1 - belt[..., None]) + a * belt[..., None]
    # dry neutral tone of the turf; blades above the crest keep the pixels of the master in both layers
    un = f; tone = (near * ss(-14, 0, up))[..., None]; ul = (un @ L)[..., None]; dry = ul + (un - ul) * .74; gold = ss(20, 70, warm)[..., None]; dry = dry * (1 - gold * .10) + ul * np.array([1.02, 1.01, .84]) * gold * .10; un = un * (1 - tone) + dry * tone
    rgba = lambda v, q: np.dstack([np.clip(v, 4, 244), q * 255]).round().clip(0, 255).astype(np.uint8)
    F = rgba(m, al * (Y < crest + 40)); N = rgba(un, near); F[F[..., 3] == 0] = 0; N[N[..., 3] == 0] = 0; im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    # near part: a natural line across the tussocks
    tf = np.clip(g(lu, 2) - g(lu, 14), -14, 14); line = crest + np.interp(X, [0, 600, 1100, 1672], [78, 92, 108, 128]); part = ss(-2.5, 2.5, Y + .9 * tf + 5 * noise((3, 14), 22) - line); part = np.where(Y > line + 34, 1, np.where(Y < line - 34, 0, part)); part = ndi.median_filter((part > .5) * 1., 5)
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=near, front=near * part), belts=dict(open=open_ * (1 - tuft), pine=tuft * belt, stones=np.maximum(stones, grit * .8) * open_), warm=warm, ht=ht, d=d, crest=crest, top=ntop, form=form)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))

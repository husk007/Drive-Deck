#!/usr/bin/env python3
"""Weather evidence on an accepted scene (BASE, DEPTH, seasons, LIGHT, SURFACE): far pass between the back and main planes, near pass in front.
Reads only the shared files under test; particle positions are one frozen moment, not an animation."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--weather', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--contact', type=int, required=True); ap.add_argument('--prefix', default=''); ap.add_argument('--only', nargs='*')
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); W, H = Image.open(a.scene / 'base_reference.png').size
    def rd(n):
        p = a.scene / f'{n}.png'; return np.array(Image.open(p).convert('RGBA')).astype(float) if p.exists() else np.zeros((H, W, 4))
    base = rd('base_reference'); lum = base[..., :3] @ [.299, .587, .114]; occ = {p: rd('occlusion_' + p)[..., 3:] / 255. for p in ('back', 'main', 'front')}; tex = {n: Image.open(a.weather / f'{n}.png').convert('RGBA') for n in ('fog_far', 'fog_near', 'rain_fine', 'rain_heavy', 'snow_particles', 'hail_particles')}
    sky = lambda n: Image.open(a.shared / f'{n}.png').convert('RGBA').resize((W, H), 3)
    def paint(im, v): im.alpha_composite(Image.fromarray(np.asarray(v, float).round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, t): t = np.clip((lum - t[0]) / (t[1] - t[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    def fog(n, bottom, scale, dx, gain):
        s = tex[n]; w = s.resize((round(s.width * scale), round(s.height * scale)), 1); c = Image.new('RGBA', (W, H)); y = round(bottom - .93 * w.height)
        for x in range(-(dx % w.width), W, w.width): c.paste(w, (x, y))
        v = np.asarray(c).astype(float); v[..., 3] *= gain; return v
    def rain(n, scale, dx, dy, gain):
        s = tex[n]; k = round(s.width * scale); w = np.asarray(s.resize((k, k), 1)); v = np.tile(np.roll(w, (dy, dx), (0, 1)), (H // k + 1, W // k + 1, 1))[:H, :W].astype(float); v[..., 3] *= gain; return v
    def parts(n, count, lo, hi, seed, gain, kinds):
        r = np.random.default_rng(seed); c = Image.new('RGBA', (W, H))
        for _ in range(count):
            i = int(r.choice(kinds)); d = lo + (hi - lo) * r.random() ** 2; q = tex[n].crop((i % 8 * 128, i // 8 * 128, i % 8 * 128 + 128, i // 8 * 128 + 128)); k = max(4, round(d * 128 / 72)); q = q.resize((k, k), 1)
            x, y = int(r.integers(-k, W)), int(r.integers(-k, H)); b = c.crop((x, y, x + k, y + k)); b.alpha_composite(q); c.paste(b, (x, y))
        v = np.asarray(c).astype(float); v[..., 3] *= gain; return v
    flakes, soft, balls, fall = list(range(48)), list(range(48, 64)), list(range(56)), list(range(56, 64))
    P = {'fog': (lambda: [fog('fog_far', a.contact - 40, 1.25, 300, 1.)], lambda: [fog('fog_near', a.contact + 60, .95, 900, .9)]),
         'rain-fine': (lambda: [rain('rain_fine', .7, 0, 0, .7)], lambda: [rain('rain_fine', 1, 210, 90, 1)]),
         'rain-heavy': (lambda: [rain('rain_fine', .8, 0, 0, 1), rain('rain_heavy', .55, 77, 40, .7)], lambda: [rain('rain_heavy', .8, 0, 0, .85)]),
         'snow': (lambda: [parts('snow_particles', 900, 2.5, 6, 1, .8, flakes)], lambda: [parts('snow_particles', 330, 5, 13, 2, .95, flakes), parts('snow_particles', 16, 18, 34, 3, .5, soft)]),
         'hail': (lambda: [parts('hail_particles', 420, 2.5, 5, 4, .85, balls)], lambda: [parts('hail_particles', 210, 5, 11, 5, 1, balls), parts('hail_particles', 45, 8, 15, 6, .85, fall)])}
    def frame(season, night, fx):
        k = np.array([.34, .40, .56, 1]) if night else np.array([.86, .88, .91, 1]); snow = season == 'winter'; im = sky('sky_night' if night else 'sky_day'); c = np.asarray(sky('cloud_overcast')).astype(float)
        paint(im, c * k); paint(im, np.full((H, W, 4), [150, 158, 168, 150]) * k)                 # overcast deck for every precipitation frame
        kw = np.array([.50, .56, .70, 1]) if night else np.array([.97, .98, 1, 1]); plane = lambda p: np.dstack([base[..., :3], occ[p] * 255]) * k; ls = rd('light_on_surfaces'); cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m]); far, near = P[fx]
        for v in (plane('back'), rd('trunks_back') * k, rd(f'crowns_{season}_back') * k): paint(im, v)
        for v in far(): paint(im, v * kw)
        paint(im, plane('main')); sb = rd('snow_cover_back') * k
        if snow: paint(im, sb)
        if night: paint(im, cut(ls, (1 - occ['front']) * (1 - (sb[..., 3:] / 255 if snow else 0)))); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
        if fx == 'fog': paint(im, near()[0] * kw * [1, 1, 1, .6])                                                   # near fog lies between the church and the wall
        for v in (rd('trunks_front') * k, rd(f'crowns_{season}_front') * k, plane('front')): paint(im, v)
        if night: paint(im, cut(ls, occ['front']))
        paint(im, rd(f'ground_{season}') * k)
        if snow: paint(im, rd('snow_cover_front') * k)
        if night: emit(im, rd('lamps_mask'), (255, 196, 110), (255, 236, 190), (60, 200)); paint(im, rd('light_glow'))
        for v in near() if fx != 'fog' else [near()[0] * [1, 1, 1, .6]]: paint(im, v * kw)
        return im.convert('RGB')
    for fx, s in (('fog', 'autumn'), ('rain-fine', 'spring'), ('rain-heavy', 'autumn'), ('snow', 'winter'), ('hail', 'spring')):
        for night in (0, 1):
            n = f"{a.prefix}{fx}-{'night' if night else 'day'}"
            if not a.only or n in a.only: frame(s, night, fx).save(a.out / f'{n}.png', optimize=True)

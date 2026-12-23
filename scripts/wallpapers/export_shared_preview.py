#!/usr/bin/env python3
"""shared:PREVIEW: contact sheet of all 20 shared materials on three backgrounds, native seam crops of the declared repeats, measured report."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ORDER = 'sky_dawn sky_day sky_dusk sky_night stars moon_disc moon_halo sun_disc sun_halo cloud_cumulus cloud_cirrus cloud_overcast fog_far fog_near rain_fine rain_heavy snow_particles hail_particles splash_particles leaf_particles'.split()
TILES = {'fog_far': 'x', 'fog_near': 'x', 'rain_fine': 'xy', 'rain_heavy': 'xy'}; ATLAS = {'snow_particles': (128, 128), 'hail_particles': (128, 128), 'leaf_particles': (128, 128), 'splash_particles': (160, 180)}
BG = [('jasne', (238, 240, 243)), ('ciemne', (14, 20, 36)), ('kolor', (176, 84, 62))]
font = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', n)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    CW, CH, LB = 384, 216, 26; sheet = Image.new('RGB', (2 * (3 * CW + 40), 10 * (CH + LB + 14) + 20), (92, 96, 102)); d = ImageDraw.Draw(sheet); rep = []
    for i, n in enumerate(ORDER):
        p = a.shared / f'{n}.png'; raw = p.read_bytes(); src = Image.open(p); im = src.convert('RGBA'); al = np.asarray(im)[..., 3]; gx, gy = 20 + (i % 2) * (3 * CW + 40), 14 + (i // 2) * (CH + LB + 14); d.text((gx, gy + 3), f'{n}  {im.width}x{im.height}', fill=(255, 255, 255), font=font(15)); f = min(CW / im.width, CH / im.height); t = np.asarray(im).astype(float); t[..., :3] *= t[..., 3:] / 255
        small = np.dstack([np.asarray(Image.fromarray(t[..., c].astype(np.float32)).resize((round(im.width * f), round(im.height * f)), Image.BOX if f < .6 else Image.BICUBIC)) for c in range(4)])
        for j, (_, c) in enumerate(BG):
            cell = np.full((CH, CW, 3), c, float); y0, x0 = (CH - small.shape[0]) // 2, (CW - small.shape[1]) // 2; s = np.s_[y0:y0 + small.shape[0], x0:x0 + small.shape[1]]; cell[s] = cell[s] * (1 - small[..., 3:] / 255) + small[..., :3]; sheet.paste(Image.fromarray(cell.round().clip(0, 255).astype(np.uint8)), (gx + j * CW, gy + LB))
        r = {'name': n, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'width': im.width, 'height': im.height, 'source_mode': src.mode, 'alpha_min': int(al.min()), 'alpha_max': int(al.max()), 'canvas_border_alpha_max': int(max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()))}
        if n in ATLAS:
            w, h = ATLAS[n]; b = [max(int(q[0].max()), int(q[-1].max()), int(q[:, 0].max()), int(q[:, -1].max())) for y in range(0, im.height, h) for x in range(0, im.width, w) for q in [al[y:y + h, x:x + w]]]; e = sum(int(al[y:y + h, x:x + w].max() == 0) for y in range(0, im.height, h) for x in range(0, im.width, w)); r['atlas'] = {'cell': [w, h], 'cells': len(b), 'empty_cells': e, 'cell_border_alpha_max': max(b)}
        if n in TILES:
            v = al.astype(float); r['repeat'] = {'axes': TILES[n], 'seam_mean_step': {}, 'inner_max_mean_step': {}}
            for ax in TILES[n]: k = 1 if ax == 'x' else 0; r['repeat']['seam_mean_step'][ax] = round(float(abs(np.take(v, 0, k) - np.take(v, -1, k)).mean()), 3); r['repeat']['inner_max_mean_step'][ax] = round(float(abs(np.diff(v, axis=k)).mean(1 - k).max()), 3)
            r['repeat']['result'] = 'PASS' if all(r['repeat']['seam_mean_step'][x] <= r['repeat']['inner_max_mean_step'][x] for x in TILES[n]) else 'FAIL'
        else: r['repeat'] = {'axes': None, 'result': 'NOT_DECLARED'}
        rep.append(r)
    sheet.save(a.out / 'contact_sheet.png', optimize=True)
    W, H = 760, 400; ts = Image.new('RGB', (2 * W + 60, 4 * (H + 44) + 16), (92, 96, 102)); d = ImageDraw.Draw(ts)
    for i, (n, ax) in enumerate(TILES.items()):
        t = np.asarray(Image.open(a.shared / f'{n}.png').convert('RGBA')).astype(float); two = np.roll(t, (t.shape[0] // 2 if ax == 'xy' else 0, t.shape[1] // 2), (0, 1)); y0 = (t.shape[0] - H) // 2 + (0 if ax == 'xy' else 90); c = two[y0:y0 + H, (t.shape[1] - W) // 2:][:, :W]; y = 10 + i * (H + 44)
        d.text((20, y + 4), f"{n}: styk kopii w środku kadru, osie {ax}, skala 1:1", fill=(255, 255, 255), font=font(15)); d.text((W + 40, y + 4), 'ten sam kadr, alfa wzmocniona', fill=(255, 255, 255), font=font(15)); al = c[..., 3:] / 255
        ts.paste(Image.fromarray((np.array([24, 34, 52.]) * (1 - al) + c[..., :3] * al).round().astype(np.uint8)), (20, y + 28)); g = np.clip(al[..., 0] / max(al.max(), .01) * 1.0, 0, 1) ** .6; ts.paste(Image.fromarray((g * 255).astype(np.uint8)).convert('RGB'), (W + 40, y + 28))
        for x in (20, W + 40): d.line([(x + W // 2, y + 22), (x + W // 2, y + 27)], fill=(255, 210, 60), width=2)
    ts.save(a.out / 'tile_edges.png', optimize=True); (a.out / 'measured.json').write_text(json.dumps(rep, ensure_ascii=False, indent=2))

#!/usr/bin/env python3
"""PREVIEW stage of a scene: six contract composites, alpha contact sheet of all its layers, compositions.json. Only files of the scene and shared are read."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from compose_scene import PRESETS, SCENES, Scene

NAMES = {'spring_day': 'wiosna, dzień', 'summer_day': 'lato, dzień', 'autumn_clear_night': 'jesień, pogodna noc z oddzielnym Księżycem', 'autumn_rain_wet': 'jesień, deszcz i mokra nawierzchnia', 'winter_clear_snow': 'zima bez opadu, śnieg zalegający', 'fog_depth': 'mgła w głębi i przed kościołem lub pałacem'}
LAYERS = 'terrain_far terrain_near architecture occlusion_back occlusion_main occlusion_front trunks_back trunks_front crowns_spring_back crowns_spring_front ground_spring crowns_summer_back crowns_summer_front ground_summer crowns_autumn_back crowns_autumn_front ground_autumn crowns_winter_back crowns_winter_front ground_winter windows_mask lamps_mask light_on_surfaces light_glow wetness_mask water_mask snow_cover_back snow_cover_front'.split()
BG = [(240, 242, 245), (12, 16, 28), (176, 60, 96)]


def info(p, root):
    raw = p.read_bytes(); d = {'path': str(p.relative_to(root)), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
    if p.suffix == '.png': i = Image.open(p); d.update(width=i.width, height=i.height, mode=i.mode)
    return d


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--root', type=Path, default=Path('.')); ap.add_argument('--scene', required=True); ap.add_argument('--run-id', required=True); ap.add_argument('--crop', type=int, nargs=2, default=(500, 400)); a = ap.parse_args(); root = a.root.resolve(); d = root / 'assets/wallpapers/scenes' / a.scene; sh = root / 'assets/wallpapers/shared'; out = d / 'previews'; out.mkdir(exist_ok=True); comps = []
    if a.scene.startswith('region-'): NAMES['fog_depth'] = 'mgła między planami krajobrazu'
    for n, title in NAMES.items():
        s = Scene(d, sh); s.frame(**PRESETS[n]).save(out / f'{n}.png', optimize=True); comps.append({'id': n, 'title': title, 'output': info(out / f'{n}.png', root), 'settings': PRESETS[n], 'scene_layers': [info(d / x, root) for x in sorted(s.used['scene']) if x != 'base_reference.png'], 'geometry_reference': info(d / 'base_reference.png', root), 'shared_materials': [info(sh / x, root) for x in sorted(s.used['shared'])]}); print(n, flush=True)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14); have = [n for n in LAYERS if (d / f'{n}.png').exists()]; w, h = 320, 180; rows = (len(have) + 1) // 2; sheet = Image.new('RGB', (2 * (3 * w + 30) + 30, rows * (h + 26) + 400), (92, 96, 102)); g = ImageDraw.Draw(sheet)
    for i, n in enumerate(have):
        v = np.asarray(Image.open(d / f'{n}.png').convert('RGBA')).astype(np.float32); v[..., :3] *= v[..., 3:] / 255; q = np.dstack([np.asarray(Image.fromarray(v[..., c]).resize((w, h), Image.BOX)) for c in range(4)]); x, y = 30 + i % 2 * (3 * w + 30), i // 2 * (h + 26); g.text((x, y + 5), n, fill=(255, 255, 255), font=f)
        for j, b in enumerate(BG): sheet.paste(Image.fromarray((np.array(b) * (1 - q[..., 3:] / 255) + q[..., :3]).round().clip(0, 255).astype(np.uint8)), (x + j * w, y + 24))
    y = rows * (h + 26); g.text((30, y + 6), 'złożenie lata bez nieba, skala 1:1', fill=(255, 255, 255), font=f)
    for j, b in enumerate(BG): x0, y0 = a.crop; sheet.paste(Scene(d, sh).frame('summer', sky=b).crop((x0, y0, x0 + 640, y0 + 360)), (30 + j * 650, y + 28))
    sheet.save(out / 'alpha_contact_sheet.png', optimize=True)
    (out / 'compositions.json').write_text(json.dumps({'schema_version': 1, 'scene_id': a.scene, 'stage': 'PREVIEW', 'version': a.scene.split('-')[0] + '-preview-v1', 'run_id': a.run_id, 'canvas': {'width': 1672, 'height': 941}, 'compositions': comps, 'alpha_contact_sheet': info(out / 'alpha_contact_sheet.png', root) | {'backgrounds_rgb': BG, 'layers': have, 'native_crop_xy': list(a.crop)},
        'absent_layers': [n for n in LAYERS if n not in have], 'absent_layers_note': 'Warstwy z udokumentowanym wyłączeniem w metadanych etapu.', 'compositor_settings': {'sun_and_moon': {k: SCENES[a.scene][k] for k in ('sun', 'moon')}, 'halos': 'tryb screen', 'night_multiplier': [.34, .40, .56], 'overcast_multiplier': [.86, .88, .91], 'overcast_sky': 'jednolity szary podkład pod półprzezroczystą cloud_overcast, tekstura większa od kadru', 'wet_reflection': 'odbicie liczone w kompozytorze, tylko w klasie bruku', 'splashes': 'tylko na mokrym bruku'},
        'note': 'Płaskie złożenia kontrolne jednej nieruchomej chwili. Nie zastępują warstw i nie dowodzą działania animacji ani renderera.', 'license': 'CC BY-SA 4.0; autorzy zdjęć źródłowych w ' + ('season_*.json, vegetation_anchors.json i ' if (d / 'vegetation_anchors.json').exists() else '') + 'metadanych shared', 'scripts': [info(root / 'scripts/wallpapers' / n, root) for n in ('compose_scene.py', 'export_scene_preview.py')]}, ensure_ascii=False, indent=2) + '\n')

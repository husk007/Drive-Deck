#!/usr/bin/env python3
"""Create fixture-only native QA from the recovered weather and real Hiellego layers."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageOps, ImageDraw
from audit_assets import check_file
from optimize_png_idat import optimize
from verify_base_layers import compose_verified_base, LAYERS
from validate_native_preview_receipt import validate_native_receipt

PREFIX = 'assets/wallpapers/candidates/recovered-qa-2026-11-27/'
OUT = 'assets/wallpapers/candidates/recovered-weather-hiellego-qa/previews'
EFFECTS = {'fog_far': 'fog/fog_far-fixture.png', 'fog_near': 'fog/fog_near-fixture.png',
           'rain_fine': 'rain/rain-fine-fixture.png', 'rain_heavy': 'rain/rain-heavy-fixture.png'}
EXPECTED = set(EFFECTS.values()) | {'rain/master.png', 'fog/master.png', 'church/master-v1.png', 'church/master-v2.png'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def parse_sums(raw):
    items = {}
    for line in raw.splitlines():
        h, p = line.split('  ', 1)
        if len(h) != 64 or any(c not in '0123456789abcdef' for c in h) or p not in EXPECTED or p in items:
            raise ValueError('Invalid or duplicate recovered manifest entry: ' + p)
        items[p] = h
    if set(items) != EXPECTED:
        raise ValueError('Recovered manifest must contain exactly eight expected paths')
    return items


def checked(root, record, rgb_master=False):
    p = record['path']
    result = check_file(root, p, record, None, False)
    errors = result['errors']
    if rgb_master and result.get('observed', {}).get('decoded_mode') == 'RGB':
        errors = [e for e in errors if e['code'] != 'MISSING_REAL_ALPHA']
    if errors:
        raise ValueError(f'{p}: {errors}')
    with Image.open(root / p) as im:
        pic = im.convert('RGBA')
    return pic, {'path': p, **result['observed'], 'rgb_source_master_alpha_exception': rgb_master}


def composite(sky, layers, effect=None, behind=False):
    if len(layers) != 3 or any(im.mode != 'RGBA' or im.size != sky.size for im in layers):
        raise ValueError('Registered three-layer RGBA BASE required')
    if effect is not None and (effect.size != sky.size or effect.mode != 'RGBA'):
        raise ValueError('Weather must match native canvas without resampling')
    out = sky.copy()
    out.alpha_composite(layers[0])
    if effect is not None and behind:
        out.alpha_composite(effect)
    for layer in layers[1:]:
        out.alpha_composite(layer)
    if effect is not None and not behind:
        out.alpha_composite(effect)
    return out


def run(root):
    state = json.loads((root / 'docs/wallpapers/BACKLOG.json').read_bytes())
    tasks = {t['id']: t for t in state['tasks']}
    if len(tasks) != len(state['tasks']):
        raise ValueError('Duplicate task IDs')
    candidate = json.loads((root / 'docs/wallpapers/CANDIDATES.json').read_bytes())
    entries = [x for x in candidate['technical_fixtures'] if x.get('id') == 'wallpapers-20261126T2356Z-recovered-native-reacceptance']
    if len(entries) != 1:
        raise ValueError('Recovered source registration missing or ambiguous')
    records = {x['path']: x for x in entries[0]['artifacts'] if x['path'].startswith(PREFIX)}
    sums = parse_sums((root / PREFIX / 'SHA256SUMS.txt').read_text())
    images, sources = {}, []
    for rel, h in sums.items():
        rec = records[PREFIX + rel]
        if rec['sha256'] != h or not rec.get('candidate') or rec.get('production_ready') is not False:
            raise ValueError('Recovered candidate provenance conflict: ' + rel)
        im, info = checked(root, rec, rel in {'rain/master.png', 'fog/master.png'})
        sources.append(info)
        if rel in EFFECTS.values():
            images[rel] = im
    base, base_info = compose_verified_base(root, 'zyrardow-hiellego')
    layer_records = {a['path']: a for a in tasks['zyrardow-hiellego:BASE']['artifacts']}
    layers = []
    for name in LAYERS:
        p = 'assets/wallpapers/scenes/zyrardow-hiellego/' + name
        im, info = checked(root, layer_records[p])
        layers.append(im)
        sources.append(info)
    out = root / OUT
    out.mkdir(parents=True, exist_ok=False)
    outputs, panels = [], []
    for period in ('day', 'night'):
        task = tasks['shared:SKY_' + period.upper()]
        if task['status'] != 'DONE':
            raise ValueError('Sky is not accepted: ' + period)
        p = 'assets/wallpapers/shared/sky_' + period + '.png'
        rec, = [a for a in task['artifacts'] if a['path'] == p and not a.get('candidate')]
        sky, info = checked(root, rec)
        sources.append(info)
        sky = ImageOps.fit(sky, base.size, Image.Resampling.LANCZOS)
        baseline = composite(sky, layers)
        for kind in ('baseline', *EFFECTS):
            image = baseline if kind == 'baseline' else composite(sky, layers, images[EFFECTS[kind]], kind == 'fog_far')
            p = out / f'{period}-{kind}.png'
            image.save(p, format='PNG', compress_level=9)
            optimized, receipt = optimize(p.read_bytes())
            p.write_bytes(optimized)
            raw = p.read_bytes()
            rec = {'path': str(p.relative_to(root)), 'bytes': len(raw), 'sha256': digest(raw), 'width': image.width, 'height': image.height}
            _, info = checked(root, rec)
            diff = ImageChops.difference(image.convert('RGB'), baseline.convert('RGB'))
            count = sum(1 for rgb in diff.getdata() if max(rgb) >= 3)
            outputs.append({**info, 'period': period, 'effect': kind, 'pixels_delta_ge3': count,
                            'idat_saved_bytes': receipt['saved_bytes'], 'candidate': True})
            thumb = image.convert('RGB'); thumb.thumbnail((418, 235))
            panels.append((period + ' / ' + kind, thumb))
    sheet = Image.new('RGB', (418 * 5, 260 * 2), (24, 30, 38))
    draw = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(panels):
        x, y = (i % 5) * 418, (i // 5) * 260
        sheet.paste(im, (x, y)); draw.text((x + 5, y + 239), label, fill='white')
    p = out / 'contact_sheet.png'; sheet.save(p, format='PNG', compress_level=9)
    raw = p.read_bytes(); _, sheet_info = checked(root, {'path': str(p.relative_to(root)), 'bytes': len(raw), 'sha256': digest(raw)})
    report = {'kind': 'recovered_weather_hiellego_fixture', 'task_id': 'shared:PREVIEW',
              'production_ready': False, 'runtime_package': False, 'visual_review': 'PENDING',
              'base': base_info, 'sources': sources, 'outputs': outputs, 'contact_sheet': sheet_info,
              'method': 'Native registered BASE; actual canonical skies fitted to canvas; unresampled recovered weather; far fog behind architecture/near terrain, other effects in front. Material order only, not local semantic depth or scene lighting.',
              'generations': 0, 'new_done': 0, 'app_integration': False, 'animation_tested': False}
    report['independent_receipt_gate'] = validate_native_receipt(root, report)
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'sources': len(sources), 'outputs': len(outputs), 'report': str(out / 'report.json'), 'production_ready': False}))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    run(parser.parse_args().root.resolve(strict=True))

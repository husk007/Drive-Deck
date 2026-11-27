"""Independent candidate-only evidence gate for recovered native weather QA."""
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, ImageChops

PREFIX = 'assets/wallpapers/candidates/recovered-qa-2026-11-27/'
BASE = 'assets/wallpapers/scenes/zyrardow-hiellego/'
SHARED = 'assets/wallpapers/shared/'
OUT = 'assets/wallpapers/candidates/recovered-weather-hiellego-qa/previews/'
KINDS = ('baseline', 'fog_far', 'fog_near', 'rain_fine', 'rain_heavy')
CANVAS = (1672, 941)


def read_checked(root, record):
    rel = record['path']
    path = Path(rel)
    if path.is_absolute() or '..' in path.parts or path.as_posix() != rel:
        raise ValueError('Unsafe receipt path: ' + rel)
    disk = root / path
    if not disk.resolve().is_relative_to(root.resolve()) or disk.is_symlink():
        raise ValueError('Unsafe receipt file: ' + rel)
    raw = disk.read_bytes()
    if len(raw) != record['bytes'] or hashlib.sha256(raw).hexdigest() != record['sha256']:
        raise ValueError('Receipt bytes/hash mismatch: ' + rel)
    with Image.open(io.BytesIO(raw)) as probe:
        if probe.format != 'PNG':
            raise ValueError('Not PNG: ' + rel)
        probe.verify()
    with Image.open(io.BytesIO(raw)) as source:
        source.load()
        image = source.copy()
    if (image.width, image.height) != (record.get('width'), record.get('height')):
        raise ValueError('Receipt dimensions mismatch: ' + rel)
    return image


def checked_composite(root, record, canvas):
    image = read_checked(root, record)
    if image.size != canvas or image.mode != 'RGBA' or image.getchannel('A').getextrema() != (255, 255):
        raise ValueError('Expected opaque native RGBA composition: ' + record['path'])
    return image


def delta_count(image, baseline):
    if image.size != baseline.size:
        raise ValueError('Different comparison canvas')
    diff = ImageChops.difference(image.convert('RGB'), baseline.convert('RGB'))
    r, g, b = diff.split()
    return sum(ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[3:])


def validate_native_receipt(root, report):
    """Validate actual input identities, PNGs, metrics and contact-sheet panel pixels."""
    state = json.loads((root / 'docs/wallpapers/BACKLOG.json').read_bytes())
    tasks = {t['id']: t for t in state['tasks']}
    catalog = json.loads((root / 'docs/wallpapers/CANDIDATES.json').read_bytes())
    registration, = [x for x in catalog['technical_fixtures'] if x.get('id') == 'wallpapers-20261126T2356Z-recovered-native-reacceptance']
    expected = {a['path']: a for a in registration['artifacts'] if a['path'].startswith(PREFIX)}
    if len(expected) != 8:
        raise ValueError('Expected eight registered weather/church sources')
    for tid, names in [('zyrardow-hiellego:BASE', ('terrain_far.png', 'architecture.png', 'terrain_near.png')), ('shared:SKY_DAY', ('sky_day.png',)), ('shared:SKY_NIGHT', ('sky_night.png',))]:
        if tid.startswith('shared:') and tasks[tid]['status'] != 'DONE':
            raise ValueError('Sky is not accepted: ' + tid)
        for name in names:
            path = (BASE if tid.endswith(':BASE') else SHARED) + name
            item, = [a for a in tasks[tid]['artifacts'] if a['path'] == path]
            expected[path] = item
    entries = report['sources']
    if len(entries) != 13 or {a['path'] for a in entries} != set(expected):
        raise ValueError('Incorrect, missing or repeated source paths')
    for entry in entries:
        original = expected[entry['path']]
        if any(entry.get(k) != original.get(k) for k in ('bytes', 'sha256')):
            raise ValueError('Source identity mismatch: ' + entry['path'])
        read_checked(root, entry)
    master, = [a for a in tasks['zyrardow-hiellego:BASE']['artifacts'] if a['path'] == BASE + 'base_reference.png']
    if any(report['base']['master'].get(k) != master.get(k) for k in ('path', 'bytes', 'sha256')):
        raise ValueError('BASE master identity mismatch')
    read_checked(root, master)
    if tuple(report['base']['canvas']) != CANVAS:
        raise ValueError('Unexpected native BASE canvas')
    outputs = {a['path']: a for a in report['outputs']}
    expected_paths = {OUT + f'{period}-{kind}.png' for period in ('day', 'night') for kind in KINDS}
    if len(report['outputs']) != 10 or set(outputs) != expected_paths:
        raise ValueError('Incorrect, missing or repeated output paths')
    sheet = read_checked(root, report['contact_sheet'])
    if sheet.size != (2090, 520) or sheet.mode != 'RGB':
        raise ValueError('Unexpected contact sheet size or mode')
    for row, period in enumerate(('day', 'night')):
        baseline = checked_composite(root, outputs[OUT + f'{period}-baseline.png'], CANVAS)
        for col, kind in enumerate(KINDS):
            entry = outputs[OUT + f'{period}-{kind}.png']
            image = checked_composite(root, entry, CANVAS)
            if entry['period'] != period or entry['effect'] != kind or entry['pixels_delta_ge3'] != delta_count(image, baseline):
                raise ValueError('Composite label or metric mismatch: ' + entry['path'])
            thumb = image.convert('RGB')
            thumb.thumbnail((418, 235))
            x, y = col * 418, row * 260
            if sheet.crop((x, y, x + thumb.width, y + thumb.height)).tobytes() != thumb.tobytes():
                raise ValueError('Contact sheet panel mismatch: ' + entry['path'])
    return {'source_receipts': 14, 'native_composites': 10, 'pixel_metric_matches': 10, 'contact_panel_matches': 10, 'production_ready': False}

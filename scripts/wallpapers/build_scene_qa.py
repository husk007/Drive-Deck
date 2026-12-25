#!/usr/bin/env python3
"""QA stage of a scene: scene_manifest.json, qa_report.json and scene.zip.
Measured checks run here. Visual statements come only from --review, a JSON written after the images were really viewed:
{"visual_checks": [{"name", "result", "evidence"}], "resolved_defects": [], "tolerated": [], "not_tested": []}.
A stage marked N_A in the backlog has no files; its reason and waivers go to the manifest.
--readback is a separate clone of the published revision; every listed file is compared with it byte for byte."""
import argparse, hashlib, io, json, subprocess, zipfile
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image

STAGES = 'REF BASE DEPTH TRUNKS SPRING SUMMER AUTUMN WINTER LIGHT SURFACE PREVIEW'.split()
sha = lambda b: hashlib.sha256(b).hexdigest()
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def info(p, root):
    b = p.read_bytes(); d = {'path': str(p.relative_to(root)), 'bytes': len(b), 'sha256': sha(b), 'media_type': {'.png': 'image/png', '.json': 'application/json', '.zip': 'application/zip'}[p.suffix]}
    if p.suffix == '.png': i = Image.open(io.BytesIO(b)); a = np.asarray(i.convert('RGBA'))[..., 3]; d.update(width=i.width, height=i.height, mode=i.mode, alpha_min=int(a.min()), alpha_max=int(a.max()))
    return d


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--root', type=Path, default=Path('.')); ap.add_argument('--scene', required=True); ap.add_argument('--name', required=True); ap.add_argument('--run-id', required=True); ap.add_argument('--backlog', type=Path, required=True); ap.add_argument('--readback', type=Path, required=True); ap.add_argument('--review', type=Path, required=True); a = ap.parse_args()
    root = a.root.resolve(); d = root / 'assets/wallpapers/scenes' / a.scene; tasks = {t['id']: t for t in json.loads(a.backlog.read_text())['tasks']}; meta = {p.name: json.loads(p.read_text()) for p in sorted(d.glob('*.json')) if p.name not in ('scene_manifest.json', 'qa_report.json')}
    waive = {w['path']: w for m in meta.values() for w in m.get('output_waivers', [])}; stages = {}; missing = []; na = {}
    for s in STAGES:
        stages[s] = []; t = tasks[f'{a.scene}:{s}']
        if t['status'] == 'N_A': na[s] = {'reason': t['qa']['reason'], 'evidence': t['qa']['evidence']}; waive.update({w['path']: w for w in t['qa']['output_waivers']}); assert set(t['expected_outputs']) <= set(waive); continue
        for o in t['expected_outputs']:
            if (root / o).exists(): stages[s].append(info(root / o, root))
            elif o not in waive: missing.append(o)
    assert not missing, missing; assert not [w for w in waive if (root / w).exists()]
    files = [f for v in stages.values() for f in v]; geo = info(d / 'base_reference.png', root); canvas = (geo['width'], geo['height']); layers = [f for f in files if f['media_type'] == 'image/png' and '/previews/' not in f['path']]
    for f in layers: assert (f['width'], f['height']) == canvas and f['alpha_max'] > 0 and f['mode'] == 'RGBA', f
    comp = json.loads((d / 'previews/compositions.json').read_text()); n = 0
    for c in comp['compositions']:
        for f in [c['output'], c['geometry_reference'], *c['scene_layers'], *c['shared_materials']]: assert sha((root / f['path']).read_bytes()) == f['sha256'], f['path']; n += 1
    for k, v in meta.items():   # hashes recorded in stage metadata must match the layers
        for f in [v.get('base_reference') or v.get('master_reference') or geo, *[l for l in v.get('layers', []) if isinstance(l, dict)]]: assert 'sha256' not in f or sha((root / f['path']).read_bytes()) == f['sha256'], (k, f['path'])
    rb = a.readback.resolve(); commit = subprocess.run(['git', '-C', str(rb), 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    for f in files + [geo]: assert sha((rb / f['path']).read_bytes()) == f['sha256'], f['path']
    src = {}
    for m in meta.values():
        for s in m['sources'] if isinstance(m.get('sources'), list) else []:
            for q in json.loads((root / s['source_details']).read_text())['sources'] if 'source_details' in s else [s] if isinstance(s, dict) else []:   # a shared atlas names its own photos
                if q.get('author') and q.get('used_for', 1): src[q['url']] = f"- {q['author']}, {q['license']}, {q['url']}"
    lic = f'DriveDeck — {a.name}\nWarstwy z roślinami i śniegiem oraz wszystkie złożenia: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/\nPrzy użyciu podaj autorów, link do licencji i informację o zmianach; przeróbki udostępniaj na tej samej licencji.\n\nZdjęcia źródłowe:\n' + '\n'.join(src.values()) + '\n\nArchitektura i grunt (BASE), maski, światło: materiał projektu. Zakres zmian: season_*.json i vegetation_anchors.json.\n'
    if meta['base_manifest.json'].get('photo_pixels_copied'): lic = lic.replace('Warstwy z roślinami i śniegiem oraz wszystkie złożenia: CC BY-SA 4.0', 'Architektura (BASE), warstwy od niej pochodne, rośliny, śnieg oraz wszystkie złożenia: CC BY-SA 4.0').replace('Architektura i grunt (BASE), maski, światło: materiał projektu. Zakres zmian:', 'Architektura (BASE) jest wycięta ze zdjęcia; grunt i dalekie tło: materiał projektu. Zakres zmian: base_manifest.json,').replace('grunt i dalekie tło: materiał projektu', meta['base_manifest.json'].get('own_material', 'grunt i dalekie tło: materiał projektu'))      # BASE cut out of an openly licensed photo
    if meta['base_manifest.json'].get('license_note'): lic = f'DriveDeck — {a.name}\n' + meta['base_manifest.json']['license_note'] + '\n\nZdjęcia źródłowe:\n' + '\n'.join(src.values()) + '\n'      # landscape made of photos, no architecture
    if not src: lic = f'DriveDeck — {a.name}\nWszystkie warstwy tej paczki: materiał projektu, bez pikseli cudzych zdjęć. Zdjęcia referencyjne z autorami i licencjami wymienia reference.json.\nZłożenia previews/ (poza paczką) używają materiałów shared; ich autorów i licencje wymienia shared_manifest.json.\n'
    entries = [(Path(f['path']).name, (root / f['path']).read_bytes()) for f in files if '/previews/' not in f['path']] + [('base_reference.png', (d / 'base_reference.png').read_bytes()), ('LICENSES.txt', lic.encode())]
    with zipfile.ZipFile(d / 'scene.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for k, b in entries: i = zipfile.ZipInfo(k, (2026, 12, 22, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, b)
    with zipfile.ZipFile(d / 'scene.zip') as z: assert z.testzip() is None and [(i, sha(z.read(i))) for i in z.namelist()] == [(k, sha(b)) for k, b in entries]
    dump = lambda p, o: p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + '\n'); r = json.loads(a.review.read_text()); t = now(); P = lambda name, **k: {'name': name, 'result': 'PASS', **k}
    dump(d / 'scene_manifest.json', {'schema_version': 1, 'scene_id': a.scene, 'name': a.name, 'asset_version': 'assets-v1', 'run_id': a.run_id, 'created_at': t, 'source_commit': commit, 'canvas': dict(zip(('width', 'height'), canvas)), 'stages': stages, **({'not_applicable_stages': na} if na else {}), 'geometry_reference': geo, 'output_waivers': list(waive.values()), 'depth_order': meta['surfaces.json']['depth_order_back_to_front'],
        'package': {**info(d / 'scene.zip', root), 'entries': [{'name': k, 'bytes': len(b), 'sha256': sha(b)} for k, b in entries], 'note': 'Warstwy i metadane; podglądy previews/ są tylko w repozytorium.'}, 'shared_dependency': info(root / 'assets/wallpapers/shared/shared_manifest.json', root), 'license_summary': lic})
    dump(d / 'qa_report.json', {'schema_version': 1, 'id': f'{a.scene}:QA', 'run_id': a.run_id, 'status': 'PASS', 'reviewed_at': t, 'remote_readback': {'commit': commit, 'matched': len(files) + 1, 'total': len(files) + 1, 'method': 'osobne pobranie rewizji z GitHub, SHA-256 pełnych bajtów', 'at': t},
        'checks': [P(f'{len(layers)} warstw PNG: dekodowanie, wspólne płótno {canvas[0]}x{canvas[1]}, niepusta alfa'), P('Komplet wyjść etapów REF–PREVIEW; braki tylko z udokumentowanym wyłączeniem', waived=list(waive), **({'not_applicable_stages': list(na)} if na else {})), P(f'Hashe {n} wejść i wyjść w compositions.json oraz hashe w metadanych etapów zgodne z plikami'), P('ZIP otwarty ponownie, hashe wpisów zgodne'), P('Autorzy i licencje w paczce', evidence='LICENSES.txt w scene.zip'), *r['visual_checks']],
        'resolved_defects': r['resolved_defects'], 'tolerated': r['tolerated'] + sorted({x for m in meta.values() for x in m.get('tolerated', []) + m.get('tolerated_differences', [])}), 'not_tested': r['not_tested']})
    print(a.scene, len(layers), 'warstw', len(files) + 1, 'plików zgodnych z', commit[:7], 'ZIP', (d / 'scene.zip').stat().st_size, list(src.values()))

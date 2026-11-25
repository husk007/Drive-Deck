"""Metadata-only export preflight; --verify requires actual checked-out bytes.
Never treats a stage inventory as a finished shared or scene package.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = 'assets/wallpapers/'
STAGES = {'BASE', 'DEPTH', 'TRUNKS', 'SPRING', 'SUMMER', 'AUTUMN', 'WINTER', 'LIGHT', 'SURFACE', 'SHARED'}


def inventory(backlog, contracts):
    tasks = backlog['tasks']
    by_id = {t['id']: t for t in tasks}
    if backlog['asset_version'] != 'assets-v1' or len(tasks) != 610 or len(by_id) != len(tasks):
        raise ValueError('wrong asset version or duplicate task IDs')
    stage_files, production_files, issues = {}, {}, []
    denied = []
    for t in tasks:
        if t['status'] == 'N_A' and (t['stage'] in ('REF', 'BASE', 'DEPTH', 'PREVIEW', 'QA', 'SHARED') or not t.get('qa', {}).get('reason') or not t.get('qa', {}).get('evidence')):
            issues.append(f"{t['id']}: N_A requires explicit reason/evidence and permitted stage")
        tid, stage, scene = t['id'], t['stage'], t.get('scene_id')
        for dep in t['dependencies']:
            if dep not in by_id:
                raise ValueError(f'{tid}: missing dependency {dep}')
        if t['status'] == 'DONE' and any(by_id[d]['status'] not in ('DONE', 'N_A') for d in t['dependencies']):
            issues.append(f'{tid}: unaccepted dependency')
            continue
        if stage not in STAGES:
            continue
        prefix = ROOT + ('shared/' if stage == 'SHARED' else f'scenes/{scene}/')
        contract = {prefix + x['name']: x for x in contracts[stage] if x['kind'] in ('layer', 'mask', 'metadata')}
        required = t['expected_outputs']
        if t['status'] != 'DONE':
            denied.extend(p for p in required if p in contract and any(a['path'] == p for a in t['artifacts']))
            continue
        waivers = {w['path'] for w in t.get('qa', {}).get('output_waivers', []) if w.get('reason') and w.get('evidence') and w.get('path')}
        rows = []
        if len(set(required)) != len(required) or not required or any(p not in contract for p in required) or (stage != 'SHARED' and set(required) != set(contract)) or (stage == 'SHARED' and (len(required) != 2 or {PurePosixPath(p).suffix for p in required} != {'.png', '.json'} or len({PurePosixPath(p).stem for p in required}) != 1)):
            issues.append(f'{tid}: invalid output contract')
            continue
        for p in required:
            if p in waivers:
                continue
            match = [a for a in t['artifacts'] if a['path'] == p]
            if len(match) != 1:
                issues.append(f'{tid}: missing or ambiguous {p}')
                break
            a = match[0]
            if (not re.fullmatch(r'[0-9a-f]{64}', a.get('sha256', '')) or type(a.get('bytes')) is not int or a['bytes'] <= 0 or not a.get('verified_at') or not a.get('durable_uri') or a.get('candidate') is True or a.get('production_ready') is False or a.get('media_type') != contract[p]['media_type']):
                issues.append(f'{tid}: incomplete or rejected metadata {p}')
                break
            rows.append(dict(path=p, bytes=a['bytes'], sha256=a['sha256'], task=tid))
        else:
            if any(row['path'] in stage_files for row in rows):
                raise ValueError('duplicate stage ownership')
            for row in rows:
                stage_files[row['path']] = row
            qa_id = 'shared:QA' if stage == 'SHARED' else f'{scene}:QA'
            scope = [u for u in tasks if (u.get('scene_id') == scene and not u['id'].startswith('shared:'))] if stage != 'SHARED' else [u for u in tasks if u['id'].startswith('shared:')]
            if by_id.get(qa_id, {}).get('status') == 'DONE' and all(u['status'] in ('DONE', 'N_A') for u in scope):
                for row in rows:
                    production_files[row['path']] = row
    if issues:
        production_files.clear()
    return {'status_counts': dict(Counter(t['status'] for t in tasks)), 'task_count': len(tasks), 'issues': issues, 'stage_files': stage_files, 'production_files': production_files, 'known_denied_paths': sorted(set(denied)), 'note': 'Stage files are metadata-eligible only; no binary or visual verification in inventory.'}


def verify(root, files, paths):
    if not paths or len(paths) != len(set(paths)):
        raise ValueError('empty or duplicate requested paths')
    for name in paths:
        p = PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or p.as_posix() != name or name not in files:
            raise ValueError(f'not eligible: {name}')
        disk = root.joinpath(*p.parts)
        if any(q.is_symlink() for q in [disk, *disk.parents] if q != root.parent and (q == root or root in q.parents)):
            raise ValueError(f'symlink: {name}')
        data = disk.read_bytes()
        expected = files[name]
        if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256']:
            raise ValueError(f'byte/hash mismatch: {name}')
    return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--verify', nargs='+', help='verify explicit production paths; never creates a ZIP')
    args = parser.parse_args()
    root = args.root.resolve()
    docs = root / 'docs/wallpapers'
    report = inventory(json.loads((docs / 'BACKLOG.json').read_text()), json.loads((docs / 'OUTPUT-CONTRACTS.json').read_text()))
    if args.verify:
        report['verified_production_paths'] = verify(root, report['production_files'], args.verify)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()

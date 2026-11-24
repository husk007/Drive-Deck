#!/usr/bin/env python3
"""Recover exact P0 input bytes from previous QA ZIPs; never promote assets.

Pass a pinned BACKLOG.json or a compact manifest, archive paths and a NEW
output directory. Matches size and SHA-256, not the archive member name.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

SCENES = {'zyrardow-hiellego:BASE', 'zyrardow-kosciol:BASE', 'warszawa-pkin:BASE'}


def selected(backlog):
    if isinstance(backlog, list):
        return backlog
    records = []
    for task in backlog['tasks']:
        for a in task.get('artifacts', []):
            p = a['path']
            if not p.endswith('.png'):
                continue
            if (task['id'].startswith('shared:') and p.startswith('assets/wallpapers/shared/') and task['id'] not in {'shared:PREVIEW', 'shared:QA'} or
                task['id'] in SCENES and ('/field-batch-v1/' in p or '/scenes/zyrardow-hiellego/' in p)):
                records.append({**a, 'task_id': task['id']})
    return records


def recover(records, archives, out):
    out.mkdir(parents=True, exist_ok=False)
    wanted, receipts = {}, {}
    for a in records:
        p = PurePosixPath(a['path'])
        if p.is_absolute() or '..' in p.parts or not str(p).startswith('assets/wallpapers/'):
            raise ValueError(f'Unsafe manifest path: {p}')
        if str(p) in receipts:
            raise ValueError(f'Duplicate manifest path: {p}')
        receipts[str(p)] = {**a, 'matches': []}
        wanted.setdefault((a['bytes'], a['sha256']), []).append(str(p))
    sizes = {k[0] for k in wanted}
    inspected = hashed = 0
    for archive in archives:
        with ZipFile(archive) as z:
            for member in z.infolist():
                if member.is_dir():
                    continue
                inspected += 1
                if member.file_size not in sizes:
                    continue
                raw = z.read(member)
                hashed += 1
                key = (len(raw), hashlib.sha256(raw).hexdigest())
                for p in wanted.get(key, []):
                    target = out / p
                    if not receipts[p]['matches']:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(raw)
                        assert hashlib.sha256(target.read_bytes()).hexdigest() == key[1]
                    receipts[p]['matches'].append({'archive': Path(archive).name, 'member': member.filename})
    return {'candidate_only': True, 'production_ready': False,
            'archives': len(archives), 'members_inspected': inspected,
            'members_hashed': hashed, 'records': list(receipts.values()),
            'recovered': sum(bool(r['matches']) for r in receipts.values()),
            'missing': sum(not r['matches'] for r in receipts.values())}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('archives', nargs='+', type=Path)
    args = ap.parse_args()
    report = recover(selected(json.loads(args.manifest.read_text())), args.archives, args.output)
    (args.output / 'recovery.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'records'}, indent=2))

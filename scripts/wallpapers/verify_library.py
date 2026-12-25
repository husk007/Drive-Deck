#!/usr/bin/env python3
"""Closing check of the wallpaper library. Run on a separate clone of the published revision.

Every task of BACKLOG.json and BACKLOG-LOCAL.json is DONE or a justified N_A; every expected output exists or has a documented waiver;
size and SHA-256 of the current record of every output match (superseded records and unrequired old candidates are listed apart, not hidden); every scene manifest and package matches its files. Read-only.
"""
import argparse, hashlib, json, subprocess, zipfile
from collections import Counter
from pathlib import Path
from audit_assets import active_record

sha = lambda b: hashlib.sha256(b).hexdigest()

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--root', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); R = a.root.resolve(); bad = []; old = []; seen = {}; scenes = {}; status = {}; zips = 0; listed = 0
    def check(p, size, h, who):
        f = R / p
        if not f.exists(): bad.append((who, 'missing', p)); return
        if p not in seen: b = f.read_bytes(); seen[p] = (len(b), sha(b))
        if seen[p] != (size, h): bad.append((who, 'hash_or_size', p))
    for name in ('BACKLOG.json', 'BACKLOG-LOCAL.json'):
        ts = json.loads((R / 'docs/wallpapers' / name).read_text())['tasks']; status[name] = dict(Counter(t['status'] for t in ts))
        for t in ts:
            q = t.get('qa') or {}; waived = {w['path'] for w in q.get('output_waivers', []) if w.get('reason') and w.get('evidence')}; have = {x['path'] for x in t.get('artifacts', [])}; scenes.setdefault(t['scene_id'], {})[t['stage']] = t['status']
            if t.get('lease'): bad.append((t['id'], 'lease', ''))
            if t['status'] == 'N_A':
                if not (q.get('reason') and q.get('evidence')) or t['stage'] in ('REF', 'BASE', 'DEPTH', 'PREVIEW', 'QA'): bad.append((t['id'], 'unjustified_na', ''))
                continue
            if t['status'] != 'DONE': bad.append((t['id'], 'status', t['status']))
            for o in t['expected_outputs']:
                if o not in have and o not in waived: bad.append((t['id'], 'output_without_artifact_or_waiver', o))
            for o in sorted(have):
                rec = [x for x in t['artifacts'] if x['path'] == o]; cur = [x for x in rec if active_record(x)] if o in t['expected_outputs'] else []
                if o in t['expected_outputs'] and len(cur) != 1: bad.append((t['id'], 'needs_one_current_record', o))
                for x in cur: check(o, x['bytes'], x['sha256'], t['id'])
                for x in rec:
                    if x not in cur: f = R / o; old.append((t['id'], 'same_as_current' if f.exists() and sha(f.read_bytes()) == x.get('sha256') else 'superseded' if f.exists() else 'not_in_repository', o))
    for m in sorted((R / 'assets/wallpapers').glob('scenes/*/scene_manifest.json')) + [R / 'assets/wallpapers/shared/shared_manifest.json']:
        d = json.loads(m.read_text()); who = m.parent.name; todo = [d]
        while todo:      # every {path, bytes, sha256} anywhere in the manifest
            v = todo.pop()
            if isinstance(v, list): todo += v
            elif isinstance(v, dict):
                if {'path', 'bytes', 'sha256'} <= set(v): check(v['path'], v['bytes'], v['sha256'], who); listed += 1
                todo += list(v.values())
        for z in m.parent.glob('*.zip'):
            zips += 1
            with zipfile.ZipFile(z) as f:
                if f.testzip() is not None: bad.append((who, 'zip', z.name))
                e = {x.get('name'): x['sha256'] for x in d.get('package', {}).get('entries', [])}
                if e and e != {n: sha(f.read(n)) for n in f.namelist()}: bad.append((who, 'zip_entries', z.name))
    res = dict(commit=subprocess.check_output(['git', '-C', str(R), 'rev-parse', 'HEAD'], text=True).strip(), status=status, scenes=len([s for s, v in scenes.items() if 'REF' in v]), scenes_with_QA_DONE=sum(v.get('QA') == 'DONE' for v in scenes.values() if 'REF' in v), shared_QA=next(v['QA'] for v in scenes.values() if 'REF' not in v), files_verified=len(seen), bytes_verified=sum(v[0] for v in seen.values()), manifest_records=listed, packages=zips, older_records=dict(Counter(k for _, k, _ in old)), problems=len(bad))
    print(json.dumps(res, ensure_ascii=False)); [print(b) for b in bad[:40]]
    if a.out: a.out.write_text(json.dumps(res | dict(problem_list=bad, older_record_list=old), ensure_ascii=False, indent=2) + '\n')
    raise SystemExit(bool(bad))

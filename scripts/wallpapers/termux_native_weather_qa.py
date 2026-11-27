#!/usr/bin/env python3
"""Run the existing DriveDeck fixture exporter on an authorized native checkout.
No main writes; only candidate previews on a separate branch, after byte readback.
"""
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

REPO = 'husk007/AA-launcher-'
OUT = 'assets/wallpapers/candidates/recovered-weather-hiellego-qa/previews'
RUNNER = 'scripts/wallpapers/build_recovered_weather_qa.py'
KINDS = ('baseline', 'fog_far', 'fog_near', 'rain_fine', 'rain_heavy')
NAMES = {f'{period}-{kind}.png' for period in ('day', 'night') for kind in KINDS}


def run(*args, cwd=None, capture=False):
    return subprocess.run(args, cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def receipt(path):
    raw = path.read_bytes()
    if not raw:
        raise ValueError(f'Empty output: {path}')
    return {'bytes': len(raw), 'sha256': sha(raw)}


def validate(root):
    out = root / OUT
    report = json.loads((out / 'report.json').read_bytes())
    if (report.get('task_id') != 'shared:PREVIEW' or
            report.get('production_ready') is not False or
            report.get('runtime_package') is not False or
            report.get('visual_review') != 'PENDING' or
            report.get('new_done') != 0 or
            report.get('app_integration') is not False or
            report.get('animation_tested') is not False):
        raise ValueError('Unexpected production or QA claim in report')
    if len(report.get('sources', [])) != 13:
        raise ValueError('Expected 13 audited source entries')
    if report.get('base', {}).get('rgba_master_reconstruction') != 'PASS_EXACT_BYTES':
        raise ValueError('Native BASE reconstruction not verified')
    if report['base'].get('production_approved') is not False:
        raise ValueError('Expected fixture-only BASE')
    outputs = report.get('outputs', [])
    expected = {f'{OUT}/{name}' for name in NAMES}
    paths = [r.get('path') for r in outputs]
    if len(paths) != 10 or set(paths) != expected:
        raise ValueError('Missing, repeated or unexpected native composite')
    if report.get('contact_sheet', {}).get('path') != f'{OUT}/contact_sheet.png':
        raise ValueError('Missing contact sheet')
    actual = {p.name for p in out.iterdir()}
    if actual != NAMES | {'contact_sheet.png', 'report.json'}:
        raise ValueError('Unexpected files in output directory')
    records = {}
    for entry in outputs + [report['contact_sheet']]:
        rel = entry['path']
        p = root / rel
        if p.is_symlink() or not p.is_file():
            raise ValueError(f'Unsafe file: {rel}')
        observed = receipt(p)
        if any(entry.get(k) != v for k, v in observed.items()):
            raise ValueError(f'Output hash/size mismatch: {rel}')
        records[rel] = observed
    records[f'{OUT}/report.json'] = receipt(out / 'report.json')
    return records


def verify_remote(root, commit, records):
    for rel, expected in sorted(records.items()):
        blob = run('git', 'rev-parse', f'{commit}:{rel}', cwd=root, capture=True).strip()
        payload = json.loads(run('gh', 'api', f'repos/{REPO}/git/blobs/{blob}', capture=True))
        if payload.get('encoding') != 'base64':
            raise ValueError(f'Unexpected remote encoding: {rel}')
        raw = base64.b64decode(''.join(payload['content'].split()), validate=True)
        if {'bytes': len(raw), 'sha256': sha(raw)} != expected or raw != (root / rel).read_bytes():
            raise ValueError(f'Remote bytes mismatch: {rel}')
        print('READBACK PASS', rel, flush=True)


def main():
    for tool in ('git', 'gh'):
        if shutil.which(tool) is None:
            raise SystemExit(f'Missing {tool}. Install it in Termux first.')
    if importlib.util.find_spec('PIL') is None:
        raise SystemExit('Missing Pillow (PIL). Install python-pillow in Termux first.')
    run('gh', 'auth', 'status', '-h', 'github.com')
    work = Path(tempfile.mkdtemp(prefix='drivedeck-native-qa-', dir=Path.home()))
    root = work / 'repo'
    print('Local workspace:', work, flush=True)
    run('gh', 'repo', 'clone', REPO, str(root), '--', '--depth', '1', '--branch', 'main')
    source = run('git', 'rev-parse', 'HEAD', cwd=root, capture=True).strip()
    branch = 'qa/native-weather-' + source[:12]
    if run('git', 'ls-remote', '--heads', 'origin', 'refs/heads/' + branch,
           cwd=root, capture=True).strip():
        raise SystemExit(f'Existing branch {branch}; inspect it instead of duplicating this run.')
    if (root / OUT).exists():
        raise SystemExit('QA outputs already exist in source checkout; no overwrite.')
    if not (root / RUNNER).is_file():
        raise SystemExit('Existing native QA runner is missing.')
    run('git', 'switch', '-c', branch, cwd=root)
    import sys
    run(sys.executable, str(root / RUNNER), '--root', str(root), cwd=root)
    records = validate(root)
    handoff = root / OUT / 'handoff.json'
    handoff.write_text(json.dumps({'source_commit': source, 'task_id': 'shared:PREVIEW',
                                  'candidate_only': True, 'production_ready': False,
                                  'runtime_files': [], 'visual_review': 'PENDING',
                                  'files': records}, indent=2) + '\n', encoding='utf-8')
    records[f'{OUT}/handoff.json'] = receipt(handoff)
    run('git', 'add', '--', OUT, cwd=root)
    run('git', 'diff', '--cached', '--check', cwd=root)
    staged = set(run('git', 'diff', '--cached', '--name-only', cwd=root, capture=True).splitlines())
    if staged != set(records):
        raise ValueError('Unexpected staged paths; no publication')
    for key, field in [('user.name', '.login'), ('user.email', '.id|tostring')]:
        if subprocess.run(('git', 'config', '--get', key), cwd=root, stdout=subprocess.DEVNULL).returncode:
            value = run('gh', 'api', 'user', '--jq', field, capture=True).strip()
            if key == 'user.email':
                login = run('gh', 'api', 'user', '--jq', '.login', capture=True).strip()
                value += '+' + login + '@users.noreply.github.com'
            run('git', 'config', key, value, cwd=root)
    run('git', 'commit', '-m', 'QA: native recovered weather Hiellego fixture previews', cwd=root)
    commit = run('git', 'rev-parse', 'HEAD', cwd=root, capture=True).strip()
    run('git', 'push', '--set-upstream', 'origin', branch, cwd=root)
    remote = run('git', 'ls-remote', '--heads', 'origin', 'refs/heads/' + branch,
                 cwd=root, capture=True).split()
    if not remote or remote[0] != commit:
        raise ValueError('Remote branch head mismatch')
    verify_remote(root, commit, records)
    run('gh', 'pr', 'create', '-R', REPO, '--base', 'main', '--head', branch,
        '--title', 'DriveDeck P0: native weather fixture QA on Hiellego',
        '--body', f'Source: {source}. 10 native composites, 1 contact sheet, report and handoff; '
                  '13/13 full output files reread from GitHub and verified with Python hashlib SHA-256 '
                  'and exact bytes. Fixture only; visual review pending; no runtime or backlog status changes.', cwd=root)
    print('Verified candidate commit:', commit, '\nWorkspace:', work, flush=True)


if __name__ == '__main__':
    main()

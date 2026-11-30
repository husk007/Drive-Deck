#!/usr/bin/env python3
"""Read-only queue planner; explicit capabilities and changed-input evidence.

The frozen assets-v1 queue (BACKLOG.json, 49 scenes / 610 records) is checked exactly as before.
An owner-approved extension queue (BACKLOG-LOCAL.json, same task schema) is appended when it
exists: its own declared counts must match, IDs must not collide, and its dependencies may point
to its own tasks or to existing assets-v1 tasks (e.g. shared:QA). Lower queue_order runs first.
"""
import argparse
import collections
import json
from pathlib import Path


ACCEPTED = {'DONE', 'N_A'}
PENDING = {'TODO', 'REWORK', 'BLOCKED', 'REVIEW'}
MANDATORY = {'REF', 'BASE', 'DEPTH', 'PREVIEW', 'QA'}


def merge_extension(backlog, extension):
    """assets-v1 tasks plus validated extension tasks (the base queue itself is not modified)."""
    tasks = list(backlog['tasks'])
    if not extension:
        return tasks
    if extension.get('extends') != backlog.get('asset_version'):
        raise ValueError('extension queue does not extend this asset version')
    own = extension['tasks']
    counts = extension.get('counts', {})
    if len(own) != counts.get('tasks') or len(extension['scenes']) != counts.get('scenes'):
        raise ValueError('extension scope mismatch')
    base_ids = {t['id'] for t in tasks}
    own_ids = {t['id'] for t in own}
    if len(own_ids) != len(own) or own_ids & base_ids:
        raise ValueError('extension task IDs must be unique and new')
    if {t['scene_id'] for t in own} - {s['id'] for s in extension['scenes']}:
        raise ValueError('extension task for an unknown scene')
    return tasks + own


def plan(backlog, capabilities, changed, masters=None, inputs=None, extension=None):
    masters, inputs = masters or {}, inputs or {}
    if len(backlog['tasks']) != 610 or len({t['id'] for t in backlog['tasks']}) != 610 or len(backlog['scenes']) != 49:
        raise ValueError('assets-v1 scope mismatch')
    tasks = merge_extension(backlog, extension)
    by_id = {t['id']: t for t in tasks}
    if any(d not in by_id for t in tasks for d in t['dependencies']):
        raise ValueError('unknown dependency')
    if any(t['stage'] in MANDATORY and t['status'] == 'N_A' for t in tasks):
        raise ValueError('mandatory stage cannot be N_A')
    for evidence in (changed, masters, inputs):
        if set(evidence) - set(by_id) or any(not v.strip() for v in evidence.values()):
            raise ValueError('evidence must name a task and nonempty evidence')
    if any(by_id[tid]['stage'] != 'BASE' for tid in masters):
        raise ValueError('master evidence only applies to BASE')
    counts = collections.Counter(t['status'] for t in tasks)
    report = {'counts': dict(counts), 'active_run': backlog.get('active_run'),
              'formally_ready': 0, 'eligible': [], 'holds': {},
              'capabilities': sorted(capabilities), 'changed_evidence': changed,
              'master_evidence': masters, 'input_evidence': inputs,
              'extension_tasks': len(tasks) - len(backlog['tasks'])}
    for t in sorted(tasks, key=lambda x: (x['queue_order'], x['id'])):
        if t['status'] not in PENDING:
            continue
        if any(by_id[d]['status'] not in ACCEPTED for d in t['dependencies']):
            continue
        report['formally_ready'] += 1
        stage, tid = t['stage'], t['id']
        # An owner-approved queued recovery needs specific, verified source/method evidence.
        # QUEUED is consumed as ACTIVE by the publisher before execution; HOLD is not an override.
        iteration = t.get('iteration') or {}
        planned_repair = (iteration.get('policy_version') == '2026-11-29-iterative-qa-v3'
                          and iteration.get('state') == 'QUEUED' and tid in inputs)
        if (t.get('failure_key') or t.get('resume_condition') or t['status'] in {'REWORK', 'BLOCKED'}) and tid not in changed and not planned_repair:
            reason = 'unchanged_failure'
        elif report['active_run'] or counts['IN_PROGRESS']:
            reason = 'lease_or_recovery_required'
        elif stage == 'REF' and 'reference' not in capabilities:
            reason = 'reference_access_required'
        elif stage == 'BASE' and (not {'reference', 'native_io', 'compose'} <= capabilities
                                  or ('imagegen' not in capabilities and tid not in masters)):
            reason = 'base_capabilities_required'
        elif stage != 'REF' and not {'native_io', 'compose'} <= capabilities:
            reason = 'native_io_and_compose_required'
        elif stage not in {'REF', 'BASE', 'DEPTH', 'PREVIEW', 'QA'} and tid not in inputs:
            # Some art or technical work is possible, but confirm specific inputs/method first.
            reason = 'specific_inputs_and_method_required'
        else:
            lane = 'catalog' if stage in {'REF', 'BASE'} else 'layers_and_qa'
            report['eligible'].append({'id': tid, 'lane': lane, 'queue_order': t['queue_order'],
                                       'iteration_route': iteration.get('route'), 'planned_repair': planned_repair})
            continue
        report['holds'].setdefault(reason, []).append(tid)
    report['eligible_count'] = len(report['eligible'])
    report['note'] = 'Planning only; evidence and capabilities must be independently verified. No lease, write, or acceptance.'
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--capability', action='append', choices=['reference', 'imagegen', 'native_io', 'compose'], default=[])
    parser.add_argument('--changed', action='append', default=[], metavar='TASK_ID=EVIDENCE')
    parser.add_argument('--master', action='append', default=[], metavar='BASE_ID=EVIDENCE')
    parser.add_argument('--input', action='append', default=[], metavar='TASK_ID=EVIDENCE')
    args = parser.parse_args()

    def evidence_map(entries):
        result = {}
        for entry in entries:
            tid, sep, evidence = entry.partition('=')
            if not sep or tid in result:
                parser.error('use one TASK_ID=EVIDENCE per option and task')
            result[tid] = evidence
        return result

    local_path = args.root / 'docs/wallpapers/BACKLOG-LOCAL.json'
    extension = json.loads(local_path.read_text(encoding='utf-8')) if local_path.is_file() else None
    report = plan(json.loads((args.root / 'docs/wallpapers/BACKLOG.json').read_text(encoding='utf-8')),
                  set(args.capability), evidence_map(args.changed), evidence_map(args.master), evidence_map(args.input),
                  extension)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

import json
import unittest
from pathlib import Path

from select_work import merge_extension, plan

ROOT = Path(__file__).resolve().parents[2]


class LocalExtension(unittest.TestCase):
    def setUp(self):
        self.base = json.loads((ROOT / 'docs/wallpapers/BACKLOG.json').read_text(encoding='utf-8'))
        self.local = json.loads((ROOT / 'docs/wallpapers/BACKLOG-LOCAL.json').read_text(encoding='utf-8'))

    def test_base_queue_untouched_and_extension_appended(self):
        tasks = merge_extension(self.base, self.local)
        self.assertEqual(len(self.base['tasks']), 610)
        self.assertEqual(len(tasks), 610 + self.local['counts']['tasks'])

    def test_extension_scenes_come_first_in_the_queue(self):
        report = plan(self.base, {'reference', 'imagegen', 'native_io', 'compose'}, {})
        self.assertEqual(report['extension_tasks'], 0)
        report = plan(self.base, {'reference', 'imagegen', 'native_io', 'compose'}, {}, extension=self.local)
        if not report['eligible']:
            self.skipTest('an active lease holds all work right now')
        first = report['eligible'][0]['id']
        self.assertIn(first.split(':')[0], {s['id'] for s in self.local['scenes']})
        self.assertTrue(all(t['queue_order'] < 0 for t in self.local['tasks']))

    def test_dependencies_resolve_and_follow_stage_order(self):
        tasks = {t['id']: t for t in merge_extension(self.base, self.local)}
        for t in self.local['tasks']:
            for dep in t['dependencies']:
                self.assertIn(dep, tasks, t['id'])
        for scene in self.local['scenes']:
            stages = [t['stage'] for t in sorted(self.local['tasks'], key=lambda x: x['queue_order']) if t['scene_id'] == scene['id']]
            self.assertEqual(stages, self.base['scene_stages'])

    def test_bad_extensions_are_rejected(self):
        broken = json.loads(json.dumps(self.local))
        broken['counts']['tasks'] += 1
        with self.assertRaises(ValueError):
            merge_extension(self.base, broken)
        clash = json.loads(json.dumps(self.local))
        clash['tasks'][0]['id'] = self.base['tasks'][0]['id']
        with self.assertRaises(ValueError):
            merge_extension(self.base, clash)


if __name__ == '__main__':
    unittest.main()

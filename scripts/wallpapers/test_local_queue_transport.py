"""Phone transport (agent + importer) accepts the local extension queue and nothing looser."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMIT = 'a' * 40
LISTED = [{'path': 'docs/wallpapers/BACKLOG-LOCAL.json', 'type': 'file'}]


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_')[:-3], ROOT / 'scripts/wallpapers' / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LocalQueueTransport(unittest.TestCase):
    def setUp(self):
        self.base = {t['id']: t for t in json.loads((ROOT / 'docs/wallpapers/BACKLOG.json').read_text(encoding='utf-8'))['tasks']}
        self.local = (ROOT / 'docs/wallpapers/BACKLOG-LOCAL.json').read_bytes()
        self.modules = [load('DriveDeck-Termux-intake.py'), load('DriveDeck-Agent-local.py')]

    def test_without_extension_file_tasks_are_unchanged(self):
        for m in self.modules:
            m.read_json = lambda path: []
            self.assertIs(m.with_local_queue(self.base, COMMIT), self.base)

    def test_extension_tasks_are_added(self):
        for m in self.modules:
            m.read_json = lambda path: LISTED
            m.contents = lambda path, commit: self.local
            merged = m.with_local_queue(self.base, COMMIT)
            self.assertEqual(len(merged), 610 + 48)
            self.assertEqual(merged['wiskitki-kosciol:BASE']['dependencies'], ['wiskitki-kosciol:REF'])
            self.assertEqual(len(self.base), 610)

    def test_colliding_or_miscounted_extension_is_refused(self):
        clash = json.loads(self.local)
        clash['tasks'][0]['id'] = next(iter(self.base))
        miscount = json.loads(self.local)
        miscount['counts']['tasks'] -= 1
        for m in self.modules:
            m.read_json = lambda path: LISTED
            for bad in (clash, miscount):
                m.contents = lambda path, commit, bad=bad: json.dumps(bad).encode()
                with self.assertRaises(ValueError):
                    m.with_local_queue(self.base, COMMIT)

    def test_agent_pins_current_importer(self):
        import hashlib
        agent = self.modules[1]
        importer = (ROOT / 'scripts/wallpapers/DriveDeck-Termux-intake.py').read_bytes()
        self.assertEqual(agent.IMPORTER_SHA, hashlib.sha256(importer).hexdigest())
        self.assertEqual(agent.IMPORTER_BLOB, hashlib.sha1(b'blob %d\0' % len(importer) + importer).hexdigest())


if __name__ == '__main__':
    unittest.main()

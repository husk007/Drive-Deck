#!/usr/bin/env python3
"""Synthetic fixture-only regression tests; not real-scene QA."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from verify_base_layers import compose_verified_base


class BaseLayerGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.dir = self.root / "assets/wallpapers/scenes/test-scene"
        self.dir.mkdir(parents=True)
        (self.root / "docs/wallpapers").mkdir(parents=True)
        self.layers = {}
        a = Image.new("RGBA", (12, 8), (0, 0, 0, 0))
        b = Image.new("RGBA", (12, 8), (0, 0, 0, 0))
        c = Image.new("RGBA", (12, 8), (0, 0, 0, 0))
        for y in range(8):
            for x in range(12):
                if x < 5:
                    a.putpixel((x, y), (40, 85, 90, 255))
                elif y < 6:
                    b.putpixel((x, y), (162, 100, 45, 255))
                else:
                    c.putpixel((x, y), (110, 108, 100, 255))
        master = Image.new("RGBA", (12, 8), (0, 0, 0, 0))
        for im in (a, b, c):
            master.alpha_composite(im)
        for name, image in (("terrain_far.png", a), ("architecture.png", b),
                            ("terrain_near.png", c), ("base_reference.png", master)):
            image.save(self.dir / name)
            raw = (self.dir / name).read_bytes()
            self.layers[name] = {"path": f"assets/wallpapers/scenes/test-scene/{name}",
                                 "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                                 "width": 12, "height": 8}
        self._write_backlog()

    def _write_backlog(self):
        doc = {"tasks": [{"id": "test-scene:BASE", "status": "REWORK",
                          "artifacts": list(self.layers.values())}]}
        (self.root / "docs/wallpapers/BACKLOG.json").write_text(json.dumps(doc))

    def test_three_real_layers_reconstruct_master(self):
        image, report = compose_verified_base(self.root, "test-scene")
        self.assertEqual(image.size, (12, 8))
        self.assertEqual(report["rgba_master_reconstruction"], "PASS_EXACT_BYTES")
        self.assertFalse(report["production_approved"])
        self.assertEqual(len(report["layers"]), 3)

    def test_mutated_source_detected_by_hash(self):
        self.dir.joinpath("architecture.png").write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "SHA256/size mismatch"):
            compose_verified_base(self.root, "test-scene")

    def test_pixel_mismatch_even_when_hashes_match(self):
        edited = Image.open(self.dir / "architecture.png").convert("RGBA")
        edited.putpixel((7, 1), (1, 2, 3, 255))
        edited.save(self.dir / "architecture.png")
        raw = self.dir.joinpath("architecture.png").read_bytes()
        self.layers["architecture.png"]["bytes"] = len(raw)
        self.layers["architecture.png"]["sha256"] = hashlib.sha256(raw).hexdigest()
        self._write_backlog()
        with self.assertRaisesRegex(ValueError, "pixel mismatch"):
            compose_verified_base(self.root, "test-scene")

    def test_missing_provenance_is_not_accepted(self):
        del self.layers["terrain_near.png"]
        self._write_backlog()
        with self.assertRaisesRegex(ValueError, "Missing source provenance"):
            compose_verified_base(self.root, "test-scene")

    def test_metadata_dimensions_must_match(self):
        self.layers["terrain_far.png"]["width"] = 13
        self._write_backlog()
        with self.assertRaisesRegex(ValueError, "Metadata canvas mismatch"):
            compose_verified_base(self.root, "test-scene")

    def test_unsafe_scene_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsafe scene id"):
            compose_verified_base(self.root, "../test-scene")


if __name__ == "__main__":
    unittest.main()

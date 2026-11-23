"""Synthetic fixtures validate the compositor; these are NOT real scene QA."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "wallpapers"))
from render_fixture_manifest import compose


class FixtureManifestTests(unittest.TestCase):
    def setUp(self):
        self.ctx = tempfile.TemporaryDirectory()
        self.addCleanup(self.ctx.cleanup)
        self.root = Path(self.ctx.name)
        self.layers = []
        self.canvas = {"width": 2, "height": 2, "origin": "top-left", "alpha": "straight"}

    def layer(self, label, z, rgba, source_size=(2, 2), transform="identity"):
        path = f"assets/wallpapers/test/{label}.png"
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", source_size, rgba).save(p)
        raw = p.read_bytes()
        self.layers.append({"role": label, "z": z, "path": path, "bytes": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "source_size": list(source_size), "transform": transform})
        return p

    def manifest(self):
        return {"kind": "fixture", "production_ready": False,
                "schema_version": "drivedeck.fixture.render.v1", "canvas": self.canvas,
                "scene_id": "test", "layers": self.layers}

    def test_correct_alpha_order_and_hashes(self):
        self.layer("ground", 0, (12, 50, 70, 255))
        self.layer("glaze", 1, (212, 50, 70, 128))
        out, report = compose(self.root, self.manifest())
        self.assertEqual(out.getpixel((0, 0)), (112, 50, 70, 255))
        self.assertEqual(report["source_count"], 2)
        self.assertFalse(report["production_ready"])

    def test_reject_modified_png_even_if_decodable(self):
        path = self.layer("ground", 0, (1, 2, 3, 255))
        Image.new("RGBA", (2, 2), (9, 8, 7, 255)).save(path)
        with self.assertRaisesRegex(ValueError, "SHA-256 or length mismatch"):
            compose(self.root, self.manifest())

    def test_reject_unsafe_path_and_unsupported_transform(self):
        self.layer("ground", 0, (1, 2, 3, 255))
        data = self.manifest()
        data["layers"][0]["path"] = "../secret.png"
        with self.assertRaises(ValueError):
            compose(self.root, data)
        data = self.manifest()
        data["layers"][0]["transform"] = "random-shift"
        with self.assertRaises(ValueError):
            compose(self.root, data)

    def test_cover_crops_only_sky(self):
        self.layer("sky", 0, (70, 90, 110, 255), (4, 2), "cover-center")
        out, _ = compose(self.root, self.manifest())
        self.assertEqual(out.size, (2, 2))
        self.assertEqual(out.getpixel((0, 0)), (70, 90, 110, 255))

    def test_production_approval_cannot_be_claimed(self):
        self.layer("ground", 0, (1, 2, 3, 255))
        data = self.manifest()
        data["production_ready"] = True
        with self.assertRaisesRegex(ValueError, "non-production"):
            compose(self.root, data)


if __name__ == "__main__":
    unittest.main()

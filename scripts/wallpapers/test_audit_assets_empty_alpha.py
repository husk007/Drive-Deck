"""Regression checks: invisible PNGs are not completed production layers."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from audit_assets import audit, check_file


class EmptyAlphaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def check(self, image, relative="assets/wallpapers/shared/sun_disc.png", **options):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, **options)
        raw = path.read_bytes()
        record = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        return [e["code"] for e in check_file(self.root, relative, record, None, True)["errors"]]

    def test_empty_rgba(self):
        self.assertIn("EMPTY_VISIBLE_PNG", self.check(Image.new("RGBA", (2, 2), (255, 0, 0, 0))))

    def test_empty_palette_transparency(self):
        self.assertIn("EMPTY_VISIBLE_PNG", self.check(Image.new("P", (2, 2)), transparency=0))

    def test_empty_sky(self):
        self.assertIn("EMPTY_VISIBLE_PNG", self.check(Image.new("RGBA", (2, 2)), "assets/wallpapers/shared/sky_day.png"))

    def test_empty_preview(self):
        self.assertIn("EMPTY_VISIBLE_PNG", self.check(Image.new("RGBA", (2, 2)), "assets/wallpapers/shared/previews/contact.png"))

    def test_soft_alpha(self):
        image = Image.new("RGBA", (2, 2))
        image.putpixel((1, 1), (255, 255, 255, 1))
        self.assertEqual([], self.check(image))

    def test_opaque_rgb_sky(self):
        self.assertEqual([], self.check(Image.new("RGB", (2, 2)), "assets/wallpapers/shared/sky_day.png"))

    def test_rgb_layer_still_requires_alpha(self):
        self.assertIn("MISSING_REAL_ALPHA", self.check(Image.new("RGB", (2, 2))))

    def test_documented_waiver_does_not_require_dummy_png(self):
        path = "assets/wallpapers/scenes/example/architecture.png"
        backlog = self.root / "docs/wallpapers/BACKLOG.json"
        backlog.parent.mkdir(parents=True)
        backlog.write_text(json.dumps({"tasks": [{"id": "example:BASE", "scene_id": "example", "status": "DONE", "expected_outputs": [path], "qa": {"output_waivers": [{"path": path, "reason": "No architecture in frame", "evidence": "Unit fixture"}]}}]}))
        result = audit(self.root)
        self.assertEqual("PASS", result["technical_integrity_status"])
        self.assertEqual("WAIVED_WITH_DOCUMENTED_JUSTIFICATION", result["tasks"][0]["required_outputs"][0]["technical_check"])


if __name__ == "__main__":
    unittest.main()

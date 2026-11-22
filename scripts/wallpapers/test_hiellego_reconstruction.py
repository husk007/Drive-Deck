#!/usr/bin/env python3
"""Regression coverage for RGBA differences hidden by a zero alpha difference."""
import unittest
from PIL import Image, ImageChops

from generate_hiellego_base import compare_reconstruction


class ReconstructionRegressionTests(unittest.TestCase):
    def test_identical_rgba_images_pass_all_backgrounds(self):
        original = Image.new("RGBA", (3, 1))
        original.putdata([(20, 40, 60, 255), (80, 100, 120, 127), (17, 29, 41, 0)])
        result = compare_reconstruction(original, original.copy())
        self.assertTrue(result["pass"])
        self.assertEqual(result["rgba"]["different_pixels"], 0)
        self.assertEqual(set(result["composites"]), {"black", "white", "color"})
        self.assertTrue(all(item["equal"] for item in result["composites"].values()))

    def test_rgb_error_with_equal_alpha_is_not_hidden(self):
        original = Image.new("RGBA", (1, 1), (0, 0, 0, 255))
        changed = Image.new("RGBA", (1, 1), (255, 0, 0, 255))
        old_difference = ImageChops.difference(original, changed)
        self.assertEqual(old_difference.getpixel((0, 0)), (255, 0, 0, 0))
        self.assertIsNone(old_difference.getbbox())  # Reproduces the old false pass.
        result = compare_reconstruction(original, changed)
        self.assertFalse(result["pass"])
        self.assertEqual(result["rgba"]["difference_bbox"], [0, 0, 1, 1])
        self.assertEqual(result["rgba"]["channels"]["R"]["max_absolute_error"], 255)
        self.assertEqual(result["rgba"]["channels"]["A"]["different_pixels"], 0)
        self.assertTrue(all(not item["equal"] for item in result["composites"].values()))

    def test_each_rgba_channel_difference_is_reported(self):
        original = Image.new("RGBA", (2, 1), (30, 50, 70, 128))
        for index, channel in enumerate("RGBA"):
            with self.subTest(channel=channel):
                changed = original.copy()
                pixel = list(changed.getpixel((1, 0)))
                pixel[index] += 20
                changed.putpixel((1, 0), tuple(pixel))
                result = compare_reconstruction(original, changed)
                self.assertFalse(result["pass"])
                self.assertEqual(result["rgba"]["different_pixels"], 1)
                self.assertEqual(result["rgba"]["difference_bbox"], [1, 0, 2, 1])
                self.assertEqual(result["rgba"]["channels"][channel], {
                    "max_absolute_error": 20, "different_pixels": 1,
                })

    def test_alpha_difference_hidden_on_black_is_caught(self):
        original = Image.new("RGBA", (1, 1), (0, 0, 0, 64))
        changed = Image.new("RGBA", (1, 1), (0, 0, 0, 128))
        result = compare_reconstruction(original, changed)
        self.assertFalse(result["pass"])
        self.assertTrue(result["composites"]["black"]["equal"])
        self.assertFalse(result["composites"]["white"]["equal"])
        self.assertFalse(result["composites"]["color"]["equal"])
        self.assertEqual(result["rgba"]["channels"]["A"]["max_absolute_error"], 64)

    def test_hidden_rgb_difference_is_reported_without_claiming_visible_error(self):
        original = Image.new("RGBA", (1, 1), (20, 40, 60, 0))
        changed = Image.new("RGBA", (1, 1), (21, 40, 60, 0))
        result = compare_reconstruction(original, changed)
        self.assertFalse(result["pass"])
        self.assertEqual(result["rgba"]["channels"]["R"]["different_pixels"], 1)
        self.assertTrue(all(item["equal"] for item in result["composites"].values()))


if __name__ == "__main__":
    unittest.main()

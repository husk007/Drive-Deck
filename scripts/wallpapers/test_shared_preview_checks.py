import unittest
from PIL import Image
from shared_preview_checks import repeatability, hard_repeat, native_edge_metrics


class SharedPreviewChecks(unittest.TestCase):
    def test_cirrus_prose_compositing(self):
        self.assertEqual(repeatability({"compositing":"straight alpha; transparent sky/background, to be placed over separately rendered sky, behind scene architecture"}), (None, {}))

    def test_overcast_tiles_false(self):
        self.assertEqual(repeatability({"tiles":False,"composition":{"blend":"source-over"}}), (False,{"tiles":False}))

    def test_fog_nested_boolean(self):
        self.assertEqual(repeatability({"compositing":{"tileable":False}})[0],False)

    def test_rain_nested_repeatable(self):
        self.assertEqual(repeatability({"compositing":{"repeatable":False}})[0],False)

    def test_hail_prose_not_guaranteed(self):
        self.assertEqual(repeatability({"tiling":"not guaranteed seamless"})[0],None)

    def test_only_boolean_is_declaration(self):
        self.assertEqual(repeatability({"tileable":"true"})[0],None)
        self.assertEqual(repeatability({"tileable":True})[0],True)

    def test_conflict_is_rejected(self):
        with self.assertRaises(ValueError):
            repeatability({"tiles":False,"compositing":{"tileable":True}})

    def test_non_square_adjacent_repeat_no_gap(self):
        src=Image.new("RGBA",(7,3),(100,40,20,255)); src.putpixel((6,2),(220,10,0,255))
        out=hard_repeat(src)
        self.assertEqual(out.size,(14,6))
        for y in (0,3):
            for x in (0,7):
                self.assertEqual(out.crop((x,y,x+7,y+3)).tobytes(),src.tobytes())

    def test_transparent_repeat_blends_background(self):
        src=Image.new("RGBA",(3,2),(255,0,0,0)); src.putpixel((0,0),(0,255,0,128))
        out=hard_repeat(src,(0,0,0,255))
        self.assertEqual(out.getpixel((1,1)),(0,0,0,255))
        self.assertEqual(out.getpixel((0,0)),out.getpixel((3,2)))
        self.assertEqual(out.getpixel((0,0)),(0,128,0,255))

    def test_edge_metrics_preserve_native_and_color(self):
        src=Image.new("RGBA",(3,2),(0,0,0,255))
        src.putpixel((2,0),(255,0,0,255)); src.putpixel((2,1),(255,0,0,255))
        result=native_edge_metrics(src)
        self.assertEqual(result['size'],[3,2])
        self.assertEqual(result['alpha']['left_right_mean'],[0.0])
        self.assertEqual(result['dark_composited_rgb']['left_right_mean'],[255.0,0.0,0.0])
        self.assertEqual(result['light_composited_rgb']['top_bottom_mean'],[0.0,0.0,0.0])


if __name__ == '__main__':
    unittest.main()

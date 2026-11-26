"""Small independent PNG-encoding regression; real-scene replay is archived separately."""
import io
import struct
import unittest
import zlib
from PIL import Image, PngImagePlugin
from png_encoding_contract import inspect_scene_color
from render_fixture_manifest import save_preview


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data)&0xffffffff)


def png(depth=8, extra=b'', tag=True):
    sig = b'\x89PNG\r\n\x1a\n'
    header = chunk(b'IHDR', struct.pack('>IIBBBBB', 1,1,depth,6,0,0,0))
    pixels = b'\x00' + (b'\x80\x40\x20\xff' if depth==8 else b'\x80\x80\x40\x40\x20\x20\xff\xff')
    return sig+header+(chunk(b'sRGB',b'\x00') if tag else b'')+extra+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b'')


class TestEncoding(unittest.TestCase):
    def test_explicit_and_untagged(self):
        self.assertEqual(inspect_scene_color(png())['profile_state'], 'EXPLICIT_SRGB')
        self.assertEqual(inspect_scene_color(png(tag=False))['profile_state'], 'UNVERIFIED_UNTAGGED')

    def test_rejected(self):
        for raw in [png(depth=16), png(extra=chunk(b'gAMA',struct.pack('>I',100000))),
                    png(extra=chunk(b'cHRM',b'\x00'*32)), png(extra=chunk(b'iCCP',b'fake')),
                    png(extra=chunk(b'sRGB',b'\x00')), png(extra=chunk(b'acTL',struct.pack('>II',1,0))),
                    png()+b'trailing', png()[:-1]]:
            with self.subTest(raw=raw[:40]), self.assertRaises(ValueError):
                inspect_scene_color(raw)

    def test_save_preview(self):
        im = Image.new('RGBA',(1,1),(12,34,56,78))
        for encodings, expected in [([{'profile_state':'EXPLICIT_SRGB'}],'EXPLICIT_SRGB'),
                                    ([None],'UNVERIFIED_UNTAGGED'),
                                    ([{'profile_state':'UNVERIFIED_UNTAGGED'}],'UNVERIFIED_UNTAGGED')]:
            out=io.BytesIO()
            report={'verified_sources':[{'native_png_encoding':e} for e in encodings]}
            self.assertEqual(save_preview(im,report,out),expected)
            self.assertEqual(inspect_scene_color(out.getvalue())['profile_state'],expected)
            self.assertEqual(Image.open(io.BytesIO(out.getvalue())).tobytes(),im.tobytes())


if __name__ == '__main__':
    unittest.main()

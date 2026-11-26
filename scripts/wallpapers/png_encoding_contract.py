"""Inspect native color-layer PNG encoding before Pillow can normalize it.

Only for scene color fixtures, not indexed diagnostic masks or shared atlases.
No pixel conversion, color correction, or semantic approval is performed.
"""
import struct
import zlib


def inspect_scene_color(raw):
    if raw[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('Not a PNG signature')
    pos, chunks, ended = 8, {}, False
    while pos < len(raw):
        if pos + 12 > len(raw):
            raise ValueError('Truncated PNG chunk')
        n, tag = struct.unpack_from('>I4s', raw, pos)
        end = pos + 12 + n
        if end > len(raw):
            raise ValueError('Truncated PNG payload')
        data = raw[pos + 8:end - 4]
        if zlib.crc32(tag + data) & 0xffffffff != struct.unpack_from('>I', raw, end - 4)[0]:
            raise ValueError('PNG chunk CRC mismatch')
        if pos == 8 and tag != b'IHDR':
            raise ValueError('IHDR must be first')
        if tag in (b'IHDR', b'sRGB', b'iCCP', b'gAMA', b'cHRM', b'IEND') and tag in chunks:
            raise ValueError('Duplicate singleton PNG chunk')
        if tag in (b'acTL', b'fcTL', b'fdAT'):
            raise ValueError('Animated PNG not supported by static fixture')
        if tag != b'IDAT':
            chunks[tag] = data
        else:
            chunks[tag] = True
        pos = end
        if tag == b'IEND':
            ended = True
            break
    if not ended or pos != len(raw) or chunks[b'IEND'] or b'IDAT' not in chunks:
        raise ValueError('Incomplete PNG or trailing bytes')
    if len(chunks[b'IHDR']) != 13:
        raise ValueError('Invalid IHDR')
    w, h, depth, color, comp, filt, interlace = struct.unpack('>IIBBBBB', chunks[b'IHDR'])
    if not w or not h or depth != 8 or color != 6 or comp != 0 or filt != 0 or interlace not in (0, 1):
        raise ValueError('Native scene color must be encoded as RGBA8 PNG')
    if b'iCCP' in chunks:
        raise ValueError('Embedded ICC requires explicit color-managed conversion before fixture replay')
    srgb = chunks.get(b'sRGB')
    if srgb is not None and (len(srgb) != 1 or srgb[0] > 3):
        raise ValueError('Invalid sRGB rendering intent')
    gamma = chunks.get(b'gAMA')
    if gamma is not None and gamma != struct.pack('>I', 45455):
        raise ValueError('Non-sRGB or contradictory PNG gamma')
    chroma = chunks.get(b'cHRM')
    if chroma is not None and chroma != struct.pack('>8I', 31270,32900,64000,33000,30000,60000,15000,6000):
        raise ValueError('Non-sRGB or contradictory PNG chromaticities')
    return {'width': w, 'height': h, 'bit_depth': depth, 'color_type': color,
            'profile_state': 'EXPLICIT_SRGB' if srgb is not None else 'UNVERIFIED_UNTAGGED',
            'alpha_storage': 'PNG straight alpha; artistic premultiplication not inferred',
            'animated': False}

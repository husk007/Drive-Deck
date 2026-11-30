#!/usr/bin/env python3
"""Pre-freeze Olsztyn frame pilot: no resampling, no production BASE claim."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = 'd5f364ad2c8ae066b620257a9a9b60171ab7308c3280639ab27867510d412e82'
SIZE = (1672, 941)
SHIFT = 48

def digest(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def chroma(rgb):
    a = rgb.astype(np.int16)
    r, g, b = a.transpose(2, 0, 1)
    return (r > 200) & (b > 200) & (g < 100) & (abs(r-b) < 70)

def composite(rgb, dark=False):
    # Diagnostic hard key, NOT the final alpha or despill method.
    h, w = rgb.shape[:2]
    top = np.array((15, 30, 58) if dark else (120, 171, 218))
    bottom = np.array((60, 82, 105) if dark else (220, 232, 241))
    f = np.linspace(0, 1, h)[:, None]
    sky = (top*(1-f) + bottom*f).astype(np.uint8)
    return Image.fromarray(np.where(chroma(rgb)[:, :, None], sky[:, None, :], rgb))

def reframe(src, dy):
    if not chroma(src[:1]).all():
        raise ValueError('Top row is not entirely sky key')
    dst = np.empty_like(src)
    dst[:dy] = src[:1]
    dst[dy:] = src[:-dy]
    return dst

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    assert digest(args.source)['sha256'] == SOURCE_SHA
    im = Image.open(args.source)
    assert im.mode == 'RGB' and im.size == SIZE
    src = np.asarray(im)
    h, w = src.shape[:2]
    args.out.mkdir(parents=True, exist_ok=True)
    dst = reframe(src, SHIFT)
    assert np.array_equal(dst[SHIFT:], src[:-SHIFT])
    assert chroma(dst[:SHIFT]).all()
    assert not chroma(src[-SHIFT:]).any()
    before = int(np.flatnonzero((~chroma(src)).any(axis=1))[0])
    after = int(np.flatnonzero((~chroma(dst)).any(axis=1))[0])
    assert after-before == SHIFT
    # Preserve discarded original rows separately as a reversible registration fixture.
    Image.fromarray(dst).save(args.out/'reframed-rgb.png', optimize=True)
    Image.fromarray(src[-SHIFT:]).save(args.out/'original-bottom-strip.png', optimize=True)
    restored = np.concatenate((dst[SHIFT:], np.asarray(Image.open(args.out/'original-bottom-strip.png'))), axis=0)
    assert np.array_equal(src, restored)
    for key, dark in [('day',False),('night',True)]:
        composite(dst,dark).save(args.out/f'{key}-diagnostic.png', optimize=True)
    sheet = Image.new('RGB',(1000, 620),(244,244,244))
    draw = ImageDraw.Draw(sheet)
    for i, (label, rgb) in enumerate([('Original',src),('Reframe +48 px (same canvas)',dst)]):
        draw.text((10+i*500,10),label,fill=(10,10,10))
        sheet.paste(composite(rgb).resize((488,275),Image.Resampling.LANCZOS),(6+i*500,35))
        sheet.paste(composite(rgb,True).resize((488,275),Image.Resampling.LANCZOS),(6+i*500,330))
    sheet.save(args.out/'comparison.jpg',quality=94)
    result={'source_sha256':SOURCE_SHA,'width':w,'height':h,'shift_xy':[0,SHIFT], 'source_valid_y':[0,h-SHIFT], 'top_fill':'repeat existing top chroma row','crop_bottom_px':SHIFT,'clearance_before_px':before,'clearance_after_px':after,'retained_pixels':int(w*(h-SHIFT)),'retained_changed_pixels':int(np.count_nonzero(np.any(src[:-SHIFT]!=dst[SHIFT:],axis=2))),'new_sky_pixels':int(w*SHIFT),'discarded_foreground_pixels':int(w*SHIFT),'reconstruction_error_pixels':int(np.count_nonzero(np.any(restored!=src,axis=2))),'diagnostic_key_only':True,'production_ready':False,'files':{p.name:digest(p) for p in sorted(args.out.iterdir()) if p.is_file() and p.suffix in ('.png','.jpg')}}
    (args.out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__ == '__main__':
    main()

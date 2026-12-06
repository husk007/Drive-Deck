"""Replay the source-pinned five-span wire ownership pilot, not production."""
import hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
SEGMENTS=[[[0,297],[60,331],[120,366],[180,402],[240,438],[300,474],[360,510],[405,537]],[[0,459],[60,485],[120,513]],[[216,557],[240,570],[280,591],[305,604]],[[250,542],[320,545],[380,548],[405,549]],[[477,553],[500,555],[520,557]]]
def sha(b): return hashlib.sha256(b).hexdigest()
def run(master_zip, prior_zip, out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(master_zip) as z:
        assert z.testzip() is None
        e=next(e for e in json.loads(z.read('manifest.json'))['items'] if e['scene_id']=='gorzow-katedra')
        assert sha(z.read(e['file']))==e['sha256']=='9ce09192769fd54646358cc3d53771141cb893efc15fdb2abbae05dbaa9dd700'
    with zipfile.ZipFile(prior_zip) as z:
        assert z.testzip() is None
        p=z.read('gorzow-katedra/selected/matte.png')
        assert sha(p)=='5bbcdd85970571ecee558410b297bcfa8a2c4d8bb9c54b80702340c16bca926a'
    im=Image.open(io.BytesIO(p)).convert('RGBA')
    assert im.size==(1672,941)
    a=np.array(im); mask=np.zeros(a.shape[:2],bool)
    for seg in SEGMENTS:
        region=Image.new('L',im.size)
        ImageDraw.Draw(region).line([tuple(pt) for pt in seg],fill=255,width=9)
        mask|=(np.array(region)>0)&(a[:,:,3]>0)
    assert mask.sum()==3409
    wire=np.zeros_like(a); rest=a.copy()
    wire[mask]=a[mask]; rest[mask]=0
    assert not np.any((wire[:,:,3]>0)&(rest[:,:,3]>0))
    merged=np.array(Image.alpha_composite(Image.fromarray(rest),Image.fromarray(wire)))
    vis=a[:,:,3]>0
    assert np.array_equal(merged[vis],a[vis])
    assert np.array_equal(merged[:,:,3],a[:,:,3])
    for name,arr,expected in [('wire-ownership.png',mask.astype(np.uint8)*255,'554b25dbd3d8361d57085d49793493897cafcd122a037b1a9e09a9d21280464c'),('wire-rgba.png',wire,'5315abd15dc283f3905181bdcfa71a098a4413252df5eeab9cd62c7443842a1c'),('rest-rgba.png',rest,'f42d1608b930bac0b14d23df8e8be41da962b4d1ccc7fddbda943579e556d8aa')]:
        dest=out/name; Image.fromarray(arr).save(dest,format='PNG',optimize=True)
        assert sha(dest.read_bytes())==expected
if __name__=='__main__': run(*sys.argv[1:])

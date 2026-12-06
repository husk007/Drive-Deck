"""Reassemble Elblag's two verified disjoint ownership cores; diagnostic only."""
import argparse, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser()
for name in ("matte","grille","windows","output"): p.add_argument(name,type=Path)
o=p.parse_args()
expected=["1a4f9111c1fc9c7ac7f820e56452219aff329c97384cfd22d3d9e268f786f974","dd11bc035a4fc502be02221072ebec14f9241b65a02fe7d826f3ddad94d06186","340c061ab327af2070a16299012dfb48beefdacc1c8419caf438bf691d58873d"]
for path,h in zip((o.matte,o.grille,o.windows),expected):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==h
a=np.array(Image.open(o.matte).convert("RGBA"))
m=np.array(Image.open(o.grille).convert("L"))>0
n=np.array(Image.open(o.windows).convert("L"))>0
assert not (m&n).any() and np.all(a[m|n,3]==255)
def isolate(mask):
    b=np.zeros_like(a); b[mask]=a[mask]; return b
r=a.copy(); r[m|n]=0
layers=[Image.fromarray(r),Image.fromarray(isolate(m)),Image.fromarray(isolate(n))]
re=Image.alpha_composite(Image.alpha_composite(*layers[:2]),layers[2])
ra=np.array(re)
assert np.array_equal(ra[:,:,3],a[:,:,3])
assert np.array_equal(ra[a[:,:,3]>0],a[a[:,:,3]>0])
o.output.mkdir(parents=True,exist_ok=True)
for name,im in zip(("rest","grille","windows"),layers): im.save(o.output/(name+".png"),optimize=True)
Image.fromarray(m.astype("uint8")+2*n.astype("uint8")).save(o.output/"ownership.png",optimize=True)
for label,color in (("light",(154,190,224,255)),("dark",(16,23,43,255))):
    bg=Image.new("RGBA",re.size,color)
    before=Image.alpha_composite(bg,Image.fromarray(a))
    after=Image.alpha_composite(bg,re)
    assert before.tobytes()==after.tobytes()
    after.save(o.output/(label+"-composite.png"),optimize=True)
print("PASS: disjoint cores and exact visible RGBA/alpha/composites")

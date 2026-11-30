#!/usr/bin/env python3
"""Local ownership pilot for the exact Olsztyn RGB candidate (not production layers)."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = 'd5f364ad2c8ae066b620257a9a9b60171ab7308c3280639ab27867510d412e82'
SIZE = (1672, 941)
# Conservative visible-water boundary traced on the original at native resolution.
# Retain a narrow transition fringe in the fixed residual, pending camera revision.
FOREGROUND = [(0,895),(25,890),(50,886),(75,885),(100,882),(125,879),(150,875),(175,873),(200,871),(225,868),(250,864),(275,860),(300,857),(325,853),(350,851),(375,849),(400,844),(425,840),(450,836),(475,833),(500,830),(525,827),(550,823),(575,820),(600,818),(625,815),(650,814),(675,814),(700,813),(725,813),(750,814),(800,814),(900,814),(1000,814),(1100,814),(1200,814),(1295,814),(1320,813),(1345,813),(1370,815),(1390,818),(1410,821),(1430,826),(1450,829),(1475,832),(1500,837),(1525,841),(1550,845),(1575,851),(1600,856),(1625,859),(1650,862),(1671,866),(1671,940),(0,940)]
# Falling curtain and foam, inside the fixed concrete abutments and lip.
CASCADE = [(742,783),(760,781),(800,780),(950,780),(1100,780),(1250,779),(1286,779),(1292,803),(1289,810),(1260,811),(1100,811),(950,811),(800,811),(756,810),(736,810),(738,800)]
# Upstream water through the bridge opening, below grass/stone bank, above lip.
UPSTREAM = [(749,771),(775,768),(800,766),(850,765),(900,764),(950,762),(1000,762),(1050,760),(1100,760),(1150,760),(1200,759),(1250,758),(1274,758),(1283,760),(1284,774),(1250,775),(1100,775),(950,775),(800,775),(749,775)]
POLYGONS = {'river_foreground':FOREGROUND,'weir_cascade':CASCADE,'river_upstream':UPSTREAM}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def polygon(points):
    m=Image.new('1',SIZE,0); ImageDraw.Draw(m).polygon(points,fill=1)
    return np.asarray(m,dtype=bool)
def save_mask(path, m):
    Image.fromarray(m.astype(np.uint8)*255,'L').convert('1').save(path,optimize=True)
def tint(arr,m,target,weight):
    out=arr.copy(); orig=arr[m].astype(np.float32)
    lum=orig @ np.array([.2126,.7152,.0722],dtype=np.float32)
    toned=np.clip(lum[:,None]*np.array(target,dtype=np.float32)[None,:],0,255)
    out[m]=np.rint((1-weight)*orig+weight*toned).astype(np.uint8)
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    if sha(a.source)!=SOURCE_SHA: raise ValueError('Wrong source SHA-256')
    im=Image.open(a.source); im.load()
    if im.mode!='RGB' or im.size!=SIZE: raise ValueError('Wrong source geometry/mode')
    rgb=np.asarray(im); a.output.mkdir(parents=True,exist_ok=True)
    masks={k:polygon(v) for k,v in POLYGONS.items()}; union=np.logical_or.reduce(list(masks.values()))
    assert np.max(np.sum(list(masks.values()),axis=0))==1
    all_masks={**masks,'fixed_residual':~union}
    # Partition of actual source pixels, then exact reassembly. Mask proof only;
    # residual still contains original sky, grass, bridge and conservative fringe.
    rec=np.zeros_like(rgb); files={}
    for k,m in all_masks.items():
        path=a.output/(k+'_mask.png'); save_mask(path,m); decoded=np.asarray(Image.open(path),dtype=bool)
        assert np.array_equal(m,decoded)
        rec[decoded]=rgb[decoded]
        files[k]={'file':path.name,'bytes':path.stat().st_size,'sha256':sha(path),'pixels':int(m.sum())}
    assert np.array_equal(rec,rgb)
    test=rgb.copy(); changes={}
    for k,m in masks.items():
        # Tint tests are deliberately different to expose ownership, not final weather art.
        target,weight={'river_foreground':((.55,1.12,1.35),.72),'river_upstream':((.65,1.10,1.35),.72),'weir_cascade':((.8,.93,1.2),.62)}[k]
        one=tint(rgb,m,target,weight); delta=np.any(one!=rgb,axis=2)
        assert not np.any(delta & ~m)
        changes[k]={'changed_inside':int((delta&m).sum()),'changed_outside':int((delta&~m).sum())}
        test[m]=one[m]
    fixed_change=int(np.any(test[~union]!=rgb[~union],axis=1).sum());assert fixed_change==0
    Image.fromarray(test).save(a.output/'tint-composite.png',optimize=True)
    color=np.zeros_like(rgb); color[:]=rgb
    for k,m in masks.items():
        c={'river_foreground':(35,180,230),'river_upstream':(85,235,130),'weir_cascade':(255,155,55)}[k]
        color[m]=np.rint(rgb[m].astype(float)*.38+np.array(c)*.62).astype(np.uint8)
    # Before/ownership/after crop for visual inspection; preserve native crop scale.
    crop=(0,665,1672,941); rows=[('Original RGB',im),('Ownership: blue river / green upstream / orange cascade',Image.fromarray(color)),('Independent tint test (not final weather art)',Image.fromarray(test))]
    panel=Image.new('RGB',(1672,3*304),(23,27,34)); draw=ImageDraw.Draw(panel)
    for i,(label,img) in enumerate(rows):
        draw.text((12,i*304+7),label,fill='white');panel.paste(img.crop(crop),(0,i*304+28))
    panel.save(a.output/'water-comparison.jpg',quality=92,subsampling=0)
    report={'source_sha256':SOURCE_SHA,'source_bytes':a.source.stat().st_size,'width':SIZE[0],'height':SIZE[1],'source_mode':im.mode,'mask_format':'PNG 1-bit binary ownership, not final production RGBA','masks':files,'water_union_pixels':int(union.sum()),'overlap_pixels':int((np.sum(list(masks.values()),axis=0)>1).sum()),'reconstruction_different_pixels':int(np.any(rec!=rgb,axis=2).sum()),'fixed_pixels_changed':fixed_change,'per_layer_tint':changes,'production_ready':False,'limitations':['Conservative hand-traced boundaries leave a narrow fixed fringe; no subpixel matte.','Reflection, wave texture and foam remain baked in source RGB; ownership alone does not neutralize them.','Camera, bridge dimensions and vegetation footprints not frozen.','Local pilot only; no SURFACE or BASE DONE.']}
    for name in ['tint-composite.png','water-comparison.jpg']:
        f=a.output/name;report.setdefault('local_previews',{})[name]={'sha256':sha(f),'bytes':f.stat().st_size}
    (a.output/'measurement.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()

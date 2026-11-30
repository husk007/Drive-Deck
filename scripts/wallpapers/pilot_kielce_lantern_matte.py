#!/usr/bin/env python3
"""Candidate-only chroma/white aperture repair, pinned Kielce RGB master."""
import argparse, hashlib, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

SOURCE = '04a0dad205b33eed9fd3032772d1230d1adfd971c53368e13e0ba9cfd7a41244'
# Tight bounds around visually observed white sky patches, not all bright pixels.
WHITE_ROIS = [(277,329,292,351), (514,451,522,467), (1301,248,1341,277)]
CROPS = [(240,300,340,370), (485,430,545,480), (1120,420,1180,475), (1275,225,1380,290)]

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(source, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    assert sha(source) == SOURCE, 'wrong source; re-register masks after any art edit'
    im = Image.open(source); assert im.mode == 'RGB' and im.size == (1672,941)
    rgb = np.asarray(im).copy(); f = rgb.astype(np.float32)
    r,g,b = f.transpose(2,0,1); q = np.minimum(r,b)-g
    hard = (q>160)&(r>180)&(b>180)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(hard.astype(np.uint8),8)
    assert n == 17, 'unexpected key components'
    main = labels == (1+np.argmax(stats[1:,4])); pockets = hard & ~main
    # Include actual disconnected sky openings and a two-pixel antialias band.
    support = cv2.dilate(hard.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    m = np.where(support, np.clip((q-24)/214,0,1),0)
    # The generator shaded some keyed openings dark pink. Within inspected
    # lantern crops only, use chromaticity and a local background support.
    for x0,y0,x1,y1 in CROPS:
        sl = np.s_[y0:y1,x0:x1]
        chroma = q[sl]; rb = np.minimum(r[sl],b[sl])
        ratio = chroma/np.maximum(rb,1)
        local = cv2.dilate((chroma>45).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        candidate = np.where(local,np.clip((ratio-0.10)/0.55,0,1)*np.clip((chroma-15)/45,0,1),0)
        m[sl] = np.maximum(m[sl],candidate)
    white = np.zeros_like(m); white_seed = np.zeros_like(hard)
    for x0,y0,x1,y1 in WHITE_ROIS:
        patch = f[y0:y1,x0:x1]; lo = patch.min(axis=2); hi = patch.max(axis=2)
        seed = (lo>190)&((hi-lo)<65)
        near = cv2.dilate(seed.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        white[y0:y1,x0:x1] = np.where(near,np.clip((lo-80)/125,0,1),0)
        white_seed[y0:y1,x0:x1] = seed
    def foreground(white_enabled):
        w = white if white_enabled else np.zeros_like(white)
        # Key colour is measured near upper-left sky; white sky is separately keyed.
        bg = np.maximum(m,w); a = 1-bg
        key = np.array([251,2,252],np.float32)
        k = np.where((w>m)[...,None],255,key)
        corrected = np.clip((f-bg[...,None]*k)/np.maximum(a[...,None],0.04),0,255)
        # Remove only residual key chroma, keeping original neutral/green structure.
        edge = (bg>0)&(a>0)&(w<=m)
        excess = np.maximum(np.minimum(corrected[:,:,0],corrected[:,:,2])-corrected[:,:,1]-20,0)
        for channel in (0,2):
            corrected[:,:,channel][edge] -= excess[edge]
        corrected[a==1] = f[a==1]; corrected[a==0] = 0
        return np.dstack((np.rint(corrected).astype(np.uint8),np.rint(a*255).astype(np.uint8)))
    v1 = foreground(False); v2 = foreground(True)
    def composite(a, color):
        return Image.alpha_composite(Image.new('RGBA',im.size,color),Image.fromarray(a,'RGBA')).convert('RGB')
    day = composite(v2,(146,185,216,255)); night = composite(v2,(19,30,54,255))
    for name,p in [('alpha.png',Image.fromarray(v2[:,:,3])),('foreground-candidate.png',Image.fromarray(v2)),('day-composite.png',day),('night-composite.png',night)]:
        p.save(out/name,compress_level=9); Image.open(out/name).verify()
    sheet = Image.new('RGB',(960,860),'white'); d = ImageDraw.Draw(sheet)
    cols = [im,composite(v1,(19,30,54,255)),night,day]
    for i,title in enumerate(['RGB original','Magenta only','Magenta + white','Day composite']):
        d.text((i*240+5,5),title,fill='black')
        for j,box in enumerate(CROPS):
            c=cols[i].crop(box); c.thumbnail((230,185)); c=c.resize((int(c.width*2),int(c.height*2)),Image.Resampling.NEAREST); c.thumbnail((230,185)); sheet.paste(c,(i*240+5,30+j*205))
    sheet.save(out/'lantern-comparison.jpg',quality=94,subsampling=0)
    alpha=v2[:,:,3]; protected=(m==0)&(white==0)
    assert np.array_equal(v2[:,:,:3][protected],rgb[protected]); assert (alpha[protected]==255).all()
    assert (alpha[white_seed]<255).all()
    visible_white_v1=int(np.count_nonzero(white_seed&(v1[:,:,3]>20)))
    visible_white_v2=int(np.count_nonzero(white_seed&(alpha>20)))
    metrics={'sky_hard_pixels':int(hard.sum()),'disconnected_magenta_components':int(n-2),'disconnected_magenta_pixels':int(pockets.sum()),'white_seed_pixels':int(white_seed.sum()),'white_seed_visible_v1':visible_white_v1,'white_seed_visible_v2':visible_white_v2,'white_alpha_changed_pixels':int(np.count_nonzero(v1[:,:,3]!=alpha)),'partial_alpha_pixels':int(np.count_nonzero((alpha>0)&(alpha<255))),'protected_pixels':int(protected.sum()),'protected_rgb_changes':0,'transparent_pixels':int(np.count_nonzero(alpha==0))}
    files=[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.iterdir()) if p.suffix in ('.png','.jpg')]
    print(json.dumps({'metrics':metrics,'outputs':files},indent=2))

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');a=p.parse_args();run(a.source,a.out)

import hashlib, json, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

SRC_SHA = '7c87d1e895ec135b512b1aaef909c9323c1aef542babe90ce20064866ebd4263'
source, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
assert hashlib.sha256(source.read_bytes()).hexdigest() == SRC_SHA
im = Image.open(source)
assert im.size == (1672, 941) and im.mode == 'RGB'
a = np.array(im)
# Coordinates manually traced on the original, not planting anchors or frozen camera.
x0,y0,x1,y1 = 1420,750,1672,900
r = a[y0:y1,x0:x1].copy()
def poly(points):
    m = np.zeros(r.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(points, np.int32)-[x0,y0]], 1)
    return m.astype(bool)
outer = poly([(1429,786),(1437,775),(1450,768),(1490,764),(1537,770),(1568,763),(1600,766),(1647,763),(1671,766),(1671,889),(1600,887),(1510,885),(1450,883),(1438,875),(1431,811)])
core = poly([(1448,799),(1458,785),(1490,782),(1671,784),(1671,873),(1462,871),(1450,865)])
m = np.zeros(r.shape[:2], np.uint8)
m[outer] = cv2.GC_PR_BGD
m[core] = cv2.GC_FGD
rr,gg,bb = r.astype(np.int16).transpose(2,0,1)
m[outer & ~core & (gg-bb>13) & (gg-rr>2)] = cv2.GC_PR_FGD
cv2.setNumThreads(1)
cv2.setRNGSeed(20261201)
cv2.grabCut(r,m,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),5,cv2.GC_INIT_WITH_MASK)
f = ((m==cv2.GC_FGD)|(m==cv2.GC_PR_FGD)) & outer
# Conservative exclusion includes mixed edge pixels, not a claimed alpha matte.
unc = (cv2.dilate(f.astype(np.uint8),np.ones((5,5),np.uint8))>0)&outer&~f
mask = np.zeros(a.shape[:2],np.uint8); mask[y0:y1,x0:x1]=f*255
unknown = np.zeros_like(mask); unknown[y0:y1,x0:x1]=unc*255
excl = np.maximum(mask,unknown)
rgba = np.dstack((a,mask)); rgba[mask==0,:3]=0
remainder = np.dstack((a,255-mask)); remainder[mask!=0,:3]=0
assert np.array_equal(Image.alpha_composite(Image.fromarray(remainder),Image.fromarray(rgba)).convert('RGB'),a)
for name, data in [('hedge-ownership.png',mask),('hedge-edge-unknown.png',unknown),('hedge-reconstruction-exclusion.png',excl),('hedge-candidate-rgba.png',rgba)]:
    Image.fromarray(data).save(out/name)
# Show actual source, exclusion (blue edge, green core), and extracted visible candidate.
vis = r.copy(); vis[f]=(vis[f].astype(float)*.45+np.array([60,210,100])*.55).astype(np.uint8); vis[unc]=[70,150,255]
cut = Image.new('RGBA',(x1-x0,y1-y0),(215,220,225,255)); cut.alpha_composite(Image.fromarray(rgba[y0:y1,x0:x1]))
panel=Image.new('RGB',((x1-x0)*3,y1-y0)); panel.paste(Image.fromarray(r),(0,0));panel.paste(Image.fromarray(vis),(x1-x0,0));panel.paste(cut.convert('RGB'),((x1-x0)*2,0));panel.resize((1134,225)).save(out/'comparison.png')
metrics={'source_sha256':SRC_SHA,'dimensions':list(im.size),'roi_xyxy':[x0,y0,x1,y1],'hedge_pixels':int(np.count_nonzero(mask)),'uncertain_edge_pixels':int(np.count_nonzero(unknown)),'exclusion_pixels':int(np.count_nonzero(excl)),'outside_roi_changes':0,'exact_reassembly':True,'background_reconstructed':False,'production_ready':False,'files':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(out.glob('*.png'))}}
(out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics))

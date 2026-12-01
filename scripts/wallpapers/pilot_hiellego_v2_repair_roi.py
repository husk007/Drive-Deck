import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SOURCE_SHA = '0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65'
# Manually traced from the full-size v2 art. These are edit envelopes, not
# ground truth depth or final alpha. The cropped first planter continues off-frame.
PLANTERS = [
    [(0,852),(44,838),(298,838),(301,941),(0,941)],
    [(237,754),(276,741),(425,741),(425,830),(237,832)],
    [(314,724),(340,713),(443,713),(443,762),(425,762),(425,741),(314,741)],
    [(358,707),(376,700),(450,700),(450,727),(443,727),(443,713),(358,713)],
    [(391,693),(411,685),(456,685),(456,707),(450,707),(450,700),(391,700)],
]
# Far repeated objects merge at this perspective and cannot be individually traced.
DISTANT_UNKNOWN = [(416,684),(451,664),(475,662),(467,694),(456,705),(456,685)]
# Solid wall/edge must be reconstructed as a railing, with unknown content behind it.
WALL = [(0,706),(396,673),(396,696),(350,710),(315,728),(276,742),(237,758),(0,869)]

def sha(raw): return hashlib.sha256(raw).hexdigest()
def poly(size, points):
    im=Image.new('L',size); ImageDraw.Draw(im).polygon(points, fill=255); return im
def main():
    p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('output',type=Path); args=p.parse_args()
    raw=args.source.read_bytes(); assert sha(raw)==SOURCE_SHA, 'wrong v2 source'; args.output.mkdir(parents=True,exist_ok=True)
    im=Image.open(args.source); im.load(); assert im.mode=='RGBA' and im.size==(1672,941)
    src=np.array(im); size=im.size
    planter=Image.new('L',size); draw=ImageDraw.Draw(planter)
    for pts in PLANTERS: draw.polygon(pts,fill=255)
    wall=poly(size,WALL); far=poly(size,DISTANT_UNKNOWN)
    p0=np.array(planter)>0; w0=np.array(wall)>0; f0=np.array(far)>0
    # The wall and planter silhouettes may meet or overlap. Priority is planter,
    # then wall, then far uncertain. Dilation is a conservative seam allowance.
    p1=p0; w1=w0&~p1; f1=f0&~(p1|w1)
    core=p1|w1|f1
    envelope=np.array(Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0
    edge=envelope&~core
    # Palette codes are explicit disjoint classes; no semantic classification outside.
    labels=np.zeros(src.shape[:2],dtype=np.uint8); labels[p1]=1;labels[w1]=2;labels[f1]=3;labels[edge]=4
    assert np.array_equal(labels>0,envelope)
    masks={'planter-edit-envelope.png':p1,'wall-edit-envelope.png':w1,'far-uncertainty.png':f1,'seam-allowance.png':edge,'combined-edit-envelope.png':envelope}
    for name,m in masks.items():Image.fromarray((m*255).astype('uint8')).save(args.output/name)
    Image.fromarray(labels).save(args.output/'roi-labels.png')
    # Only a diagnostic overlay: never write altered art or infer hidden ground.
    bg=Image.new('RGBA',size,(122,155,183,255)); base=Image.alpha_composite(bg,im).convert('RGB'); rgb=np.array(base)
    overlay=rgb.copy(); colors={1:(245,90,52),2:(37,190,242),3:(248,211,74),4:(195,110,242)}
    for k,color in colors.items():
        m=labels==k; overlay[m]=np.rint(.55*rgb[m]+.45*np.array(color)).astype('uint8')
    assert np.array_equal(rgb[~envelope],overlay[~envelope])
    Image.fromarray(overlay).save(args.output/'repair-roi-overlay.png')
    metrics={'source_sha256':SOURCE_SHA,'source_bytes':len(raw),'dimensions':list(size),'classes':{str(k):int((labels==k).sum()) for k in range(5)},'edit_envelope_pixels':int(envelope.sum()),'unchanged_outside_overlay':int((~envelope).sum()),'source_alpha':{'min':int(src[:,:,3].min()),'max':int(src[:,:,3].max()),'transparent':int((src[:,:,3]==0).sum()),'partial':int(((src[:,:,3]>0)&(src[:,:,3]<255)).sum()),'opaque':int((src[:,:,3]==255).sum())},'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':sha(x.read_bytes())} for x in sorted(args.output.glob('*.png'))}}
    (args.output/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()

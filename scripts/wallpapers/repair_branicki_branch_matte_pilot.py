import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image

EXPECTED = 'bb5c599a3584ba3d1de4e05bd4c8e1eb9f008c10a76c5d76de5c083c0ecaf3e8'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def repair(source, out):
    if digest(source) != EXPECTED: raise ValueError('This pilot is pinned to the original Branicki master, not a generic keyer')
    out.mkdir(parents=True, exist_ok=True)
    rgb = np.asarray(Image.open(source).convert('RGB')).astype(np.float32)
    h,w,_=rgb.shape
    if (w,h)!=(1672,941): raise ValueError('Unexpected native canvas')
    y,x=np.indices((h,w))
    bg=np.median(rgb[:100],axis=(0,1))
    chroma=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
    sky=(y<590)&(chroma>120)&(np.minimum(rgb[:,:,0],rgb[:,:,2])>155)
    dist,nearest=distance_transform_edt(~sky,return_indices=True)
    solid=(~sky)&(chroma<18)
    # Use clean, nearby foreground samples, not a uniform guessed branch color.
    fd,fi=distance_transform_edt(~solid,return_indices=True)
    fg=rgb[fi[0],fi[1]]
    baseline=np.dstack((rgb,np.where(sky,0,255))).astype(np.uint8)
    baseline[sky,:3]=0
    result=baseline.copy()
    # Restrict to tree silhouettes; do not touch central palace, basin or paving.
    roi=(y<490)&((x<520)|(x>1170))
    band=roi & (chroma>12) & (fd<=40)
    # Coverage from source = a*foreground + (1-a)*observed key.
    v=fg-bg; z=rgb-bg
    a=np.clip(np.sum(z*v,axis=2)/np.maximum(np.sum(v*v,axis=2),1),0,1)
    # Sky which is close to the observed key should remain fully transparent.
    pure=np.max(np.abs(rgb-bg),axis=2)<=12
    a[pure]=0
    # Propagate nearby observed clean branch RGB rather than amplifying noisy key unmix.
    # Alpha retains fractional silhouette coverage; genuine non-key interior remains intact.
    result[band,:3]=np.rint(fg[band]).astype(np.uint8)
    result[band,3]=np.rint(255*a[band]).astype(np.uint8)
    result[result[:,:,3]==0,:3]=0
    # Compare against binary chroma baseline, not the earlier unavailable derivative.
    for key,arr in [('binary_baseline',baseline),('branch_matte',result)]:
        Image.fromarray(arr,'RGBA').save(out/(key+'.png'),compress_level=6)
    box=(0,195,350,480); panels=[]
    for color in [(190,216,239),(22,32,49)]:
        for arr in [baseline,result]:
            layer=Image.fromarray(arr,'RGBA').crop(box)
            b=Image.new('RGBA',layer.size,color+(255,)); b.alpha_composite(layer); panels.append(b.convert('RGB'))
    canvas=Image.new('RGB',(700,570));
    for i,p in enumerate(panels): canvas.paste(p,((i%2)*350,(i//2)*285))
    canvas.save(out/'branch-comparison.jpg',quality=95)
    def purple(arr):
        q=arr[:,:,:3].astype(np.int16); return int(np.count_nonzero(roi&(arr[:,:,3]>0)&(np.minimum(q[:,:,0],q[:,:,2])-q[:,:,1]>25)))
    stats={'source_sha256':digest(source),'native_canvas':[w,h],'key_rgb':bg.tolist(),'candidate_pixels':int(band.sum()),'changed_pixels':int(np.count_nonzero(np.any(result!=baseline,axis=2))),'unchanged_outside_roi':bool(np.array_equal(result[~roi],baseline[~roi])),'partial_alpha_roi':int(np.count_nonzero(roi&(result[:,:,3]>0)&(result[:,:,3]<255))),'visible_purple_baseline':purple(baseline),'visible_purple_candidate':purple(result),'output_sha256':digest(out/'branch_matte.png'),'output_bytes':(out/'branch_matte.png').stat().st_size,'comparison_sha256':digest(out/'branch-comparison.jpg'),'production_ready':False}
    (out/'report.json').write_text(json.dumps(stats,indent=2)+'\n');print(json.dumps(stats))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();repair(a.source,a.out)

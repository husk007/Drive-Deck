import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, map_coordinates
SOURCE_SHA='873cc3dbb409efb63ac9b8f87186327d3af306e9b65a0d3923555a3bccf38de9'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def repair(src, out, variant):
    assert sha(src)==SOURCE_SHA
    im=Image.open(src); im.load(); assert im.mode=='RGBA' and im.size==(1672,941)
    a=np.array(im); rgb=a[:,:,:3].astype(float); h,w=a.shape[:2]; Y,X=np.indices((h,w),dtype=float)
    # The remnant occupies a narrow wedge immediately past the last rail.
    # Source road pixels are drawn from the same row of the unchanged road;
    # source sidewalk pixels are registered from unobstructed adjacent pavement.
    polygon=[(460,666),(468,663),(477,665),(488,671),(488,679),(480,690),(475,704),(469,714),(463,720),(454,720),(454,711),(458,702),(458,683),(459,674)]
    pm=Image.new('L',im.size); ImageDraw.Draw(pm).polygon(polygon,fill=255)
    domain=(np.array(pm)>0)&(a[:,:,3]==255)
    dist=distance_transform_edt(domain)
    weight=np.clip(dist/2.0,0,1)
    curb=480-(Y-670)*.50
    if variant==2: curb=477-(Y-670)*.40
    # register the road horizontally, slightly increasing displacement down-frame
    road_x=X+31+np.maximum(0,Y-670)*.10
    road_y=Y
    # The sidewalk source is a small unobstructed patch down-frame and to the left.
    side_x=X-18-np.maximum(0,Y-670)*.12
    side_y=Y+30
    road=np.stack([map_coordinates(rgb[:,:,i],[road_y,road_x],order=1,mode='nearest') for i in range(3)],axis=-1)
    side=np.stack([map_coordinates(rgb[:,:,i],[side_y,side_x],order=1,mode='nearest') for i in range(3)],axis=-1)
    # keep curb at the extension of the previously repaired pavement rather than at the vertical seam
    blend=np.clip((X-curb+1.25)/2.5,0,1)
    donor=side*(1-blend[:,:,None])+road*blend[:,:,None]
    result=a.copy(); result[:,:,:3]=np.rint(rgb*(1-weight[:,:,None])+donor*weight[:,:,None]).clip(0,255).astype('uint8')
    delta=np.any(result!=a,axis=-1)
    assert not np.any(delta&~domain) and np.array_equal(a[:,:,3],result[:,:,3]); assert np.any(delta)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    target=out/'candidate.png'; Image.fromarray(result).save(target,optimize=True)
    with Image.open(target) as chk: chk.load();assert np.array_equal(np.array(chk),result)
    Image.fromarray((delta*255).astype('uint8')).save(out/'changed-mask.png')
    for tag,bg in [('day',(175,205,235,255)),('night',(16,22,42,255))]:
        parts=[]
        for arr in (a,result):
            c=Image.new('RGBA',im.size,bg); c.alpha_composite(Image.fromarray(arr)); parts.append(c.convert('RGB'))
        box=(415,640,520,760); comp=Image.new('RGB',(840,480));
        for i,c in enumerate(parts):comp.paste(c.crop(box).resize((420,480)),(420*i,0))
        comp.save(out/f'{tag}-before-after.png')
        parts[1].save(out/f'{tag}-full.jpg',quality=93)
    info={'source_sha256':SOURCE_SHA,'output_sha256':sha(target),'bytes':target.stat().st_size,'changed_pixels':int(delta.sum()),'outside_domain':int((delta&~domain).sum()),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=result[:,:,3])),'variant':variant,'mask_sha256':sha(out/'changed-mask.png'),'size':[w,h]}
    (out/'metrics.json').write_text(json.dumps(info,indent=2)+'\n');print(info)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');p.add_argument('--variant',type=int,choices=[1,2],default=1);args=p.parse_args();repair(args.source,args.out,args.variant)

import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

EXPECTED='c17197d0dd429948485275b63d400df060a1f0ceb62450debde7d11e569fa311'

def sha(b): return hashlib.sha256(b).hexdigest()
def png(a):
    out=io.BytesIO(); Image.fromarray(a).save(out,format='PNG',optimize=True); return out.getvalue()
def smooth(a):
    a=np.clip(a,0,1); return a*a*(3-2*a)

def run(master, matte_zip, out):
    raw=Path(master).read_bytes(); assert sha(raw)==EXPECTED
    im=Image.open(io.BytesIO(raw)); im.load(); assert im.mode=='RGB' and im.size==(1672,941)
    rgb=np.array(im); yy,xx=np.indices(rgb.shape[:2]); x=xx-1108.0; y=yy-377.7
    # Ellipse registered to the existing painted dial, not the surrounding masonry.
    u=(x*0.982-y*0.189)/21.8; v=(x*0.189+y*0.982)/25.0
    r=np.sqrt(u*u+v*v)
    outer=smooth((1.015-r)/0.10); inner=smooth((r-0.60)/0.10)
    ring=outer*inner; center=outer*(1-inner)
    luma=rgb@np.array([.2126,.7152,.0722]); mark=smooth((155-luma)/77)
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(matte_zip) as z:
        m=np.array(Image.open(io.BytesIO(z.read('V3_local.png')))); day=np.array(Image.open(io.BytesIO(z.read('V3_day.png')))); night=np.array(Image.open(io.BytesIO(z.read('V3_night.png'))))
    assert m.shape==(941,1672,4) and np.all(m[:,:,3][outer>0]==255) and np.array_equal(m[:,:,:3][outer>0],rgb[outer>0]); assert np.array_equal(day[outer>0],rgb[outer>0]) and np.array_equal(night[outer>0],rgb[outer>0])
    results={}; bounds=(1075,345,1140,410)
    for tag,base,light,amount in [('v1',(42,51,53),(166,172,168),0.93),('v2',(49,57,58),(187,191,181),0.99)]:
        target=np.array(base)+mark[:,:,None]*(np.array(light)-np.array(base))
        # Cool, unlit central metal face, retaining original hand shadows and detail.
        cool=rgb.astype(float)*np.array([.74,.81,.85]); w=ring*amount; wc=center*.72
        corrected=np.rint(rgb*(1-w[:,:,None]-wc[:,:,None])+target*w[:,:,None]+cool*wc[:,:,None]).clip(0,255).astype('uint8')
        changed=np.any(corrected!=rgb,axis=2); assert not np.any(changed & (outer==0));
        assert np.array_equal(corrected[~changed],rgb[~changed]);
        mask=changed.astype('uint8')*255
        rgba=m.copy(); rgba[changed,:3]=corrected[changed]; assert np.array_equal(rgba[:,:,3],m[:,:,3]);
        d=day.copy(); n=night.copy(); d[changed]=corrected[changed]; n[changed]=corrected[changed];
        assert np.array_equal(d[~changed],day[~changed]) and np.array_equal(n[~changed],night[~changed])
        for name,a in [(f'{tag}-master.png',corrected),(f'{tag}-mask.png',mask),(f'{tag}-matte.png',rgba),(f'{tag}-day.png',d),(f'{tag}-dark.png',n)]:
            b=png(a); assert b==png(a); (out/name).write_bytes(b)
        strip=Image.new('RGB',(195,65));
        for i,a in enumerate((rgb,corrected,np.stack([mask]*3,axis=2))): strip.paste(Image.fromarray(a).crop(bounds),(i*65,0))
        strip.resize((1170,390),Image.Resampling.NEAREST).save(out/f'{tag}-before-after-mask.png')
        results[tag]={'changed_pixels':int(changed.sum()),'outside_domain_changes':int(np.count_nonzero(changed & (outer==0))),'alpha_changes':int(np.count_nonzero(rgba[:,:,3]!=m[:,:,3])),'ring_luminance_before':float(luma[ring>.8].mean()),'ring_luminance_after':float((corrected@np.array([.2126,.7152,.0722]))[ring>.8].mean()),'master_sha256':sha((out/f'{tag}-master.png').read_bytes()),'master_bytes':(out/f'{tag}-master.png').stat().st_size}
    (out/'measurements.json').write_text(json.dumps({'source_sha256':EXPECTED,'source_bytes':len(raw),'bounds':bounds,'results':results,'note':'Technical photometric correction only. Existing Roman marks retained; no geometry correction.'},indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('master');p.add_argument('matte_zip');p.add_argument('out');a=p.parse_args();run(a.master,a.matte_zip,a.out)

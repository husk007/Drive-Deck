import hashlib,json,sys,zipfile,io
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,label
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
expected='527c9afc5262d6eafed56fb039960f9ad8f588ebad6cbd2077c7812319b0d7a8'
with zipfile.ZipFile(src) as z:
    assert z.testzip() is None
    m=json.loads(z.read('manifest.json'));item=m['items'][0];b=z.read(item['file'])
    assert len(b)==item['bytes'] and item['sha256']==expected
assert hashlib.sha256(b).hexdigest()==expected
im=Image.open(io.BytesIO(b));im.load();assert im.mode=='RGB' and im.size==(1672,941)
p=np.asarray(im).astype(np.float32);h,w=p.shape[:2];key=np.median(p[:10],axis=(0,1));d=np.linalg.norm(p-key,axis=2)
ex=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1]
# All key-color components, including enclosed lattice openings. Protect lower terrain.
core=(d<22)&(ex>180);core[880:]=False
hard=(ex>100)&(d<160);hard[880:]=False
contaminated=(ex>18)&(d<340);contaminated[880:]=False
solid=(ex<=12)&(d>90);solid[880:]=True
_,idx=distance_transform_edt(~solid,return_indices=True);f=p[idx[0],idx[1]]
fe=np.minimum(f[:,:,0],f[:,:,2])-f[:,:,1];ke=min(key[0],key[2])-key[1]
a=np.ones((h,w),np.float32);a[contaminated]=np.clip((ke-ex[contaminated])/np.maximum(ke-fe[contaminated],1),0,1);a[core]=0
alpha=np.rint(a*255).astype(np.uint8);rgb=p.copy();edge=contaminated&(alpha>0)&(alpha<255)
rec=(p[edge]-(1-a[edge,None])*key)/np.maximum(a[edge,None],1/255);rec=np.clip(rec,0,255)
bad=np.minimum(rec[:,0],rec[:,2])-rec[:,1]>18;rec[bad]=f[edge][bad]
rgb[edge]=rec;rgb[alpha==0]=0;rgb=np.rint(rgb).astype(np.uint8);rgba=np.dstack((rgb,alpha))
hard_rgba=np.dstack((p.astype(np.uint8),np.where(hard,0,255).astype(np.uint8)))
Image.fromarray(rgba).save(out/'foreground-pilot.png');Image.fromarray(alpha).save(out/'alpha-pilot.png')
colors={'day':(160,196,226),'night':(16,28,49)}
comp={}
for name,color in colors.items():
    bg=Image.new('RGBA',(w,h),color+(255,))
    for method,arr in [('hard',hard_rgba),('soft',rgba)]:
        comp[name,method]=Image.alpha_composite(bg,Image.fromarray(arr)).convert('RGB')
    comp[name,'soft'].save(out/(name+'-composite.png'))
# Full frames and unscaled crops of narrow bracing.
boxes=[(570,60,670,350),(500,350,735,650),(445,650,800,875)]
sheet=Image.new('RGB',(1672,1000),'white');draw=ImageDraw.Draw(sheet)
for i,method in enumerate(('hard','soft')):
    x=i*836;draw.text((x+10,8),method.upper()+' / day',fill='black');sheet.paste(comp['day',method].resize((836,470)),(x,25))
    draw.text((x+10,505),method.upper()+' / night details, native crops',fill='black')
    xx=x+10
    for box in boxes:
        crop=comp['night',method].crop(box);sheet.paste(crop,(xx,535));xx+=crop.width+12
sheet.save(out/'comparison.png')
lab,n=label(core);counts=np.bincount(lab.ravel());holes=int((counts[1:]>=8).sum()-1)
def strong(arr):
    q=arr[:,:,:3].astype(int);return int(((arr[:,:,3]>0)&(np.minimum(q[:,:,0],q[:,:,2])-q[:,:,1]>40)).sum())
protected=~contaminated
assert np.array_equal(rgb[protected],p[protected]) and np.all(alpha[protected]==255)
assert np.all(rgb[alpha==0]==0)
assert np.array_equal(np.asarray(Image.open(out/'foreground-pilot.png'))[:,:,3],np.asarray(Image.open(out/'alpha-pilot.png')))
report={'source_sha256':expected,'source_bytes':len(b),'dimensions':[w,h],'key_rgb':key.tolist(),'sky_core_pixels':int(core.sum()),'enclosed_or_separate_key_components_ge8_excluding_largest':holes,'transparent_pixels':int((alpha==0).sum()),'partial_alpha_pixels':int(((alpha>0)&(alpha<255)).sum()),'hard_removed_soft_visible':int((hard&(alpha>0)).sum()),'protected_pixels_unchanged':int(protected.sum()),'bottom_61_rows_opaque_unchanged':bool(np.all(alpha[880:]==255) and np.array_equal(rgb[880:],p[880:])),'strong_magenta_visible_hard':strong(hard_rgba),'strong_magenta_visible_soft':strong(rgba),'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(out.glob('*.png'))}}
(out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

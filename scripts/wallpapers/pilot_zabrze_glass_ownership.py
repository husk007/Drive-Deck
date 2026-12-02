"""Source-specific reversible glass assembly ownership, not optical transparency or BASE export."""
import hashlib, json, sys, io, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion

src, matte, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(src) as z:
    assert z.testzip() is None
    item = json.loads(z.read('manifest.json'))['items'][0]
    raw = z.read(item['file'])
    assert len(raw) == item['bytes'] and sha(raw) == item['sha256']
assert sha(raw) == '15973b75cc5ed04c1be38903b255439686a6672223f54ac0aba9df121e35c996'
assert sha(matte.read_bytes()) == 'd6215d4e7bfafa900b922de3dd1b596270adeda85ea7fed64006e4a0846c2518'
source = Image.open(io.BytesIO(raw)); source.load()
foreground = Image.open(matte); foreground.load()
assert source.mode == 'RGB' and foreground.mode == 'RGBA' and source.size == foreground.size == (1672,941)
p = np.array(foreground); a = p[:,:,3]; visible = a > 0
assert np.all(p[~visible] == 0)
w,h = foreground.size
# Native pixel coordinates, traced from source; include structure, not only blue pixels.
mask = Image.new('1',(w,h)); d = ImageDraw.Draw(mask)
shaft = [(1157,306),(1267,288),(1302,327),(1308,872),(1163,874)]
upper = [(1050,380),(1163,363),(1165,437),(1050,451)]
lower = [(1049,573),(1165,564),(1165,633),(1049,639)]
for points in (shaft,upper,lower): d.polygon(points,fill=1)
region = np.array(mask,dtype=bool)
# Conservative uncertainty for mixed silhouettes, attachment to masonry, and plants
# in front of lower shaft; don't invent hidden glass or infer optical alpha.
inner = binary_erosion(region,iterations=4)
outer = binary_dilation(region,iterations=4)
y,x = np.ogrid[:h,:w]
contact = (((x<1078)&(x>=1038)&(((y>=371)&(y<=455))|((y>=565)&(y<=644))))|((y>=839)&(x>=1148)&(x<=1320)&(y<=883)))
uncertain = visible & ((outer & ~inner) | contact)
assembly = visible & inner & ~uncertain
rest = visible & ~assembly & ~uncertain
assert np.all((assembly.astype(np.uint8)+rest+uncertain)==visible.astype(np.uint8))
parts = []
for name,owner in [('assembly',assembly),('rest',rest),('unknown-contact',uncertain)]:
    q = np.where(owner[:,:,None],p,0).astype(np.uint8)
    Image.fromarray(q,'RGBA').save(out/(name+'.png'),optimize=True)
    parts.append(q)
reconstructed = np.bitwise_or(np.bitwise_or(parts[0],parts[1]),parts[2])
assert np.array_equal(reconstructed,p)
owner = np.zeros((h,w),np.uint8); owner[rest]=1; owner[assembly]=2; owner[uncertain]=3
Image.fromarray(owner,'L').save(out/'ownership-labels.png',optimize=True)
for name,color in [('day',(160,196,226)),('night',(16,28,49))]:
    bg=Image.new('RGBA',(w,h),color+(255,)); expected=Image.alpha_composite(bg,foreground)
    actual=bg
    for part in parts: actual=Image.alpha_composite(actual,Image.fromarray(part,'RGBA'))
    assert np.array_equal(np.array(actual),np.array(expected))
    actual.convert('RGB').save(out/(name+'-recombined.png'),optimize=True)
# Diagnostic, not an accepted visual asset. Unknown shown in amber; assembly cyan.
base=np.array(Image.alpha_composite(Image.new('RGBA',(w,h),(160,196,226,255)),foreground).convert('RGB'))
vis=base.copy()
for own,col in ((assembly,(0,205,230)),(uncertain,(255,181,0))):
    vis[own]=np.rint(.55*base[own]+.45*np.array(col)).astype(np.uint8)
box=(1000,265,1340,900); crop=(box[2]-box[0],box[3]-box[1])
canvas=Image.new('RGB',(crop[0]*2,crop[1]+40),'white'); draw=ImageDraw.Draw(canvas)
draw.text((6,7),'Original matte',fill='black');draw.text((crop[0]+6,7),'Cyan: assembly / amber: unknown',fill='black')
canvas.paste(Image.fromarray(base).crop(box),(0,40));canvas.paste(Image.fromarray(vis).crop(box),(crop[0],40))
canvas.save(out/'comparison.png',optimize=True)
files={}
for f in sorted(out.glob('*.png')):
    with Image.open(f) as q: q.verify()
    files[f.name]={'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}
m={'source_sha256':sha(raw),'source_bytes':len(raw),'matte_sha256':sha(matte.read_bytes()),'dimensions':[w,h],'visible_pixels':int(visible.sum()),'assembly_pixels':int(assembly.sum()),'unknown_contact_pixels':int(uncertain.sum()),'rest_pixels':int(rest.sum()),'changed_recombined_rgba_pixels':int(np.any(reconstructed!=p,axis=2).sum()),'day_night_composite_equal':True,'optical_glazing_alpha_inferred':False,'polygons':{'shaft':shaft,'upper':upper,'lower':lower},'files':files,'production_ready':False}
(out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m))

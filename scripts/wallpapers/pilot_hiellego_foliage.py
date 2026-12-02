"""Reversible distant-canopy ownership pilot for the exact Hiellego corrective alternate.
No camera freeze, reconstructed architecture, production layers or tree anchors are asserted.
Usage: python pilot_hiellego_foliage.py original.png foreground-pilot.png output_dir
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = 'f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6'
MATTE_SHA = 'a8cd738413bc31047b877e6fb35e787f0da8a5afc3ec5a8592986c96262f33c5'
SIZE = (1672,941)
CROP = (760,490,1040,680)
# Coordinates are visual tracing on 4x crop, converted back to source coordinates.
POLYGONS = {
 'left_sliver': [(149,356),(166,345),(186,356),(195,381),(202,412),(211,439),(209,467),(199,493),(211,515),(207,545),(215,569),(201,594),(181,609),(154,605),(150,580)],
 'left_main': [(289,180),(316,175),(327,196),(320,226),(327,248),(337,267),(333,289),(350,300),(376,298),(408,317),(428,343),(446,367),(465,385),(475,413),(483,441),(505,453),(520,479),(531,512),(551,534),(561,562),(550,593),(533,616),(513,627),(479,635),(436,633),(406,631),(373,618),(346,610),(327,590),(313,567),(307,531),(315,491),(308,455),(312,421),(305,391),(311,361),(300,330),(308,309),(304,280),(290,256)],
 'right_main': [(679,456),(686,430),(697,404),(710,384),(733,361),(754,341),(780,334),(796,320),(826,317),(842,330),(861,317),(878,312),(891,331),(887,351),(894,372),(883,392),(860,394),(837,378),(820,375),(801,386),(789,405),(776,425),(769,454),(774,481),(773,512),(778,545),(773,581),(771,608),(754,632),(724,638),(689,631),(666,617),(650,594),(639,567),(645,543),(652,514),(667,488)],
 'left_window_vegetation': [(178,276),(196,263),(208,269),(209,287),(200,300),(206,319),(196,337),(173,327),(168,310)],
 'far_roof_vegetation': [(511,465),(530,449),(542,450),(557,458),(570,466),(571,478),(534,478)]
}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(im,p): im.save(p,format='PNG',optimize=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('matte');p.add_argument('out');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 assert sha(a.source)==SOURCE_SHA and sha(a.matte)==MATTE_SHA, 'Wrong source or prior matte'
 src=Image.open(a.source).convert('RGB'); mat=Image.open(a.matte).convert('RGBA');assert src.size==mat.size==SIZE
 rgb=np.array(src).astype(np.int16); rgba=np.array(mat); hsv=np.array(src.convert('HSV'))
 roi=Image.new('L',SIZE);d=ImageDraw.Draw(roi)
 for pts in POLYGONS.values():d.polygon([(round(CROP[0]+x/4),round(CROP[1]+y/4)) for x,y in pts],fill=255)
 r=np.array(roi)>0;R,G,B=rgb.transpose(2,0,1);H,S,V=hsv.transpose(2,0,1)
 core=r & (H>=30)&(H<=100)&(S>=45)&(V>=35)&(G-B>=8)&(G*100>=R*86)&(rgba[:,:,3]>0)
 # Preserve uncertain pixels in remainder; no guessed background is generated.
 leaf=rgba.copy();leaf[~core]=0
 remainder=rgba.copy();remainder[core]=0
 split=Image.alpha_composite(Image.fromarray(remainder),Image.fromarray(leaf))
 orig=mat.copy(); orig_array=np.array(orig); re=np.array(split)
 visible=orig_array[:,:,3]>0
 assert np.array_equal(re[visible],orig_array[visible])
 # Render proof and inspect local boundaries without falsely claiming a completed leafless BASE.
 overlay=np.array(src).copy();overlay[r]=np.round(overlay[r]*0.55+np.array([255,185,0])*0.45).astype(np.uint8);overlay[core]=np.round(np.array(src)[core]*0.25+np.array([40,220,255])*0.75).astype(np.uint8)
 write(roi,out/'repair-roi.png');write(Image.fromarray(core.astype(np.uint8)*255),out/'confirmed-foliage-core.png');write(Image.fromarray(leaf),out/'foliage-core-rgba.png');write(Image.fromarray(remainder),out/'remainder-with-holes.png')
 panels=[]
 for im in [src,Image.fromarray(overlay),Image.alpha_composite(Image.new('RGBA',SIZE,(103,143,180,255)),Image.fromarray(remainder)).convert('RGB'),Image.alpha_composite(Image.new('RGBA',SIZE,(103,143,180,255)),split).convert('RGB')]:panels.append(im.crop(CROP).resize((840,570),Image.Resampling.NEAREST))
 proof=Image.new('RGB',(1680,1200),(246,246,246));draw=ImageDraw.Draw(proof)
 for i,(label,im) in enumerate(zip(['Original crop','Cyan = foliage core / amber = review ROI','Core isolated: holes require background repair','Recomposed over blue sky: exact visible RGBA'],panels)):
  x=i%2*840;y=i//2*600;draw.text((x+10,y+8),label,fill=(0,0,0));proof.paste(im,(x,y+30))
 write(proof,out/'comparison.png')
 bg1=Image.new('RGBA',SIZE,(120,164,203,255));bg2=Image.new('RGBA',SIZE,(12,22,42,255));diff={}
 for label,bg in [('day',bg1),('night',bg2)]:
  first=np.array(Image.alpha_composite(bg,mat));second=np.array(Image.alpha_composite(bg,split));diff[label]=int(np.count_nonzero(np.any(first!=second,axis=2)));assert diff[label]==0
 result={'source_sha256':SOURCE_SHA,'prior_matte_sha256':MATTE_SHA,'dimensions':list(SIZE),'crop':list(CROP),'roi_pixels':int(r.sum()),'core_pixels':int(core.sum()),'uncertain_roi_pixels':int((r&~core).sum()),'protected_visible_pixels_outside_roi':int((visible&~r).sum()),'visible_rgba_reconstruction_differences':int(np.count_nonzero(np.any(re[visible]!=orig_array[visible],axis=1))),'composite_differences':diff,'production_ready':False,'files':{p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.glob('*.png'))}}
 (out/'measurements.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()

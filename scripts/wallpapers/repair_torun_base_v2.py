#!/usr/bin/env python3
"""Torun Old Town Hall BASE V2: repair of two own masters (attempt2 = hall, attempt1 = tower shaft). No generation, no photo pixels.

1. Hard sun removed: masonry illumination is estimated edge-preserving and compressed to one overcast tone; the sun-striped right
   front takes the rectified, evenly shaded left front, with its own gable, far roof, turret and stone portal kept.
2. Tower moved from the far left to its real place behind the corner turret: shaft of attempt1, crown and dials of attempt2.
3. Square closed with plain tenements from our own Wroclaw and Poznan layers; cobbles neutral, extended to the full frame.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO=Path(__file__).resolve().parents[2]
D=REPO/'assets/wallpapers/candidates/gamma-pilot-torun-v1'
ROOT=REPO/'assets/wallpapers/scenes'
load=lambda i: np.array(Image.open(D/f'attempt{i}.jpg').convert('RGB')).astype(np.float32)
LUM=np.array([.299,.587,.114],np.float32)
def poly(p,shape,f=1.0):
    im=Image.new('L',(shape[1],shape[0]));ImageDraw.Draw(im).polygon([tuple(q) for q in p],fill=255)
    m=np.asarray(im).astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),f) if f else m
def brickmask(a,r=1.62):
    s=cv2.GaussianBlur(a,(0,0),1.2); l=s@LUM
    return ((s[...,0]/(s[...,2]+3)>r)&(l>22)).astype(np.float32)
def flatten(a,m,target,k=.35,sc=.45,ss=10,fill=9,r=1.62,wide=None):
    """edge-preserving illumination estimate on masonry, compressed towards one overcast tone; openings take the gain of the masonry round them"""
    ys,xs=np.where(m>.01);y0,y1,x0,x1=max(ys.min()-40,0),ys.max()+40,max(xs.min()-40,0),xs.max()+40
    s=a[y0:y1,x0:x1];mm=m[y0:y1,x0:x1];b=brickmask(s,r)*(mm>.3);b=cv2.erode(b,np.ones((3,3)))
    L=np.log(s+4);t=np.log(np.array(target,np.float32)+4)
    F=L.copy()
    n=lambda q,w,g:cv2.GaussianBlur(q*w[...,None],(0,0),g)/np.maximum(cv2.GaussianBlur(w,(0,0),g),1e-4)[...,None]
    f1=n(L,b,fill);f2=n(L,b,fill*5);c=np.clip(cv2.GaussianBlur(b,(0,0),fill)*4,0,1)[...,None];f=f1*c+f2*(1-c)
    F=np.where(b[...,None]>0,L,f).astype(np.float32)
    for _ in range(2): F=cv2.bilateralFilter(F,-1,sc,ss)
    g=(t-F)*(1-k); o=np.exp(L+g)-4
    out=a.copy();out[y0:y1,x0:x1]=s*(1-mm[...,None])+o*mm[...,None];return np.clip(out,0,255)

def relight(a,m,target,k1=.3,k2=.3,det=.17,shoulder=175,r=1.62,wide=70):
    """two flattening passes, equal brick contrast in former sun and shade, neutral overcast response of pale stone and glass"""
    o=flatten(a,m,target,k1,r=r)
    o=flatten(o,m,target,k2,sc=.30,ss=16,r=1.35)
    b=cv2.erode(brickmask(a,r),np.ones((3,3)))*(m>.3)
    # broad residual (penumbra) removed per channel
    L=np.log(o+4);t=np.log(np.array(target,np.float32)+4)
    G=lambda q,w,g:cv2.GaussianBlur(q*(w[...,None] if q.ndim==3 else w),(0,0),g)/(np.maximum(cv2.GaussianBlur(w,(0,0),g),1e-4)[...,None] if q.ndim==3 else np.maximum(cv2.GaussianBlur(w,(0,0),g),1e-4))
    res=G(L,b,14)-t; w=np.clip(cv2.GaussianBlur(b,(0,0),14)*3,0,1)[...,None]
    res=res*w+(G(L,b,wide)-t)*(1-w); L=L-res*.75
    l=np.log(np.exp(L)@LUM); base=cv2.GaussianBlur(l,(0,0),5); d=l-base; sd=np.sqrt(G(d*d,b,18)+1e-5); s=np.clip(det/sd,.6,1.7); bb=cv2.GaussianBlur(b,(0,0),1.0)
    L=L+(d*(s-1)*bb)[...,None]
    o2=np.exp(L)-4
    # pale stone, frames, glass
    lum=(o2@LUM)[...,None]; src=a/np.maximum((a@LUM)[...,None],2); neu=lum*(src*.35+.65*np.array([1.03,1.0,.93],np.float32)); nb=(1-cv2.GaussianBlur(brickmask(a,1.5),(0,0),.8))[...,None]
    o2=o2*(1-nb*.85)+neu*nb*.85
    lum=(o2@LUM)[...,None]; tgt=np.where(lum>shoulder*.75,shoulder*.75+(shoulder*.45)*(1-np.exp(-(lum-shoulder*.75)/(shoulder*.45))),lum); o2*=tgt/np.maximum(lum,1)
    return np.clip(a*(1-m[...,None])+o2*m[...,None],0,255)

def key(a):
    """violet screen -> alpha; colour of the edge taken from solid masonry"""
    v=np.minimum(a[...,0],a[...,2])-a[...,1]; al=1-np.clip((v-40)/110,0,1)
    return al
def bleed(a,al):
    solid=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5)))>0
    i=ndi.distance_transform_edt(~solid,return_distances=False,return_indices=True)
    o=a.copy();e=(al<.98)|~solid; near=e
    # keep own pixels which carry no violet
    v=np.minimum(a[...,0],a[...,2])-a[...,1]; use=(al<.98)|(v>8)&~solid
    o[use]=a[i[0],i[1]][use]; return o

c1=lambda p:[(x+380,y+40) for x,y in p]; c2=lambda p:[(x+1300,y+560) for x,y in p]
def med(a,m,r=1.5): b=(brickmask(a,r)>0)&(m>.9); return np.median(a[b],0)
def gain(a,m,target,mm=None,sat=1.0,r=1.5,knee=150):
    g=np.array(target,np.float32)/med(a,m if mm is None else mm,r); o=a*g; l=(o@LUM)[...,None]; o=l+(o-l)*sat
    t=np.where(l>knee,knee+60*(1-np.exp(-(l-knee)/60)),l); o*=t/np.maximum(l,1); return a*(1-m[...,None])+o*m[...,None]
def neutral(o,m,k):          # pale stone, metal and glass: less of the sun's orange
    s=cv2.GaussianBlur(o,(0,0),1);r=s[...,0]/(s[...,2]+3); nb=np.clip((1.75-r)/.35,0,1)*m*k; l=(o@LUM)[...,None]; return o*(1-nb[...,None])+l*np.array([1.05,1.0,.91],np.float32)*nb[...,None]
def despill(o):
    x=np.clip(np.minimum(o[...,0],o[...,2])-o[...,1],0,None)*1.; o=o.copy(); o[...,0]-=x*.9; o[...,2]-=x*1.0; return np.clip(o,0,255)
def calm(o):                 # last warm sun remnants
    r,g,b=o[...,0],o[...,1],o[...,2]; d=np.maximum(r-b,1); k=np.where(d>74,(74+(d-74)*.25)/d,1)[...,None]; l=(o@LUM)[...,None]; return l+(o-l)*k
def H4(s,d): return cv2.getPerspectiveTransform(np.float32(s),np.float32(d))
def put(o,src,H,m): w=cv2.warpPerspective(src,H,(o.shape[1],o.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return o*(1-m[...,None])+np.clip(w,0,255)*m[...,None]
def hall():
    a0=load(2);sh=a0.shape[:2];al=key(a0);a=bleed(a0,al); P=lambda p,f=1.0:poly(p,sh,f)
    # lantern, pale block and street sign on the corner -> brick of the same wall above them
    m=P([(1306,1018),(1352,1018),(1352,1186),(1306,1186)],2); a=a*(1-m[...,None])+np.roll(a,168,0)*m[...,None]
    m=P(c1([(16,1134),(30,1134),(30,1164),(16,1164)]),1.5); a=a*(1-m[...,None])+np.roll(a,-16,1)*m[...,None]
    m=P(c1([(10,1194),(33,1194),(33,1218),(10,1218)]),1.); a=a*(1-m[...,None])+np.roll(a,36,0)*m[...,None]; al=al*(1-m)+np.roll(al,36,0)*m
    o=a.copy(); sun=np.array([.61,.615,.80],np.float32)      # sunlit masonry -> overcast
    lit=P(c2([(96,-100),(1100,-100),(1100,440),(1040,430),(596,300)]))
    lit=lit*(1-np.maximum(P(c2([(484,101),(512,89),(562,73),(560,104),(545,110),(543,158),(566,158),(568,290),(484,190)]),.8),P(c2([(578,100),(582,86),(606,68),(611,66),(603,90),(591,102),(580,107)]),.8)))
    o=o*(1-lit[...,None]*(1-sun))
    li=P(c1([(388,530),(422,545),(424,566),(533,597),(500,602),(462,621),(440,626),(420,612),(404,590),(396,570)]),1.2); o=o*(1-li[...,None]*(1-sun*.95))
    LWm=P([(1347,742),(1290,733),(398,975),(398,1377),(1347,1409)]); o=relight(o,LWm,(132,87,71),det=.135)
    # left roof and gable, already in even shade
    rl=P(c1([(950,440),(545,592),(530,700),(440,805),(912,690)])); o=flatten(o,rl,(150,80,60),.7,r=1.3)
    rf=P(c1([(278,715),(278,850),(20,925),(70,850),(195,822)])); o=flatten(o,rf,(150,80,60),.6,r=1.3)
    dr=P(c1([(408,560),(550,592),(550,600),(528,702),(470,700),(440,620)])); o=flatten(o,dr,(140,74,56),.25,sc=.8,ss=9,r=1.3)
    gl=P(c1([(278,850),(278,705),(300,690),(322,640),(318,570),(358,522),(418,545),(418,565),(436,612),(470,625),(476,680),(540,695),(440,805)])); o=gain(o,gl*(1-dr),(136,88,70))
    # right wall: rectified left wall carried over the corner, so no cast shadow is left to repaint
    H=H4([(1345,718),(398,972),(398,1385),(1345,1413)],[(1345,709),(2335,990),(2333,1385),(1345,1413)])
    wr=P([(1345,748),(1398,742),(1402,734),(2336,999),(2336,1377),(1345,1409)],.8); src=o.copy()
    st=P(c1([(846,840),(966,840),(966,1306),(846,1306)]),4); src=src*(1-st[...,None])+(np.roll(src,-205,0)*(np.mgrid[0:sh[0],0:1][0]<1010)[...,None]+np.roll(src,165,0)*(np.mgrid[0:sh[0],0:1][0]>=1010)[...,None])*st[...,None]
    st=P(c1([(314,1150),(337,1150),(337,1352),(314,1352)]),1.5); src=src*(1-st[...,None])+np.roll(src,36,1)*st[...,None]
    w=cv2.warpPerspective(src,H,(sh[1],sh[0]),flags=cv2.INTER_CUBIC); w=w*1.12
    o=o*(1-wr[...,None])+w*wr[...,None]; al=np.maximum(al,(wr>.5)*1.)
    # right roof
    fx=P([(x/2.4+1240,y/2.4+240) for x,y in [(334,560),(400,595),(420,728),(338,655)]],.8)
    H=H4([(1307,484),(925,630),(826,838),(1290,704)],[(1392,484),(1814,646),(1888,842),(1402,722)]); rr=P(c2([(96,-86),(484,78),(486,186),(590,293),(102,158)]))
    o=put(o,src*1.05,H,rr); o=o*(1-fx[...,None])+np.roll(o,(-24,-66),(0,1))*fx[...,None]
    rr2=P(c2([(745,182),(1034,418),(745,332)])); o=gain(o,rr2,(156,82,62),sat=.92)
    dd=P(c2([(484,95),(612,62),(612,108),(572,130),(550,168),(486,188)])); o=gain(o,dd,(146,77,58))
    gb=P([(0,0),(1,0),(1,1)])+0*P(c2([(490,190),(550,168),(566,128),(566,95),(600,75),(606,28),(655,-2),(706,60),(710,140),(756,190),(746,335),(580,294)])); pass
    # gutters, turrets
    gu=P(c2([(96,148),(1040,424),(1040,434),(96,166)]),1)*(1-wr); o=o*(1-gu[...,None])+(o@LUM)[...,None]*np.array([.95,.95,.93],np.float32)*gu[...,None]
    tr=P(c2([(960,160),(1050,160),(1050,445),(1030,420),(960,372)])); o=neutral(o,tr,.6)*(1-.05*tr[...,None])
    tc=P([(1270,260),(1420,260),(1420,560),(1408,735),(1398,745),(1345,752),(1285,745),(1284,560)]); roof=P([(1200,470),(1318,470),(1318,540),(1288,545),(1288,735),(1200,735)]); z2=lambda p:[(x/2.4+1240,y/2.4+240) for x,y in p]; t2=P(z2([(236,40),(268,40),(270,200),(292,330),(290,390),(345,430),(352,470),(342,520),(342,620),(350,660),(408,722),(404,770),(388,790),(396,960),(392,1110),(402,1130),(392,1215),(112,1215),(125,1130),(120,1100),(120,960),(122,790),(102,770),(98,725),(162,655),(170,620),(170,500),(156,470),(158,440),(218,390),(216,330)]),.8)
    q=neutral(o,t2,.85); q=(q@LUM)[...,None]*.5*np.array([1.05,1.0,.93],np.float32)+q*.5; lr=np.clip((np.mgrid[0:sh[0],0:sh[1]][1]-1335)/60,0,1)[...,None]; q=q*(1.0-.2*lr); o=o*(1-t2[...,None])+q*t2[...,None]
    # pale stone portal of the right front
    pt=c2([(588,640),(696,640),(696,840),(588,840)]); pm=P(c2([(592,652),(603,645),(690,652),(694,662),(686,668),(691,690),(691,838),(598,838),(603,664)]),.8)
    p=neutral(bleed(a0,key(a0)),np.ones(sh,np.float32),.95); l=(p@LUM)[...,None]; p=p*.35+l*np.array([1.04,1.0,.92],np.float32)*.65; p=p*np.where(l>70,(70+(l-70)*.62)/np.maximum(l,1),1); H=H4(pt,[(x*1.2-c2([(642,0)])[0][0]*.2+13,(y-1398)*1.06+1398) for x,y in pt])
    o=o*(1-cv2.warpPerspective(pm,H,(sh[1],sh[0]))[...,None])+cv2.warpPerspective(p,H,(sh[1],sh[0]),flags=cv2.INTER_CUBIC)*cv2.warpPerspective(pm,H,(sh[1],sh[0]))[...,None]
    bl=np.clip((o[...,2]-o[...,0])/10,0,1)[...,None]; o=o*(1-.6*bl)+(o@LUM)[...,None]*.6*bl
    cq=P([(1345,700),(1400,700),(1400,756),(1345,756)],1.5)[...,None]; o=o*(1-.30*cq); cs=P(c2([(546,84),(551,84),(556,118),(580,116),(600,104),(612,88),(613,100),(600,125),(577,146),(548,150),(546,108)]),1.2); o=neutral(o,cs,0); l=(o@LUM)[...,None]; o=o*(1-.75*cs[...,None])+l*np.array([1.06,1.,.9],np.float32)*.68*cs[...,None]
    fw=P(c1([(27,842),(47,842),(47,892),(27,892)]),1)[...,None]; o=o*(1-fw)+np.minimum((o@LUM)[...,None],52)*fw
    # greenish and violet residue of the compressed shade
    wl=np.maximum(LWm,wr); l=o@LUM; d=np.clip((150-l)/40,0,1)*wl; g2=np.minimum(o[...,1],.77*o[...,0]); o[...,1]=o[...,1]*(1-d)+g2*d; b2=np.clip(o[...,2],.74*o[...,1],.93*o[...,1]); o[...,2]=o[...,2]*(1-wl)+b2*wl; o[...,2]=np.minimum(o[...,2],np.where(o[...,2]>o[...,0]*1.02,o[...,2],o[...,1]*.95))
    k=wl*np.clip((68-cv2.GaussianBlur(l,(0,0),2.5))/22,0,1); o=o*(1-k[...,None])+(o@LUM)[...,None]*np.array([.98,1.,1.0],np.float32)*k[...,None]       # openings
    cs=P(c1([(397,566),(414,572),(420,602),(440,620),(430,631),(406,614),(394,590)]),1.2)[...,None]; o=o*(1-cs)+(o@LUM)[...,None]*np.array([1.06,1.,.9],np.float32)*.86*cs
    # far left roof slope hidden by the tower: far right slope reflected
    A=cv2.getAffineTransform(np.float32(c2([(745,182),(1034,418),(745,332)])),np.float32(c1([(279,702),(18,928),(279,850)]))); fm=P(c1([(279,704),(279,850),(20,926),(60,890)]),.8)*(1-P(c1([(0,600),(66,760),(82,828),(84,850),(62,880),(24,926),(0,926)]),.8)); fm2=fm*(1-P(c1([(280,700),(280,850),(20,926),(84,860),(191,828)]),.8)*0)
    o=o*(1-fm2[...,None])+cv2.warpAffine(o,A,(sh[1],sh[0]),flags=cv2.INTER_CUBIC)*fm2[...,None]
    # old tower behind the left roof removed
    tw=P(c1([(0,-40),(500,-40),(500,520),(421,560),(418,543),(411,540),(384,533),(359,524),(322,572),(334,590),(332,640),(322,668),(303,690),(279,704),(66,888),(84,850),(80,845),(84,830),(70,810),(70,560),(0,560)]),.7)
    al=np.maximum(al*(1-tw),(fm>.5)*fm)
    return np.clip(calm(despill(o)),0,255),al,a0

PAD=260
def tower():
    a1=load(1);a2=load(2);al1=key(a1);al2=key(a2);a1=bleed(a1,al1);a2=bleed(a2,al2); TW=(720,PAD+620)
    base=np.zeros((TW[1],TW[0],4),np.float32); q=np.dstack([a1,al1*255])[0:620,1130-40:1130-40+720]; base[PAD:PAD+620]=q            # x offset 40
    T=lambda p:[(x+40,y+PAD) for x,y in p]
    s=np.float32(c1([(252,362),(358,395),(228,428),(398,370),(197,303),(198,470),(397,525)])); d=np.float32(T([(370,108),(471,148),(349,172),(509,123),(311,33),(311,205),(511,280)]))
    M=np.linalg.lstsq(np.c_[s,np.ones(len(s))],d,rcond=None)[0].T; 
    src=np.dstack([a2,al2*255]); cr=cv2.warpAffine(src,M.astype(np.float32),TW,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    ax=T([(311,0)])[0][0]; k=223/215
    F=np.float32([[-1/k,0,ax+ax/k],[0,1,0]]); ml=cv2.warpAffine(cr,F,TW,flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
    # dial of the left face not mirrored
    r=T([(370,108),(471,148),(471,29.5),(367,-18)]); l=[(ax-(x-ax)*k,y) for x,y in r]; H=H4([r[0],r[1],r[2],r[3]],[l[1],l[0],l[3],l[2]])
    sh=(TW[1],TW[0]); dl=poly([(l[0][0]-4,l[0][1]-4),(l[1][0]+5,l[1][1]-5),(l[2][0]+5,l[2][1]+7),(l[3][0]-4,l[3][1]+6)],sh,.7)
    dw=cv2.warpPerspective(cr,H,TW,flags=cv2.INTER_CUBIC); 
    right=(np.mgrid[0:sh[0],0:sh[1]][1]>=ax).astype(np.float32); mb=cv2.warpAffine(base,F,TW,flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); base=mb*(1-right[...,None])+base*right[...,None]; crown=ml*(1-right[...,None])+cr*right[...,None]
    crown=crown*(1-dl[...,None])+dw*dl[...,None]
    seam=T([(-40,125),(125,125),(127,160),(262,112),(272,45),(350,45),(356,112),(490,160),(494,125),(700,125),(700,-300),(-40,-300)]); sm=poly(seam,sh,1.2)[...,None]
    return base,crown,sm,(ax,sh)
def lit_tower():
    b,c,sm,(ax,sh)=tower(); X=np.mgrid[0:sh[0],0:sh[1]][1]; R=np.clip((X-ax)/2+.5,0,1).astype(np.float32); one=np.ones(sh,np.float32)
    # masts of both halves removed
    for m in (c,): m[:PAD-185+4,:,3]*=0; m[:PAD-150,:,3]*=(np.abs(X-ax)[:PAD-150]<36)|(np.abs(X-ax)[:PAD-150]>60); 
    f=lambda q,m,t,k,z: neutral(gain(q,m,t,mm=m*z,r=1.45,knee=150),one,k); Y=np.mgrid[0:sh[0],0:sh[1]][0]; zl=((Y>PAD+230)&(Y<PAD+560)&(X>140)&(X<555)).astype(np.float32); zc=((Y>PAD-120)&(Y<PAD+0)&(X>140)&(X<555)).astype(np.float32)
    def two(q,tl,tr,kl,kr,z): l=f(q,1-R,tl,kl,z); r=f(q,R,tr,kr,z); return l*(1-R[...,None])+r*R[...,None]
    solid=lambda q:q[...,3]>250
    lo=two(np.where(solid(b)[...,None],b[...,:3],0),(128,83,69),(138,89,74),.6,.6,zl); cr=two(np.where(solid(c)[...,None],c[...,:3],0),(128,83,69),(138,89,74),.6,.6,zc)
    lo=np.where(solid(b)[...,None],lo,lo); o=cr*sm+lo*(1-sm); a=(c[...,3:]*sm+b[...,3:]*(1-sm))[...,0]
    Tq=lambda p:poly([(x+40,y+PAD) for x,y in p],sh,1.0); k=223/215; rp=[(368,-22),(475,28),(475,151),(367,109)]
    pl=np.maximum(Tq(rp),Tq([(311-(x-311)*k,y) for x,y in rp]))[...,None]; l=(o@LUM)[...,None]; kk=np.clip((cv2.GaussianBlur(l[...,0],(0,0),.7)-92)/28,0,1)[...,None]; dk=l*(.62+.56*kk)*np.array([1.02,1.0,.95],np.float32); o=o*(1-pl)+dk*pl
    i=ndi.distance_transform_edt(a<250,return_distances=False,return_indices=True); e=a<250; o[e]=o[i[0],i[1]][e]
    return np.dstack([calm(despill(o)),a])

W,Hh=1672,941
def warp(rgba,s,x0,y0,X0,Y0,flip=False):
    """premultiplied resample; source point (X0,Y0) goes to canvas (x0,y0)"""
    p=rgba.astype(np.float32).copy(); p[...,:3]*=p[...,3:]/255
    if flip: p=p[:,::-1].copy(); X0=p.shape[1]-1-X0
    if s<1: p=cv2.GaussianBlur(p,(0,0),.42/s*.95 if s<.8 else .35)
    o=cv2.warpAffine(p,np.float32([[s,0,x0-s*X0],[0,s,y0-s*Y0]]),(W,Hh),flags=cv2.INTER_CUBIC); a=np.clip(o[...,3:],0,255); return np.dstack([np.clip(o[...,:3]/np.maximum(a/255,1e-3),0,255),a])
def over(d,s):
    a=s[...,3:]/255; b=d[...,3:]/255; oa=a+b*(1-a); c=(s[...,:3]*a+d[...,:3]*b*(1-a))/np.maximum(oa,1e-4); return np.dstack([c,oa*255])
def houses():
    A=lambda n:np.array(Image.open(ROOT/n/'terrain_far.png').convert('RGBA'))
    w=A('wroclaw-ratusz'); p=A('poznan-ratusz'); p[:,:1050]=0
    # holes left by the street lamps of the source square
    s=(p[...,3]>128).astype(np.uint8); f=cv2.morphologyEx(np.pad(s,60,mode='edge'),cv2.MORPH_CLOSE,np.ones((45,45),np.uint8))[60:-60,60:-60]; ys=np.arange(Hh)[:,None]; f=np.where(ys>560,f,s); f[s>0]=1
    b=np.array(Image.open(ROOT/'poznan-ratusz/base_reference.png').convert('RGBA')); p=np.where(((f>0)&(s==0))[...,None],b,p); e=(f>0)&(s==0); p=np.where(cv2.dilate(e.astype(np.uint8),np.ones((3,3),np.uint8))[...,None]>0,b,p); p[:,:1050]=0
    wl=w.copy(); wl[:,600:]=0; wr=w.copy(); wr[:,:1000]=0
    o=np.zeros((Hh,W,4),np.float32)
    o=over(o,warp(wl,.70,186,858,0,836)); o=over(o,warp(wr,.75,-2,858,1671,836,True)); o=over(o,warp(p,.62,1674,858,1671,868))
    return o
def compose():
    h,al,a0=hall(); h[:1378 if 0 else None]*=1.0; t=lit_tower(); S=.5596
    # tower continued below the row covered by the source roofs
    r=np.arange(t.shape[0]+120); rr=np.where(r>800,800+(r-800)*.0+((r-800)%3)*1.0,r).astype(int); t=t[np.clip(rr,0,t.shape[0]-1)]; ax=351
    tw=warp(t,.44,808,42,ax,80); tw[430:]=0
    Y=np.mgrid[0:h.shape[0],0:h.shape[1]][0]; X=np.mgrid[0:h.shape[0],0:h.shape[1]][1]; base=np.where(X<1345,1379+(X-398)*(1409-1379)/947.,1409-(X-1345)*(1409-1379)/990.); 
    lampfeet=poly(c1([(30,1300),(52,1300),(52,1352),(32,1352)]),h.shape[:2],.8)+poly(c1([(390,1290),(414,1290),(414,1366),(390,1366)]),h.shape[:2],.8)
    wall=np.clip(base-Y+1,0,1)*al; gr=((Y>=base)|((Y>1381)&((X<398)|(X>2334))))*(Y>1380)*1.
    h=h*(1+.07*np.clip(base-Y,0,1))[...,None]
    H=warp(np.dstack([h,np.clip(wall*((X>360)&(X<2360))*(1-0*gr),0,1)*255]),S,830,870,1345,1412)
    g=warp(np.dstack([h,np.where(Y>1383,255,0)]),S,830,870,1345,1412); c=g[...,:3]; x0,x1=79,1614
    yy=np.arange(Hh)*1.; yy=np.where(yy>880,880+(yy-880)*55/60.,yy); c=cv2.remap(c.astype(np.float32),np.tile(np.arange(W,dtype=np.float32),(Hh,1)),np.repeat(yy[:,None].astype(np.float32),W,1),cv2.INTER_CUBIC)

    e=np.arange(W)*1.; u=np.clip((e-x0-3)/45,0,1)[None,:,None]; v=np.clip((x1-3-e)/45,0,1)[None,:,None]; c=c*np.minimum(u,v)+np.roll(c,-190,1)*(1-u)+np.roll(c,190,1)*(1-v)
    k=np.roll(c,-30,0); e2=np.maximum(np.clip((225-e)/20,0,1),np.clip((e-1400)/20,0,1))[None,:,None]*np.clip((884-np.arange(Hh))/6,0,1)[:,None,None]; c=c*(1-e2)+k*e2; e3=np.maximum(np.clip((292-e)/8,0,1),np.clip((e-1396)/8,0,1))[None,:,None]*np.clip((866-np.arange(Hh))/4,0,1)[:,None,None]; c=c*(1-e3)+np.roll(c,-16,0)*e3; c[849:857]=c[865:857:-1]
    m=np.zeros((Hh,W),np.float32); m[855:]=1; l=c@LUM; lo=lambda q:cv2.GaussianBlur(q*m,(0,0),sigmaX=45,sigmaY=5)/np.maximum(cv2.GaussianBlur(m,(0,0),sigmaX=45,sigmaY=5),1e-3)
    ga=(np.linspace(0,1,Hh)*0+1)[:,None]*106/np.maximum(lo(l),8); l2=l*ga; q=(c/np.maximum(l,3)[...,None]*.35+.65*np.array([1.03,1.0,.955]))*l2[...,None]
    tk=lo((q@LUM)); q=q*1.0
    top=853.0; GA=np.zeros((Hh,W),np.float32); GA[852:]=1
    # contact shade at the walls
    b=np.interp(np.arange(W),[0,300,830,1384,W],[852,852.4,869,852.4,852]); yy=np.arange(Hh)[:,None]; sh=1-.45*np.exp(-np.clip(yy-b,0,None)/2.2)*((np.arange(W)>298)&(np.arange(W)<1386)); q=q*sh[...,None]
    G=np.dstack([np.clip(q,0,255),GA*255])
    mast=np.zeros((Hh,W,4),np.float32)
    im=Image.new('L',(W*6,Hh*6)); d=ImageDraw.Draw(im); d.rectangle([(808-.7)*6,16*6,(808+.7)*6,46*6],fill=255); d.ellipse([(808-2.4)*6,25*6,(808+2.4)*6,29.8*6],fill=255); d.polygon([(808*6,17*6),(815*6,18.6*6),(808*6,20.4*6)],fill=255); mast[...,3]=np.asarray(im.resize((W,Hh),Image.BOX)); mast[...,:3]=(66,70,70)
    return houses(),mast,tw,H,G

def build():
    """returns RGBA master and the hard ownership map: 1 far, 2 town hall, 3 square"""
    far,ma,tw,hl,gr=compose(); o=np.zeros((Hh,W,4),np.float32)
    for l in (far,gr,ma,tw,hl): o=over(o,l)
    a=o[...,3]/255; a=np.where(a<.06,0,np.where(a>.97,1,a)); lab,n=ndi.label(a>0,np.ones((3,3))); sz=ndi.sum(a>0,lab,range(1,n+1)); a[(lab>0)&(lab!=int(np.argmax(sz))+1)]=0
    main=np.maximum.reduce([ma[...,3],tw[...,3],hl[...,3]])>102; own=np.where(main,2,np.where(gr[...,3]>127,3,1)); arch_only=(far[...,3]<16)&(gr[...,3]<16); own[arch_only]=2; own[a==0]=0
    rgb=o[...,:3].copy(); i=ndi.distance_transform_edt(a<.9,return_distances=False,return_indices=True); e=(a>0)&(a<.9); rgb[e]=.35*rgb[e]+.65*rgb[i[0],i[1]][e]
    m=np.dstack([rgb,a*255]); m[a==0]=0; return m.round().clip(0,255).astype(np.uint8),own


if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); q=ap.parse_args(); q.out.mkdir(parents=True,exist_ok=True)
    m,_=build(); Image.fromarray(m).save(q.out/'master.png',optimize=True); al=m[...,3]; print(json.dumps({'first_visible_row':int(np.where(al.max(1)>0)[0][0]),'transparent':int((al==0).sum()),'partial':int(((al>0)&(al<255)).sum())}))

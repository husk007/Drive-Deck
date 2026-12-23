#!/usr/bin/env python3
"""Wroclaw Old Town Hall BASE V2: bounded repair of the field-batch-v1 master. Own master only: no generation, no photo pixels.

1. East front: the generated all-sandstone wall becomes the brick wall of the real building. The brick is quilted from this
   master's own south wall and laid in the perspective of the east front; windows, portal, statues and oriel stay in place.
2. Gable: brick raking bands and dark terracotta tracery over pale plaster, grey-brown pinnacles.
3. Main roof: glazed green, ochre and brown tiles in slanting bands; the tile relief is the master's own.
4. Green/magenta chroma-key residue, stray plaster marks and a hole in the roof are removed; gilt vane instead of the green flag.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W = 941, 1672
LUM=np.array([.299,.587,.114])
def area(ps,q=2):
    im=Image.new('L',(W*q,H*q));g=ImageDraw.Draw(im)
    for p in ps:g.polygon([(x*q,y*q) for x,y in p],fill=255)
    return np.array(im.resize((W,H),Image.BOX))>127
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
COPPER=[[(620,0),(690,0),(690,120),(735,232),(716,275),(596,275),(592,240),(615,160)],R(898,236,918,275)]
STONE=[[(1036,140),(1064,140),(1075,205),(1115,175),(1112,130),(1140,80),(1168,20),(1192,20),(1225,100),(1300,280),(1352,400),(1356,312),(1376,312),(1412,560),(1330,480),(1150,190),(1100,240),(1034,240)],R(770,296,792,332),R(414,400,433,470),R(404,436,420,492),R(396,468,410,510),R(280,535,296,570),R(332,505,346,520),R(570,376,596,404),R(20,522,48,552)]
def clean(a):
    al=a[...,3];c=a[...,:3];yy,xx=np.mgrid[0:H,0:W]
    lant=area([R(634,140,676,170),R(620,190,692,232)])
    hole=ndi.binary_fill_holes(al>250)&(al<255)&~lant;al[hole]=255;al[al<30]=0
    lab,n=ndi.label(al>0);sz=ndi.sum(al>0,lab,range(n+1));al[(sz<300)[lab]]=0
    lu=c@LUM;g=c[...,1]-(c[...,0]+c[...,2])/2
    # sky seen through the lantern: remaining key becomes open, its rim dark
    key=lant&(g<-22)&(c[...,2]>c[...,1]*1.25);strong=key&(g<-60);al[strong]=0
    out=al<128;near=ndi.distance_transform_edt(al>=250)
    zone=(al>0)&(yy<620)&(near<8)
    cop=area(COPPER)&~((c[...,0]>c[...,1]*1.12)&(c[...,0]-c[...,2]>25)); sto=area(STONE)
    core=(near>6)&(al==255)&(lu>45);sm=lambda v:ndi.gaussian_filter(np.where(core,v,0.),4)/np.maximum(ndi.gaussian_filter(core.astype(float),4),1e-4)
    ref=np.dstack([sm(c[...,i]) for i in range(3)]);idx=ndi.distance_transform_edt(~core,return_distances=False,return_indices=True)
    ref/=np.maximum(ref@LUM,1)[...,None];ref=ref[idx[0],idx[1]]
    ref[sto]=(1.24,.98,.62);ref[sto&(lu<75)]=(1.16,.98,.74);ref[cop]=(.84,1.07,.97)
    odd=np.maximum(np.clip(g-6,0,None),np.clip(-8-g,0,None))
    purple=(c[...,2]>c[...,1]+6)&(c[...,0]>c[...,1]+4); 
    w=np.where(zone,np.clip(odd/12+np.clip((4-near)/4,0,.7)+.6*purple,0,1),0)
    w[sto&zone]=np.maximum(w[sto&zone],.85); w[cop&(al>0)]=np.maximum(w[cop&(al>0)],np.where(g>14,.6,.3)[cop&(al>0)]);
    gold=(c[...,0]-c[...,2]>45)&(c[...,1]>c[...,2]+25)&(abs(xx-654.5)<7)&(abs(yy-50)<8);w[gold]=0
    ball=ndi.binary_dilation(gold,iterations=2)&~gold&(yy>42)&(yy<56)&(abs(xx-654.5)<6);ref[ball]=(1.25,.98,.45);w[ball]=.9
    w[key]=1;ref[key]=(.9,1.03,1)
    lum=np.minimum(lu,225);lum[key]=np.minimum(lum[key],40)
    a[...,:3]=c*(1-w[...,None])+lum[...,None]*ref*w[...,None]
    # leftover chroma cast in edge pixels
    c=a[...,:3];g=c[...,1]-(c[...,0]+c[...,2])/2
    hi=np.where(cop,24,8);z2=(al>0)&(near<10)&(yy<620)|cop&(al>0);up=np.where(z2,np.clip(g-hi,0,None),0);c[...,1]-=up
    dn=np.where(z2&~cop&(c[...,2]>c[...,1]),np.clip(-6-g,0,None),0);c[...,2]-=dn*1.4;c[...,0]-=dn*.6
    return a


def soft(ps,q=6):
    im=Image.new('L',(W*q,H*q));g=ImageDraw.Draw(im)
    for p in ps:g.polygon([(x*q,y*q) for x,y in p],fill=255)
    return np.array(im.resize((W,H),Image.BOX))/255.
WALL=[[(1002,505),(1013,500),(1024,503),(1031,492),(1031,476.5),(1130,488),(1166,492.5),(1240,502),(1249,504),(1265,506.5),(1352,518.5),(1395.5,525),(1395.5,834),(1280,834.5),(1155,835.5),(935,836.5),(935,819),(946,819),(946,803),(935,803),(935,787),(946,787),(946,767),(935,767),(935,748),(946,748),(946,732),(968,732),(977,718),(986,703),(1007,692),(1009,678),(1012,672),(1003,661),(1003,634),(1009,629),(1003,624),(1003,532),(1008,526),(1003,520)]]
TRIM=[
 [(1006,676),(1067,682),(1067,687),(1006,681)],[(1120,682),(1158,686),(1158,691),(1120,688)],[(1270,692),(1288,694),(1288,699),(1270,698)],[(1330,695),(1396,700),(1396,704.5),(1330,701)],
 [(1040,474),(1036.5,480),(1034,500),(1025,511),(1026,532),(1029.5,534),(1029.5,600),(1024,602),(1029,612),(1033,628),(1038,631),(1043,628),(1048,612),(1058,602),(1054.5,598),(1054,532),(1056,512),(1047,502),(1045,480)],
 [(1061.5,640),(1066,635),(1066,535),(1068,519),(1075,508),(1085,499),(1093,494.5),(1102,500),(1113,511),(1121,526),(1125.5,543),(1125.5,637),(1130,646),(1119.5,647),(1119.5,690),(1067,688),(1066,646)],
 [(1066.5,700),(1122,702.5),(1122,781),(1121,793.5),(1069,793),(1066.5,781)],
 [(986.5,735.5),(1022,735.5),(1022,792.5),(986.5,792.5)],[(1080.5,819.5),(1110.5,819.5),(1110.5,848),(1080.5,848)],
 [(1155,480),(1149,500),(1141,522),(1142,543),(1144,546),(1144,605),(1142,611),(1149,622),(1153,638),(1160,638),(1165,626),(1176,611.5),(1170,605),(1169,545),(1173,524),(1163,512),(1160,484)],
 [(1163,634),(1157,644),(1161,652),(1156,662),(1156,735),(1150.5,738),(1154,750),(1157,756),(1157,803),(1154.5,806),(1154.5,850),(1279,850),(1279,806),(1274,803),(1274,757),(1280,742),(1276,735),(1271.5,717),(1272,660),(1270,645),(1268,625),(1262,625),(1259,650),(1259,690),(1250,683),(1240,663),(1234,650),(1222,640),(1220,606),(1211,606),(1210,640),(1200,648),(1192,656),(1182,672),(1175,690),(1171,690),(1172,655),(1168,642)],
 [(1181.5,648),(1183,640),(1181,556),(1183,537),(1190,523),(1199,513),(1208,507.5),(1218,512.5),(1229,523),(1236,539),(1239,560),(1238.5,640),(1246,652.5),(1230,653),(1206,651)],
 [(1264,501),(1259,512),(1258,530),(1252,538),(1252,555),(1255,556),(1256,615),(1253,620.5),(1260,632),(1261,652),(1272,652),(1274,635),(1283,620.5),(1278,615),(1278.5,540),(1272,530),(1268,510)],
 [(1281.5,655.5),(1283,650),(1282,572),(1282,549),(1287,536),(1295,526),(1303.5,520.5),(1313,528),(1322,540),(1328.5,555),(1331,570),(1331,650),(1336,661.5),(1332,662),(1331,701),(1285,698),(1285,658)],
 [(1286,707.5),(1304,707),(1331,712.5),(1332,796),(1289,795.5),(1286,780)],[(1354.5,745.5),(1380.5,747.5),(1380.5,792),(1354.5,791)],
 [(1349.5,512),(1365,514),(1364.5,535),(1369.5,548),(1369.5,568),(1368,625),(1374,630.5),(1366,642),(1361,655),(1356,656),(1350,642),(1344,630),(1347,625),(1346,565),(1342.5,561),(1343,547),(1350,538)]]
def lamp4():
    c=1397;P=[(678,1.5),(682,1.5),(683,4),(686,4.5),(688,3.5),(691,6),(694,8),(695,14),(698,13),(700,11.5),(718,8),(719,8),(724,3),(727,3),(727.5,8.5),(730.5,8.5),(732,4),(737,2.5),(780,2.8),(784,3.5),(792,3.5),(798,5),(802,5),(806,3.5),(809,5),(813,8),(815,6.5),(842,8.5),(846,9.5),(846,11),(852,11)]
    cx=lambda y:1394+(y-678)*(5/174)
    return [(cx(y)+w,y) for y,w in P]+[(cx(y)-w,y) for y,w in P[::-1]]
def quilt(srcs,Hq,Wq,seed=7,bh=28,bw=26,ov=9):
    r=np.random.default_rng(seed);out=np.zeros((Hq+bh,Wq+bw,3));wt=np.zeros((Hq+bh,Wq+bw))
    for y in range(0,Hq,bh-ov):
        for x in range(0,Wq,bw-ov):
            best=None;t=out[y:y+bh,x:x+bw];k=wt[y:y+bh,x:x+bw]>0
            for _ in range(260):
                s=srcs[r.integers(len(srcs))];i=r.integers(s.shape[0]-bh+1);j=r.integers(s.shape[1]-bw+1);b=s[i:i+bh,j:j+bw]
                if r.random()<.5:b=b[:,::-1]
                e=((b-t)[k]**2).mean() if k.any() else 0;
                if best is None or e<best[0]:best=(e,b)
            b=best[1];m=np.ones((bh,bw))
            if y>0 or x>0:                                # minimum-error seam, one pixel feather
                d=((b-t)**2).sum(2)
                if x>0 and k[bh//2:,:ov].any():
                    c=d[:,:ov].copy()
                    for i in range(1,bh):c[i]+=ndi.minimum_filter1d(c[i-1],3,mode='nearest')
                    p=int(c[-1].argmin())
                    for i in range(bh-1,-1,-1):
                        lo=max(0,p-1);p=lo+int(c[i][lo:p+2].argmin());m[i,:p]=0
                if y>0 and k[:ov].any():
                    c=d[:ov].copy()
                    for j in range(1,bw):c[:,j]+=ndi.minimum_filter1d(c[:,j-1],3,mode='nearest')
                    p=int(c[:,-1].argmin())
                    for j in range(bw-1,-1,-1):
                        lo=max(0,p-1);p=lo+int(c[lo:p+2,j].argmin());m[:p,j]=0
                m=np.where(k,m,1)
            out[y:y+bh,x:x+bw]=t*(1-m[...,None])+b*m[...,None];wt[y:y+bh,x:x+bw]=1
    return out[:Hq,:Wq]
def rect(a,x0,x1,v0,v1):
    v,x=np.mgrid[v0:v1,x0:x1].astype(float);y=803+(v-803)*(1+.00089*(x-704))
    return np.dstack([ndi.map_coordinates(a[...,i],[y,x],order=3) for i in range(3)])
def brick_map(a):
    T=quilt([rect(a,682,726,552,700),rect(a,781,815,540,680),rect(a,682,722,690,785)],420,520)
    T=T-ndi.gaussian_filter(T,(14,14,0))+np.array([134,79,60.])        # even tone, own grain
    yy,xx=np.mgrid[0:H,0:W].astype(float);s=1-.153*(xx-1031)/366
    v=803+(yy-803)/s-440;k=.153/366;u=np.log(1/np.clip(1-k*(xx-1031),.1,3))/k+110
    u=np.clip(u,0,519)
    return np.dstack([ndi.map_coordinates(T[...,i],[np.clip(v,0,419),u],order=3,mode='nearest') for i in range(3)])
def facade(a):
    c=a[...,:3];L=c@LUM;B=brick_map(a)
    trim=soft(TRIM);lamp=ndi.binary_dilation(area([lamp4()],4),iterations=1)
    p4=area([lamp4()],4);rim=lamp&~ndi.binary_erosion(p4,iterations=2);lamp=lamp&~rim|rim&(L<108);m=soft(WALL)*(1-trim)*(~lamp)
    # contact shade beside the trims and broad light of the original wall
    k=m>.98;G=lambda s:ndi.gaussian_filter(np.where(k,np.clip(L,60,235),0.),s)/np.maximum(ndi.gaussian_filter(k.astype(float),s),1e-3)
    sh=np.clip(G(2.2)/165,.45,1.05)*.75+np.clip(G(12)/165,.7,1.08)*.25
    dist=ndi.distance_transform_edt(trim<.5);yy=np.mgrid[0:H,0:W][0]
    top=np.interp(np.arange(W),[1001,1031,1130,1166,1240,1265,1352,1397],[498,477,488,492.5,502,506.5,518.5,526])
    sh*=1-.38*np.exp(-np.clip(yy-top[None],0,None)/4.5);sh*=1-.22*np.exp(-dist/1.6)
    a[...,:3]=c*(1-m[...,None])+B*sh[...,None]*1.08*m[...,None]
    # stone trims: greyer sandstone than the generated ochre
    t=np.clip(soft(TRIM)*soft(WALL+[R(1140,800,1290,850)]),0,1)*(~lamp)*(c[...,0]>c[...,2]*1.3);g=a[...,:3]@LUM
    a[...,:3]=a[...,:3]*(1-.45*t[...,None])+(g[...,None]*np.array([1.09,.99,.85]))*(.45*t[...,None])
    return a,B


LE=[(1187,100),(1182,109),(1160.5,154.5),(1139,202),(1107,268.5),(1074.5,341.6),(1049,400),(1031.5,456),(1031,463)]
RE=[(1190,104),(1193,114),(1203.5,137),(1225,195),(1244,238),(1262,279),(1287,333),(1309,378),(1332.6,432),(1358,492),(1362,506)]
BASE=[(1352,503),(1250,488.5),(1250,378),(1200,362),(1151,350),(1149,476),(1090,469),(1035,461)]
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def gable(a,B):
    c=a[...,:3];L=c@LUM;yy,xx=np.mgrid[0:H,0:W]
    tri=soft([LE[::-1]+RE+BASE])*(1-soft([R(1179,334,1204,364)]))*(1-soft([[(1181,90),(1193,90),(1193,112),(1187,109),(1182,112)]]))
    l=np.interp(yy[:,0],[p[1] for p in LE],[p[0] for p in LE]);r=np.interp(yy[:,0],[p[1] for p in RE],[p[0] for p in RE])
    wd=np.interp(yy[:,0],[104,150,460],[3,12,15]);d=np.minimum((xx-l[:,None]),(r[:,None]-xx))
    rake=1-ss(d,wd[:,None]-1,wd[:,None]+1);
    mu=ndi.uniform_filter(L,5);sd=np.sqrt(np.maximum(ndi.uniform_filter(L*L,5)-mu*mu,0))
    loc=ndi.gaussian_filter(ndi.maximum_filter(np.where(tri>.5,L,0),9),4)
    q=ss(L/np.maximum(loc,1),.66,.80);disk=np.hypot(*np.mgrid[-2:3,-2:3])<2.3
    keep=ndi.binary_dilation(ndi.binary_opening(q>.5,disk),disk)                 # thin moulding highlights are tracery, not plaster
    p=q*ndi.gaussian_filter(keep.astype(float),.6)*(1-rake)
    cream=(np.clip(L/178,0,1.16)**.8*212)[...,None]*np.array([1.115,.997,.67])
    dark=(L*.62)[...,None]*np.array([1.5,.86,.68])
    rk=(np.clip(L/165,.35,1.15)[...,None]*B*.95)
    n=cream*p[...,None]+dark*(1-p[...,None]);n=n*(1-rake[...,None])+rk*rake[...,None]
    a[...,:3]=c*(1-tri[...,None])+n*tri[...,None]
    # weathered dark terracotta pinnacles outside the triangle
    out=soft([[(984,340),(1000,310),(1010,262),(1035,262),(1036,140),(1065,140),(1070,232),(1088,190),(1112,175),(1110,130),(1130,130),(1138,80),(1165,110),(1168,15),(1192,15),(1200,100),(1225,105),(1262,235),(1300,290),(1330,345),(1345,395),(1354,312),(1376,312),(1388,440),(1402,455),(1405,520),(1395.5,521),(1352,512),(1352,500),(1034,461),(1030,476),(1018,474),(984,455)]])*(1-tri)
    c=a[...,:3];L=c@LUM;cop=ndi.gaussian_filter((c[...,1]>c[...,0]).astype(float),1)>.5
    pin=soft(PINS)*(1-tri);ra=ndi.gaussian_filter(c[...,0],1.5)/np.maximum(ndi.gaussian_filter(c[...,1],1.5),1);tile=ra>1.42
    w=np.maximum(out*(~tile)*(xx>1150),pin)*(1-soft([CLOCK]))*.8*(~cop);a[...,:3]=c*(1-w[...,None])+(L*.76)[...,None]*np.array([1.1,.99,.86])*w[...,None]
    return a,tile
CLOCK=[(1148,346),(1200,360),(1254,374),(1256,494),(1200,492),(1148,482)]
PINS=[[(990,318),(1000,318),(1005,360),(1006,400),(1020,405),(1014,474),(982,468),(984,405),(988,360)],[(1016,262),(1030,262),(1031,340),(1040,356),(1036,478),(1012,470),(1010,355),(1015,340)],[(1042,140),(1058,140),(1061,290),(1070,300),(1066,380),(1050,460),(1034,460),(1038,380),(1036,300),(1042,290)],[(1067,240),(1081,240),(1083,318),(1092,325),(1072,370),(1062,335)],[(1088,190),(1103,190),(1105,272),(1112,278),(1092,330),(1080,325),(1082,282)],[(1114,133),(1129,133),(1131,215),(1139,222),(1112,290),(1105,272),(1105,228)],[(1136,80),(1175,80),(1175,125),(1140,220),(1128,210),(1130,180),(1136,150)]]
ROOF=[[(493,440),(560,410),(640,384),(720,353),(780,325),(860,290),(920,260),(990,228),(1045,202),(1118,168),(1140,158),(1140,215),(1100,290),(1070,340),(1030,400),(984,440),(900,470),(842,471),(818,479),(660,517),(560,548),(452,578),(515,458)]]
NOT=[[(780,296),(792,346),(870,367.5),(856,420),(808,480),(757,500),(757,432),(750,430),(764,390),(777,330)],[(660,392),(666,420),(716,432),(705,470),(670,518),(651,518),(651,476),(644,472),(658,422)],[(568,436),(572,376),(600,376),(598,400),(588,404)],[(933,364),(966,376),(982,404),(990,470),(955,470),(944,400)]]
def roof(a,tile):
    c=a[...,:3];L=c@LUM;yy,xx=np.mgrid[0:H,0:W].astype(float)
    op=ndi.binary_opening(tile|(L<45),iterations=1);raw=c[...,0]/np.maximum(c[...,1],1)
    tt=op|ndi.binary_dilation(op,iterations=2)&(raw>1.24)&(c[...,0]>c[...,2]*1.3)
    m=soft(ROOF)*(1-soft(NOT+PINS))*np.maximum(tt,ndi.gaussian_filter(tt.astype(float),.7))
    rg=np.interp(xx,[493,560,720,860,1045,1140],[440,411,353,290,202,158]);ev=578-.27*(xx-455)
    t=np.clip((yy-rg)/(ev-rg),0,1.3);U=56000/(xx+306)
    row=np.floor(t*46);ph=(U+row/46*4.2)
    r=np.random.default_rng(3).random((80,4000));j=np.clip((U*9).astype(int),0,3999);rr=r[np.clip(row,0,79).astype(int),j]
    f=(ph+.34*(rr-.5))%1
    P=np.array([[1.20,1.0,.56],[.97,1.05,.76],[1.12,.96,.76]]);G=np.array([1.0,.84,.70])
    k=np.select([f<.34,f<.68],[0,1],2)
    col=P[k]*(G[k]*(.9+.2*rr))[...,None];col=np.dstack([ndi.gaussian_filter(col[...,i],.6) for i in range(3)])
    n=np.clip(L*1.02,0,215)[...,None]*col;w=(m*.86)[...,None]
    a[...,:3]=c*(1-w)+n*w;return a

def spots(a):
    c=a[...,:3];al=a[...,3];L=c@LUM;g=c[...,1]-(c[...,0]+c[...,2])/2
    z=area([R(1152,116,1168,148),R(1340,436,1366,458),R(1384,488,1396,508)]);kk=z&((g<-14)&(c[...,2]>c[...,1]*1.12)|(L<9)&area([R(1152,116,1168,148)]))
    al[z&(g<-38)|kk&(L<9)]=0;w=kk&(al>0);c[w]=np.minimum(L[w],95)[:,None]*np.array([1.18,.98,.72])
    # stray plaster marks on the tower corner and the dormer; hole in the roof
    chip=area([R(632,340,650,372),R(777,403,790,426)])&(c[...,0]-c[...,2]<78)&(L>138);chip=ndi.binary_dilation(chip,iterations=1)
    c[chip]=(84+(L[chip]-120)*.22)[:,None]*np.array([1.62,.87,.62])
    hole=soft([[(508,545),(512,524),(526,518),(547,502),(552,508),(536,532),(528,546)]]);hole=ndi.gaussian_filter(hole,.8)[...,None]
    c[:]=c*(1-hole)+ndi.shift(c,(17,-42,0),order=1)*hole
def finish(a,a0):
    c=a[...,:3];L=c@LUM;ra=ndi.gaussian_filter(c[...,0],1.2)/np.maximum(ndi.gaussian_filter(c[...,1],1.2),1)
    o=soft([[(842,470),(910,452),(985,468),(1002,484),(1004,520),(1013,672),(985,705),(966,732),(946,732),(946,837),(888,837),(888,732),(846,690),(838,676),(846,640),(838,600),(842,548)]])*(ra<1.48)*(c[...,0]>c[...,2]*1.25)
    o=ndi.gaussian_filter(o,.6);w=(o*.42)[...,None];a[...,:3]=c*(1-w)+L[...,None]*np.array([1.09,.99,.85])*w
    # vane
    Q=8;im=Image.new('RGBA',(40*Q,40*Q));g=ImageDraw.Draw(im);P=lambda *p:[((x-635)*Q,(y-18)*Q) for x,y in p]
    a[:43,630:680]=0;iron=(62,64,58,255);gold=(196,156,72,255)
    g.rectangle(P((654.1,29),(655.3,46)),fill=iron);g.ellipse(P((653.2,27),(656.2,30)),fill=gold)
    g.polygon(P((655.3,31.5),(664,32.3),(661.6,34.2),(664.4,36.4),(655.3,36.8)),fill=gold);g.line(P((656,34.2),(661,34.3)),fill=(120,92,44,255),width=5)
    r=np.array(im).astype(float);r[...,:3]*=r[...,3:]/255;r=r.reshape(40,Q,40,Q,4).mean((1,3));al=r[...,3:]/255
    t=a[18:58,635:675];da=t[...,3:]/255;o=al+da*(1-al);t[...,:3]=np.where(o>0,(r[...,:3]+t[...,:3]*da*(1-al))/np.maximum(o,1e-6),0);t[...,3:]=o*255
    a[...,3][a[...,3]<6]=0;a[...,3][a[...,3]>250]=255;a[a[...,3]==0]=0
    return a
def build(m):
    a=m.astype(float);clean(a);spots(a);a0=a.copy();a,B=facade(a);a,t=gable(a,B);roof(a,t);return finish(a,a0).round().clip(0,255).astype(np.uint8)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    o = build(np.array(im)); Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))

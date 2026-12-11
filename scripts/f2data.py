import cv2, numpy as np, json
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely import affinity
im=cv2.imread('/tmp/key2/f2.png',0)
im2=im.copy(); im2[im2<30]=255   # drop pure-black annotation arrows and text
b=(im2<200).astype(np.uint8)*255
k=lambda w,h: np.ones((h,w),np.uint8)
c=cv2.morphologyEx(b,cv2.MORPH_CLOSE,k(5,5))
Hm=cv2.morphologyEx(c,cv2.MORPH_OPEN,k(40,5)); Vm=cv2.morphologyEx(c,cv2.MORPH_OPEN,k(5,40))
Hm[1925:]=0;Vm[1925:]=0
exec(open('f2walls.py').read().split('def rects')[1].join(['def rects','']) if False else '')
def rects(m,horiz):
    if not horiz: m=m.T
    out=[];open_={}
    for y in range(m.shape[0]):
        row=m[y]>0;d=np.diff(np.r_[0,row.astype(np.int8),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0]
        cur={}
        for a,cc in zip(s,e):
            key=(a//3,cc//3);hit=None
            for kk in list(open_):
                if abs(kk[0]-key[0])<=1 and abs(kk[1]-key[1])<=1: hit=kk;break
            if hit: cur[hit]=open_.pop(hit)
            else: cur[key]=[a,cc,y]
        for kk,(a,cc,y0) in open_.items(): out.append((a,y0,cc,y))
        open_=cur
    for kk,(a,cc,y0) in open_.items(): out.append((a,y0,cc,m.shape[0]))
    if not horiz: out=[(y0,a,y1,cc) for (a,y0,cc,y1) in out]
    return out
R=[r for r in rects(Hm,True)+rects(Vm,False) if min(r[2]-r[0],r[3]-r[1])>=5 and max(r[2]-r[0],r[3]-r[1])>=70 and min(r[2]-r[0],r[3]-r[1])<=30]
PXM=55.6; X0,Y0=36,45
tf=lambda g: affinity.affine_transform(g,[1/PXM,0,0,1/PXM,-X0/PXM-0.12,-Y0/PXM-0.12])
R.append((1490,1512,1500,1840))
walls=unary_union([box(*r) for r in R]).simplify(2)
def polys(g):
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.area<1: continue
        r=lambda c:[[round(x,3),round(y,3)] for x,y in list(c.coords)[:-1]]
        out.append([r(p.exterior)]+[r(h) for h in p.interiors])
    return out
floor=box(36,45,3067,1919)
ROOMS={ # name: rect px, colour
 'FDLC':((50,50,600,450),'#e9c9b8'),'Modes':((50,462,600,1137),'#cfd8ee'),'Storage':((50,1137,600,1287),'#e3ddd0'),
 'The VV 03':((50,1287,462,1512),'#f0cfd6'),'The VV 02':((50,1587,250,1900),'#e8d4f0'),'The VV 01':((262,1587,462,1812),'#dcd3ea'),
 'S&M':((612,487,1150,1350),'#cfe3d6'),'Makoto':((470,1350,1150,1900),'#f1dfa8'),'Hunter':((895,62,1155,412),'#c8dfe8'),
 'L.S.D':((1162,50,1600,475),'#d9e4c4'),'Transit':((1600,50,2012,475),'#ead7c0'),'Flowers':((2012,50,2412,475),'#f0cfd6'),
 "Men's Restroom":((2562,50,3055,212),'#dfe3e8'),"Women's Restroom":((2562,237,3055,412),'#ece0e6'),
 'MAD Arts Cine-Lounge':((2412,412,3055,775),'#e6e2d6'),'The McGuire Compound':((1487,575,2212,1112),'#cfe6c8'),
 'Control Room':((1162,587,1475,1137),'#e8dcc8'),'RV Studio':((1162,1150,1475,1337),'#c9d4bd'),'MG Corridor':((1162,1425,1475,1487),'#e6e2d6'),
 'Storage ':((1162,1500,1362,1862),'#e3ddd0'),'Limbic':((1500,1125,2075,1425),'#c8dfe8'),'Akiko':((1500,1525,1875,1830),'#f3e2c2'),
 'Burr':((1937,1525,2412,1850),'#d6d3cc'),'The Vault':((2412,1025,3055,1812),'#d9d8d4'),
}
m=lambda x,y:[round((x-X0)/PXM-0.12,3),round((y-Y0)/PXM-0.12,3)]
rooms=[]
for n,(r,col) in ROOMS.items():
    x0,y0,x1,y1=r
    rooms.append({"n":n.strip(),"poly":[m(x0,y0),m(x1,y0),m(x1,y1),m(x0,y1)],"rect":m(x0,y0)+m(x1,y1),"c":col})
for n,(x,y) in {'Fire Stair (North)':(700,90),'Fire Stair (South)':(500,1850),'Elevator':(870,735),'Stair':(2400,1020)}.items():
    p=m(x,y);rooms.append({"n":n,"x":p[0],"z":p[1]})
d={"walls":polys(tf(walls)),"floor":polys(tf(floor)),"rooms":rooms}
json.dump(d,open('/tmp/viewer/data_f2.json','w'),separators=(',',':'))
print(len(d['walls']), tf(floor).bounds)
vis=cv2.cvtColor((im//3+170).astype(np.uint8),cv2.COLOR_GRAY2BGR);ov=vis.copy()
for n,(r,col) in ROOMS.items():
    cc=tuple(max(0,int(col[i:i+2],16)-70) for i in (5,3,1));cv2.rectangle(ov,r[:2],r[2:],cc,-1)
for x0,y0,x1,y1 in R: cv2.rectangle(ov,(x0,y0),(x1,y1),(0,0,255),-1)
vis=cv2.addWeighted(ov,0.6,vis,0.4,0)
cv2.imwrite('f2_rooms.png',cv2.resize(vis,None,fx=0.4,fy=0.4,interpolation=cv2.INTER_AREA))

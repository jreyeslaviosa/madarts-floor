import cv2, numpy as np, json
from shapely.geometry import box
from shapely.ops import unary_union
im=cv2.imread('/tmp/img-000.jpg',0)
b=(im<140).astype(np.uint8)*255
k=lambda w,h: np.ones((h,w),np.uint8)
H=cv2.morphologyEx(b,cv2.MORPH_OPEN,k(45,1)); V=cv2.morphologyEx(b,cv2.MORPH_OPEN,k(1,45))
Hw=cv2.morphologyEx(cv2.morphologyEx(H,cv2.MORPH_CLOSE,k(1,26)),cv2.MORPH_OPEN,k(40,9))
Vw=cv2.morphologyEx(cv2.morphologyEx(V,cv2.MORPH_CLOSE,k(26,1)),cv2.MORPH_OPEN,k(9,40))
X0,X1,Y0,Y1=2190,6700,380,4470
def rects(m,horiz):
    m=m.copy(); m[:Y0]=0; m[Y1:]=0; m[:,:X0]=0; m[:,X1:]=0
    m[4340:,6500:]=0  # logo
    if not horiz: m=m.T
    out=[]; open_={}
    for y in range(m.shape[0]):
        row=m[y]>0
        d=np.diff(np.r_[0,row.astype(np.int8),0]); s=np.where(d==1)[0]; e=np.where(d==-1)[0]
        cur={}
        for a,c in zip(s,e):
            # snap to 4px to merge jitter
            key=(int(round(a/4)),int(round(c/4)))
            hit=None
            for kk in list(open_):
                if abs(kk[0]-key[0])<=1 and abs(kk[1]-key[1])<=1: hit=kk;break
            if hit: cur[hit]=open_.pop(hit)
            else: cur[key]=[a,c,y]
        for kk,(a,c,y0) in open_.items(): out.append((a,y0,c,y))
        open_=cur
    for kk,(a,c,y0) in open_.items(): out.append((a,y0,c,m.shape[0]))
    if not horiz: out=[(y0,a,y1,c) for (a,y0,c,y1) in out]
    return out
R=[]
for r in rects(Hw,True)+rects(Vw,False):
    x0,y0,x1,y1=r; w,h=x1-x0,y1-y0
    if min(w,h)<8 or max(w,h)<40: continue
    if min(w,h)>38: continue
    R.append(r)
print(len(R))
json.dump([list(map(int,r)) for r in R],open('rects.json','w'))
U=unary_union([box(*r) for r in R]).simplify(3)
print(U.geom_type, len(getattr(U,'geoms',[U])))
import pickle; pickle.dump(U,open('walls.pkl','wb'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(16,15),dpi=80)
for g in getattr(U,'geoms',[U]):
    xs,ys=g.exterior.xy; ax.fill(xs,ys,color='k')
ax.set_xlim(X0-50,X1+50); ax.set_ylim(Y1+50,Y0-50); ax.set_aspect('equal')
ax.set_xticks(range(2200,6800,200)); ax.set_yticks(range(400,4500,200)); ax.grid(alpha=.4); plt.xticks(rotation=90)
plt.tight_layout(); plt.savefig('walls_px.png')

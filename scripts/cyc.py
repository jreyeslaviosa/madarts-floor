import math, json, numpy as np
S=0.3048/25; OX,OY=2200,395
m=lambda px,py:((px-OX)*S,(py-OY)*S)
W,_=m(4777,0); E,_=m(5588,0); _,N=m(0,430); _,So=m(0,815)
H=3.5; R=1.0; Rc=1.6; inset=0.015
W+=inset;E-=inset;N+=inset
# plan path with inward normals: west side up, NW arc, north, NE arc, east side down
pts=[]
def line(a,b,n,steps):
    for i in range(steps):
        t=i/steps; pts.append(((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),n))
def arc(c,a0,a1,steps):
    for i in range(steps):
        a=a0+(a1-a0)*i/steps; p=(c[0]+Rc*math.cos(a),c[1]+Rc*math.sin(a)); pts.append((p,(-math.cos(a),-math.sin(a))))
line((W,So),(W,N+Rc),(1,0),4)
arc((W+Rc,N+Rc),math.pi,1.5*math.pi,12)
line((W+Rc,N),(E-Rc,N),(0,1),8)
arc((E-Rc,N+Rc),1.5*math.pi,2*math.pi,12)
line((E,N+Rc),(E,So),(-1,0),4)
pts.append(((E,So),(-1,0)))
prof=[(R-R*math.sin(t),R-R*math.cos(t)) for t in np.linspace(0,math.pi/2,10)]+[(0,H)]
V=[];F=[]
for (p,n) in pts:
    for off,y in prof: V.append((round(p[0]+n[0]*off,4),round(y,4),round(p[1]+n[1]*off,4)))
P=len(prof)
for i in range(len(pts)-1):
    for j in range(P-1):
        a=i*P+j;b=a+1;c=a+P;d=c+1
        F+= [(a,c,b),(b,c,d)]
# check orientation: normal of first quad should point inward (+x on west side)
v=np.array(V);f=F[0];nrm=np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])
if nrm[0]<0: F=[(a,c,b) for a,b,c in F]
json.dump({"v":[c for p in V for c in p],"f":[i for t in F for i in t]},open('cyc.json','w'))
# append to OBJ (rewrite cyc object if present)
obj=open('dania_f1.obj').read()
if '\no cyc_cove' in obj: obj=obj[:obj.index('\no cyc_cove')]+'\n'
nv=sum(1 for l in obj.splitlines() if l.startswith('v '))
out=['o cyc_cove','usemtl cyc']+[f'v {x} {y} {z}' for x,y,z in V]+[f'f {a+nv+1} {b+nv+1} {c+nv+1}' for a,b,c in F]
open('dania_f1.obj','w').write(obj.rstrip('\n')+'\n'+'\n'.join(out)+'\n')
mtl=open('dania_f1.mtl').read()
if 'newmtl cyc' not in mtl: open('dania_f1.mtl','w').write(mtl+'newmtl cyc\nKd 0.98 0.98 0.98\n')
print(len(V),len(F),W,E,N,So)

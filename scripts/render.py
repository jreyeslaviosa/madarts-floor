import trimesh, numpy as np, json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sc=trimesh.load('dania_f1.obj',force='scene')
cols={'wall':(.93,.93,.91),'door':(.9,.5,.2),'floor':(.6,.6,.63),'courtyard':(.5,.68,.45)}
L=np.array([0.4,0.8,-0.45]); L/=np.linalg.norm(L)
fig=plt.figure(figsize=(16,11),dpi=110); ax=fig.add_subplot(111,projection='3d',computed_zorder=False)
for name,g in sc.geometry.items():
    key=[k for k in cols if name.startswith(k)][0]
    v=g.vertices; f=g.faces; tri=v[f]
    n=g.face_normals; sh=0.45+0.55*np.clip(n@L,0,1)
    c=np.array(cols[key])[None]*sh[:,None]
    # plot coords: X=x, Y=-z (north up), Z=y
    P=tri[:,:,[0,2,1]].copy(); P[:,:,1]*=-1
    pc=Poly3DCollection(P,facecolors=np.c_[c,np.ones(len(c))],edgecolors='none',zorder=0 if key in('floor','courtyard') else 1)
    ax.add_collection3d(pc)
rooms=json.load(open('dania_f1_rooms.json'))['rooms']
for r in rooms:
    if r['name'] not in ('Stair (North)','Stair (East)','Existing Elevator','Stairs',"Men's","Women's","Men's Bath","Women's Bath",'Hallway','Control Room'):
        ax.text(r['x'],-r['z'],4.5,r['name'],fontsize=7,ha='center',zorder=5)
ax.set_xlim(0,55); ax.set_ylim(-52,3); ax.set_zlim(0,20); ax.set_box_aspect((55,55,20))
ax.view_init(elev=38,azim=-62); ax.set_axis_off()
plt.tight_layout(); plt.savefig('/tmp/work/preview_3d.png',bbox_inches='tight',facecolor='white')

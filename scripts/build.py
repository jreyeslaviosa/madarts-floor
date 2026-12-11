import json, pickle, numpy as np, trimesh
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
PX_FT=25.0; FT=0.3048; S=FT/PX_FT
OX,OY=2200,395
H=3.5  # ceiling height given by Jaime
R=json.load(open('rects.json'))
import math
from shapely.geometry import LineString
def keep(r):
    x0,y0,x1,y1=r; cx,cy=(x0+x1)/2,(y0+y1)/2
    if max(x1-x0,y1-y0)<60: return False          # sinks, toilets, small fixtures
    for a,b,c,d in DROP:
        if a<=cx<=c and b<=cy<=d: return False
    return True
DROP=[(6090,2990,6175,3045)]  # block in women's bath doorway
def arc(cx,cy,r,a0,a1,n=12): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
CURVES=[ [(3658,3480)]+arc(3558,3650,100,0,90)+[(3500,3758)],        # Green Room SE corner
         [(2400,3442)]+arc(2533,3542,100,-90,0)+[(2633,3675)],        # office NE corner (west)
         [(3500,3883)]+arc(3583,3958,75,-90,0)+[(3658,4060)] ]        # room NE corner south of Green Room
curv=[LineString(c).buffer(8,cap_style=2,join_style=2) for c in CURVES]
walls=unary_union([box(*r) for r in R if keep(r)]+curv).simplify(3)
ohd=unary_union([box(3825,625,3847,1290),box(3062,2020,3082,2330),box(5688,955,5708,1190)])
walls=walls.difference(ohd.buffer(1))
# v3 (2026-12-11): Jaime asked to remove the MAD Offices block (SW, incl. the unnamed 'Green Room').
# Keep the restrooms just south of Storage; close the cut with a boundary wall.
OFF=box(2150,3005,3664,4520).difference(box(3090,2990,3664,3335))
walls=walls.difference(OFF)
CLOSE=[box(2200,2995,3104,3009),box(3090,2995,3104,3336),box(3090,3322,3680,3336),box(3664,3322,3680,4470)]
walls=unary_union([walls]+CLOSE).simplify(3)
import pickle; pickle.dump((walls,ohd),open('walls_px.pkl','wb'))
floor=Polygon([(2200,395),(6550,395),(6550,2620),(6640,2620),(6640,3010),(5180,3010),(5180,4470),(2200,4470)]).difference(box(2150,3009,3672,4520).difference(box(3090,2990,3672,3329)))
court=box(5180,3010,6640,4470)
def tf(g):  # px -> meters, x east, z south
    from shapely import affinity
    return affinity.affine_transform(g,[S,0,0,S,-OX*S,-OY*S])
def ext(g,h,z0=0):
    ms=[]
    for p in getattr(g,'geoms',[g]):
        if p.area<1e-4: continue
        m=trimesh.creation.extrude_polygon(p,h); m.apply_translation([0,0,z0]); ms.append(m)
    m=trimesh.util.concatenate(ms)
    # to Y-up: (x, y_plan, z) -> (x, z, y_plan)
    m.vertices=m.vertices[:,[0,2,1]]; m.faces=m.faces[:,[0,2,1]]
    m.merge_vertices(); return m
parts={'walls':(ext(tf(walls),H),'wall'),
       'overhead_doors':(ext(tf(ohd),H*0.85),'door'),
       'floor':(ext(tf(floor),0.1,-0.1),'floor'),
       'courtyard':(ext(tf(court),0.05,-0.05),'courtyard')}
out=['# MAD Arts Dania - Floor 1, v1 traced from MK2a exhibit marketing plan (1/8"=1\'-0")','# units: meters, Y up, X east, Z south, origin = NW building corner','mtllib dania_f1.mtl']
vo=1
for name,(m,mat) in parts.items():
    out.append(f'o {name}'); out.append(f'usemtl {mat}')
    out+= [f'v {x:.4f} {y:.4f} {z:.4f}' for x,y,z in m.vertices]
    out+= [f'f {a+vo} {b+vo} {c+vo}' for a,b,c in m.faces]
    vo+=len(m.vertices)
    print(name,len(m.vertices),len(m.faces),m.bounds.round(2).tolist())
open('dania_f1.obj','w').write('\n'.join(out)+'\n')
open('dania_f1.mtl','w').write('''newmtl wall
Kd 0.92 0.92 0.90
newmtl door
Kd 0.85 0.45 0.20
newmtl floor
Kd 0.55 0.55 0.58
newmtl courtyard
Kd 0.45 0.62 0.40
''')
rooms=[("Core","Theater Sound Gallery",2600,900,"33' x 44'"),("Bad Space Gallery","Bad Space Gallery",3440,830,"31' x 38'"),("Welcome Center","Event Lobby",4250,850,"34' x 37'"),
("Cyc Wall","Cyc Wall",5100,620,None),("Woodshop","Fabrication Shop",6100,1150,None),("Departure Gallery","Main Gallery",5100,1700,"36'/73' x 66'/103'"),("Rain Room","Rain Drops Gallery",4130,2050,"10'/16' x 30'/34'"),
("Stairs","(locked stair in Rain Drops)",3950,2470,None),("MAD Labs","MAD Labs",2600,2150,"33'/37' x 59'"),("JR Gallery","MAD Labs Gallery",3390,2350,"27' x 56'"),("Storage","(south end of MAD Labs Gallery)",3390,2880,None),
("Hallway","Hallway Gallery (no name on new key)",4150,2900,None),("Women's","Existing Women's",3170,3100,None),
("Men's","Existing Men's",3380,3250,None),("Stone Gallery","NFT Gallery",4200,3400,"26' x 53'"),("DC Room","DC Room",4800,3600,"26' x 23'"),("Kitchen","Break Room",6080,2300,None),
("Men's Bath","Men's Bath #1",6000,2500,None),("Women's Bath","Women's Bath #1",6000,2950,None),("Stair (North)","Stair (North)",3700,480,None),("Control Room",None,3430,530,None),("Control Room",None,2990,1420,None),("Stair (East)","Stair (East)",6440,1800,None),("Existing Elevator","Existing Elevator",3400,1450,None),("MAD Yard","Courtyard",5900,4300,"56' x 56'")]
json.dump({"units":"meters","axes":"x east, y up, z south","wall_height_m":round(H,3),"wall_height_note":"3.5 m ceiling height confirmed by Jaime, applied everywhere",
 "room_names_source":"MAD_Arts_Dania_Room_Name_Key.pdf (left drawing)","rooms":[{"name":n,"old_name":o,"x":round((x-OX)*S,2),"z":round((y-OY)*S,2),"plan_dims":d} for n,o,x,y,d in rooms]},open('dania_f1_rooms.json','w'),indent=1)

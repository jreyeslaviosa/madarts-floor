import json, pickle
from shapely.geometry import Polygon, box
S=0.3048/25; OX,OY=2200,395
R={ # name: (polygon px, main rect px for label/camera, colour)
 'Core':([ (2215,410),(3045,410),(3045,1510),(2215,1510)],(2215,410,3045,1510),'#e9c9b8'),
 'Bad Space Gallery':([(3070,655),(3825,655),(3825,1500),(3070,1500)],(3070,655,3825,1500),'#cfd8ee'),
 'Welcome Center':([(3850,590),(4735,590),(4735,1500),(3850,1500)],(3850,590,4735,1500),'#f1dfa8'),
 'Cyc Wall':([(4770,410),(5600,410),(5600,820),(4770,820)],(4770,410,5600,820),'#dcd3ea'),
 'Departure Gallery':([(4770,820),(5680,820),(5680,2980),(4800,2980),(4800,2640),(4300,2640),(4300,1500),(4770,1500)],(4800,840,5680,2960),'#cfe3d6'),
 'Rain Room':([(3850,1500),(4300,1500),(4300,2500),(3850,2500)],(3850,1500,4300,2500),'#c8dfe8'),
 'Hallway':([(3670,1520),(3840,1520),(3840,2640),(4800,2640),(4800,3000),(3670,3000)],(3840,2640,4800,3000),'#e6e2d6'),
 'MAD Labs':([(2215,1530),(3110,1530),(3110,2990),(2215,2990)],(2215,1530,3110,2990),'#d9e4c4'),
 'JR Gallery':([(3130,1680),(3655,1680),(3655,2700),(3130,2700)],(3130,1680,3655,2700),'#f0cfd6'),
 'Storage':([(3130,2700),(3655,2700),(3655,2985),(3130,2985)],(3130,2700,3655,2985),'#e3ddd0'),
 'Stone Gallery':([(3700,3030),(4480,3030),(4480,4460),(3700,4460)],(3700,3030,4480,4460),'#d6d3cc'),
 'DC Room':([(4500,3320),(5160,3320),(5160,3990),(4500,3990)],(4500,3320,5160,3990),'#e8d4f0'),
 'Green Room':([(3110,3330),(3650,3330),(3650,3760),(3110,3760)],(3110,3330,3650,3760),'#cfe6c8'),
 'MAD Offices':([(2215,3440),(2630,3440),(2630,3760),(2215,3760)],(2215,3440,2630,3760),'#e8dcc8'),
 'Woodshop':([(5720,410),(6540,410),(6540,1710),(5720,1710)],(5720,410,6540,1710),'#ead7c0'),
 'Kitchen':([(5720,1720),(6540,1720),(6540,2580),(5720,2580)],(5720,1850,6380,2580),'#f3e2c2'),
 "Men's Bath":([(5850,2585),(6300,2585),(6300,2690),(5850,2690)],(5850,2585,6300,2690),'#dfe3e8'),
 "Women's Bath":([(5850,2730),(6300,2730),(6300,3000),(5850,3000)],(5850,2730,6300,3000),'#ece0e6'),
 'MAD Yard':([(5180,3010),(6640,3010),(6640,4470),(5180,4470)],(5180,3010,6640,4470),'#c9d4bd'),
}
m=lambda x,y:[round((x-OX)*S,3),round((y-OY)*S,3)]
d=json.load(open('/tmp/viewer/data.json'))
minor=[r for r in d['rooms'] if r['n'] in ("Stair (North)","Stair (East)","Existing Elevator","Stairs","Control Room","Men's","Women's")]
rooms=[]
for n,(poly,rect,col) in R.items():
    x0,y0,x1,y1=rect
    rooms.append({"n":n,"poly":[m(*p) for p in poly],"rect":m(x0,y0)+m(x1,y1),"c":col})
for r in minor: rooms.append({"n":r['n'],"x":r['x'],"z":r['z']})
d['rooms']=rooms
json.dump(d,open('/tmp/viewer/data.json','w'),separators=(',',':'))
# update rooms file too
rj=json.load(open('dania_f1_rooms.json'))
for r in rj['rooms']:
    if r['name'] in R:
        poly=R[r['name']][0]; c=Polygon(poly).centroid
        r['x'],r['z']=m(c.x,c.y); r['outline_xz']=[m(*p) for p in poly]
json.dump(rj,open('dania_f1_rooms.json','w'),indent=1)
# overlay check
import cv2,numpy as np
src=cv2.imread('/tmp/img-000.jpg',0)[350:4500,2150:6750]
vis=cv2.cvtColor((src//2+127).astype(np.uint8),cv2.COLOR_GRAY2BGR);ov=vis.copy()
for n,(poly,rect,col) in R.items():
    c=tuple(int(col[i:i+2],16) for i in (5,3,1))
    c=tuple(max(0,v-60) for v in c)
    cv2.fillPoly(ov,[np.array(poly)-[2150,350]],c)
    cv2.putText(ov,n,((rect[0]+rect[2])//2-2150-100,(rect[1]+rect[3])//2-350),0,1.6,(0,0,0),3)
vis=cv2.addWeighted(ov,0.55,vis,0.45,0)
cv2.imwrite('rooms_check.png',cv2.resize(vis,None,fx=0.3,fy=0.3,interpolation=cv2.INTER_AREA))

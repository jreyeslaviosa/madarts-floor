import cv2, numpy as np, pickle
walls,ohd=pickle.load(open('walls_px.pkl','rb'))
src=cv2.imread('/tmp/img-000.jpg',0)[350:4500,2150:6750]
vis=cv2.cvtColor((src//2+127).astype(np.uint8),cv2.COLOR_GRAY2BGR); ov=vis.copy()
for g,col in ((walls,(40,40,220)),(ohd,(0,140,255))):
    for p in getattr(g,'geoms',[g]):
        pts=(np.array(p.exterior.coords)-[2150,350]).astype(np.int32)
        cv2.fillPoly(ov,[pts],col)
        for h in p.interiors: cv2.fillPoly(ov,[(np.array(h.coords)-[2150,350]).astype(np.int32)],(255,255,255))
vis=cv2.addWeighted(ov,0.75,vis,0.25,0)
cv2.imwrite('trace_overlay.png',cv2.resize(vis,None,fx=0.4,fy=0.4,interpolation=cv2.INTER_AREA))
cv2.imwrite('sw_check.png',cv2.resize(vis[3000:4150,0:1700],None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA))

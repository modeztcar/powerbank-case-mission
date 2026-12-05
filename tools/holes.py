import trimesh,numpy as np
from shapely.geometry import Point,Polygon
Y0,Y1=24.96,29.96
centres=[(-20.0,13.93),(20.0,13.33)]
OLD=10.8; PITCH=20.5; HOLE=2.8   # M2.5 clearance
def ext(poly,y0,y1):
    p=trimesh.creation.extrude_polygon(poly,y1-y0)
    p.apply_transform(np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0],[0,0,0,1]],float))
    if p.volume<0: p.invert()
    return p
case=trimesh.load('v2_case.stl')
fill=[];cut=[]
for cx,cz in centres:
    for s in (-1,1):
        x=cx+s*OLD
        fill.append(trimesh.creation.box(bounds=[[x-2.3,Y0,cz-1.8],[x+2.3,Y1,cz+1.8]]))
        cut.append(ext(Point(cx+s*PITCH/2,cz).buffer(HOLE/2,48),Y0-1,Y1+1))
new=trimesh.boolean.union([case]+fill,engine='manifold')
new=trimesh.boolean.difference([new]+cut,engine='manifold')
print('watertight',new.is_watertight,round(new.volume,1))
new.export('v3_case.stl')
cover=trimesh.load('../cad/source/100w_scrn_xt_original.stl').split(only_watertight=False)[0]
trimesh.util.concatenate([cover,new]).export('v3_all.stl')
# check: hole edges vs body cutout (half width 8.05)
print('gap hole->body cutout mm', round(PITCH/2-HOLE/2-8.05,2))

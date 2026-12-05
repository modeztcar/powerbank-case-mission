import sys,trimesh,numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
src,out=sys.argv[1],sys.argv[2]
m=trimesh.load(src);parts=m.split(only_watertight=False)
cover,case=parts[0],parts[3]
Y0,Y1=24.96,29.96          # back wall inner/outer face
# connector params (XT60E-M, typical): body 15.6x8.2, chamfer 2.0 on one short side
BW,BH,CH,CL=15.6,8.2,2.0,0.25   # CL = clearance per side
SLOT_C,SLOT_HALF,SD=21.6/2,1.0/2,3.2  # slot centre ±10.8, length +-0.5, M3 clearance
centres={'L':(-20.0,13.93),'R':(20.0,13.33)}
def ext(poly,y0,y1):
    # polygon in XZ -> extrude along +Y
    p=trimesh.creation.extrude_polygon(poly,y1-y0)  # along +z in local
    T=np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0],[0,0,0,1]],float)  # local(x,y,z)->(x, z, y)
    p.apply_transform(T)
    if p.volume<0: p.invert()
    return p
def body_profile(cx,cz):
    w,h,c=BW/2+CL,BH/2+CL,CH
    # chamfers on -x side (matches original D orientation)
    pts=[(-w+c,-h),(w,-h),(w,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
    return Polygon([(cx+x,cz+z) for x,z in pts])
def slot(cx,cz):
    a=Point(cx-SLOT_HALF,cz).buffer(SD/2,32);b=Point(cx+SLOT_HALF,cz).buffer(SD/2,32)
    return unary_union([a,b]).convex_hull
new=case
# 1) fill old openings
fill=[]
for k,(cx,cz) in centres.items():
    fill.append(trimesh.creation.box(bounds=[[cx-10.6,Y0,cz-6.8],[cx+10.6,Y1,cz+6.8]]))
new=trimesh.boolean.union([new]+fill,engine='manifold')
# 2) cut new openings + screw slots
cuts=[]
for k,(cx,cz) in centres.items():
    cuts.append(ext(body_profile(cx,cz),Y0-1,Y1+1))
    for s in (-1,1): cuts.append(ext(slot(cx+s*SLOT_C,cz),Y0-1,Y1+1))
new=trimesh.boolean.difference([new]+cuts,engine='manifold')
print('case ok',new.is_watertight,round(case.volume),round(new.volume))
new.export(out+'_case.stl')
trimesh.util.concatenate([cover,new]).export(out+'_all.stl')
# dummy connector for visualisation (flange inside the wall)
def xt60e(cx,cz):
    body=ext(body_profile(cx,cz).buffer(-CL,join_style=2),Y0-2.5-6.0,Y1+2.0)  # nose sticks ~2 mm out
    ear=trimesh.creation.box(bounds=[[cx-13.55,Y0-2.5,cz-6.05],[cx+13.55,Y0,cz+6.05]])
    holes=[ext(Point(cx+s*SLOT_C,cz).buffer(1.6,24),Y0-3,Y0+1) for s in (-1,1)]
    return trimesh.boolean.difference([trimesh.boolean.union([body,ear],engine='manifold')]+holes,engine='manifold')
trimesh.util.concatenate([xt60e(*c) for c in centres.values()]).export(out+'_xt60e_dummy.stl')

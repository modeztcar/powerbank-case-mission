import sys,json,base64,trimesh,numpy as np
from shapely.geometry import Polygon,Point
sys.path.insert(0,'.')
Y0,Y1=24.96,29.96
centres=[(-20.0,13.93),(20.0,13.33)]
SC=10.25
def ext(poly,y0,y1):
    p=trimesh.creation.extrude_polygon(poly,y1-y0)
    p.apply_transform(np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0],[0,0,0,1]],float))
    if p.volume<0: p.invert()
    return p
def dprof(cx,cz,w=15.6,h=8.2,c=2.0):
    w/=2;h/=2
    return Polygon([(cx+x,cz+z) for x,z in [(-w+c,-h),(w,-h),(w,h),(-w+c,h),(-w,h-c),(-w,-h+c)]])
def cyl_y(x,z,r,y0,y1,sec=24):
    return ext(Point(x,z).buffer(r,sec),y0,y1)
U=lambda ms:trimesh.boolean.union(ms,engine='manifold')
D=lambda a,b:trimesh.boolean.difference([a]+b,engine='manifold')
housing=[];contacts=[];screws=[];nuts=[];wires_r=[];wires_b=[];shrink=[]
for cx,cz in centres:
    nose=ext(dprof(cx,cz,15.5,8.1),Y0-2.5,Y1+1.5)
    nose=D(nose,[ext(dprof(cx,cz,13.1,6.0,1.4),Y0,Y1+1.6)])   # mating cavity
    ear=trimesh.creation.box(bounds=[[cx-13.5,Y0-3.0,cz-4.3],[cx+13.5,Y0,cz+4.3]])
    rear=ext(dprof(cx,cz,15.5,8.1),Y0-5.5,Y0-2.5)
    h=U([nose,ear,rear])
    h=D(h,[cyl_y(cx+s*SC,cz,1.35,Y0-4,Y0+1) for s in (-1,1)])
    pk=[]
    for s in (-1,1):
        q=trimesh.creation.cylinder(radius=2.98,height=2.2,sections=6);q.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]));q.apply_translation([cx+s*SC,Y0-3.0+0.9,cz]);pk.append(q)
    h=D(h,pk)
    housing.append(h)
    for s in (-1,1):
        px=cx+s*3.6
        contacts.append(U([cyl_y(px,cz,1.75,Y0-9.5,Y0-5.5),cyl_y(px,cz,1.0,Y0-5.5,Y1)]))
        screws.append(U([cyl_y(cx+s*SC,cz,2.25,Y1,Y1+1.8),cyl_y(cx+s*SC,cz,1.25,Y1-8,Y1+0.5)]))
        n=trimesh.creation.cylinder(radius=2.89,height=2.0,sections=6)
        n.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        n.apply_translation([cx+s*SC,Y0-3.0+1.0,cz])
        nuts.append(D(n,[cyl_y(cx+s*SC,cz,1.25,Y0-5,Y0)]))
        # wire: heat shrink 10 mm straight, then bend up
        yA=Y0-9.5
        shrink.append(cyl_y(px,cz,2.6,yA-8,yA+3))
        seg1=cyl_y(px,cz,1.9,yA-9,yA-8)
        seg2=trimesh.creation.cylinder(radius=1.9,height=22,sections=20);seg2.apply_translation([px,yA-9,cz+11])
        elbow=trimesh.creation.icosphere(2,1.9);elbow.apply_translation([px,yA-9,cz])
        (wires_r if s>0 else wires_b).append(U([seg1,seg2,elbow]))
case=trimesh.load('v3_case.stl')
def pack(ms):
    m=trimesh.util.concatenate(ms) if isinstance(ms,list) else ms
    v=m.vertices[m.faces].astype(np.float32).reshape(-1)
    return base64.b64encode(v.tobytes()).decode()
data={'case':pack(case),'housing':pack(housing),'contacts':pack(contacts),'screws':pack(screws),'nuts':pack(nuts),
      'shrink':pack(shrink),'wire_r':pack(wires_r),'wire_b':pack(wires_b)}
json.dump(data,open('viewer_data.json','w'))
trimesh.util.concatenate(housing+contacts).export('v4_xt60e.stl')
trimesh.util.concatenate(screws+nuts).export('v4_hw.stl')
print({k:len(v)//1000 for k,v in data.items()})

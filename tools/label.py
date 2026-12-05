import trimesh,numpy as np
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely.ops import unary_union
Y1=29.96; DEPTH=0.6; H=5.5; ZC=24.3
fp=FontProperties(family='DejaVu Sans',weight='bold')
def text_poly(s):
    tp=TextPath((0,0),s,size=10,prop=fp)
    polys=[]
    for verts in tp.to_polygons():
        if len(verts)>2: polys.append(Polygon(verts))
    # even-odd: holes are contained polygons
    polys.sort(key=lambda p:-p.area); out=None
    for p in polys:
        if out is None: out=p
        elif out.contains(p.representative_point()) and any(q.contains(p) for q in [out]): out=out.symmetric_difference(p)
        else: out=out.symmetric_difference(p)
    return out
def label(s,cx):
    g=text_poly(s); minx,miny,maxx,maxy=g.bounds
    k=H/(maxy-miny)
    from shapely import affinity
    g=affinity.translate(g,-(minx+maxx)/2,-(miny+maxy)/2); g=affinity.scale(g,k,k,origin=(0,0))
    # seen from outside (+y looking -y) screen-right is -x  -> x = cx - u
    g=affinity.scale(g,-1,1,origin=(0,0)); g=affinity.translate(g,cx,ZC)
    geoms=getattr(g,'geoms',[g]); ms=[]
    for p in geoms:
        m=trimesh.creation.extrude_polygon(p,DEPTH+1)
        m.apply_transform(np.array([[1,0,0,0],[0,0,1,Y1-DEPTH],[0,1,0,0],[0,0,0,1]],float))
        if m.volume<0: m.invert()
        ms.append(m)
    return ms,g.bounds
case=trimesh.load('v1_case.stl')
cuts=[]
for s,cx in [('BAT',20.0),('IN',-20.0)]:
    ms,b=label(s,cx); cuts+=ms; print(s,'bounds x/z',np.round(b,2))
new=trimesh.boolean.difference([case]+cuts,engine='manifold')
print('watertight',new.is_watertight,round(case.volume,1),round(new.volume,1))
new.export('v2_case.stl')
cover=trimesh.load('../cad/source/100w_scrn_xt_original.stl').split(only_watertight=False)[0]
trimesh.util.concatenate([cover,new]).export('v2_all.stl')

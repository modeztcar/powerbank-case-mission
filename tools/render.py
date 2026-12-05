import sys,trimesh,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def draw(ax,mesh,color,elev,azim,alpha=1):
    t=mesh.triangles; n=mesh.face_normals
    e=np.radians(elev);a=np.radians(azim)
    light=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    sh=0.35+0.65*np.clip(n@light,0,1)
    c=np.array(matplotlib.colors.to_rgb(color))
    pc=Poly3DCollection(t,facecolors=np.c_[np.outer(sh,c),np.full(len(t),alpha)],linewidths=0)
    ax.add_collection3d(pc)
def scene(meshes,out,views,title=''):
    fig=plt.figure(figsize=(6*len(views),6))
    allb=np.vstack([m.bounds for m,_ in meshes])
    lo,hi=allb.min(0),allb.max(0); c=(lo+hi)/2; r=(hi-lo).max()/2
    for i,(el,az) in enumerate(views):
        ax=fig.add_subplot(1,len(views),i+1,projection='3d')
        for m,col in meshes: draw(ax,m,col,el,az)
        ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r)
        ax.view_init(el,az);ax.set_box_aspect((1,1,1));ax.set_xlabel('X');ax.set_ylabel('Y');ax.set_zlabel('Z')
        ax.set_title(f'elev {el} azim {az}')
    fig.suptitle(title);fig.tight_layout();fig.savefig(out,dpi=90)
if __name__=='__main__':
    m=trimesh.load(sys.argv[1]);parts=m.split(only_watertight=False)
    cols=['#7aa6d6','#e07b39','#e0b339','#8fbf6a']
    scene([(p,cols[i]) for i,p in enumerate(parts)],sys.argv[2],[(30,-60),(30,120),(-30,-120)])

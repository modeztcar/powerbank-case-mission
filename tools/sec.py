import sys,trimesh,numpy as np,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
m=trimesh.load(sys.argv[1]);parts=m.split(only_watertight=False)
fig,axs=plt.subplots(3,4,figsize=(24,16))
# adapters: sections at several z
for k,pi in enumerate([1,2]):
    p=parts[pi]
    for j,z in enumerate([2,8,14]):
        ax=axs[k,j] if j<3 else None
        s=p.section([0,0,1],[0,0,z])
        if s is None: continue
        for e in s.discrete: ax.plot(e[:,0],e[:,1],'k-')
        ax.set_aspect('equal');ax.grid();ax.set_title(f'adapter{pi} z={z}')
    s=p.section([0,1,0],[0,p.centroid[1],0])
    ax=axs[k,3]
    for e in s.discrete: ax.plot(e[:,0],e[:,2],'k-')
    ax.set_aspect('equal');ax.grid();ax.set_title(f'adapter{pi} XZ y={p.centroid[1]:.1f}')
c=parts[3]
for j,(n,o,ij,t) in enumerate([([0,1,0],[0,-29,0],(0,2),'case front wall y=-29 XZ'),([0,1,0],[0,29,0],(0,2),'case y=29 XZ'),([0,0,1],[0,0,5],(0,1),'case z=5 XY'),([1,0,0],[0,0,0],(1,2),'case x=0 YZ')]):
    s=c.section(n,o);ax=axs[2,j]
    if s is not None:
        for e in s.discrete: ax.plot(e[:,ij[0]],e[:,ij[1]],'k-',lw=.6)
    ax.set_aspect('equal');ax.grid();ax.set_title(t)
fig.tight_layout();fig.savefig(sys.argv[2],dpi=70)

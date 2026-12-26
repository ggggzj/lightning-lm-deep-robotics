import sys,struct,numpy as np
def read(path):
    scans=[]
    poses=[]
    with open(path,'rb') as f:
        while h:=f.read(260):
            assert len(h)==260
            poses.append(np.frombuffer(h,dtype='<f8',count=32).reshape(2,4,4).transpose(0,2,1))
            n=struct.unpack_from('<I',h,256)[0]
            scans.append(np.frombuffer(f.read(12*n),'<f4').reshape(n,3))
    return np.array(poses).transpose(1,0,2,3),scans

def transform(scan,t):
    return scan@t[:3,:3].T+t[:3,3]

def world(poses,scans,step=1):
    return np.concatenate([transform(s[::step],t).astype('f') for s,t in zip(scans,poses)])

if __name__=='__main__':
    import matplotlib.pyplot as plt
    for path in sys.argv[1:]:
        poses,scans=read(path)
        print(path,len(scans),sum(map(len,scans)))
        fig,axs=plt.subplots(2,2,figsize=(12,7),gridspec_kw={'height_ratios':[4,1]},layout='constrained')
        for j,t in enumerate(poses):
            xyz=t[:,:3,3]
            print('extent',xyz.min(0),xyz.max(0),'first,final',xyz[[0,-1]])
            pts=world(t,scans,3)
            pts=pts[np.isfinite(pts).all(1)]
            ax=axs[0,j]
            bounds=np.percentile(pts[:,:2],[.1,99.9],axis=0)
            h,x,y=np.histogram2d(*pts[:,:2].T,bins=np.maximum(10,np.ceil(np.ptp(bounds,0)*4).astype(int)),range=bounds.T)
            ax.imshow(np.log1p(h.T),extent=(x[0],x[-1],y[0],y[-1]),origin='lower',cmap='Greys',vmin=0,vmax=3)
            ax.set_aspect('equal')
            ax.plot(*xyz[:,:2].T,c='tab:blue',lw=.7)
            for i,(x,y,z) in enumerate(xyz):
                if i%30==0: ax.text(x,y,str(i),color='tab:red',fontsize=7)
            ax.set_title(['LIO','graph'][j])
            axs[1,j].plot(xyz[:,2])
            axs[1,j].set(xlabel='Keyframe',ylabel='Z (m)')
        fig.savefig(path+'.png',dpi=115)

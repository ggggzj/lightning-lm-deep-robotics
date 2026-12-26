"""Generate views from map-builder inputs at save, before voxelization."""
from geomet import *
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
def display(names):
    fig,ax=plt.subplots(3,len(names),figsize=(6*len(names),12),gridspec_kw={'height_ratios':[1,1,.55]},layout='constrained',squeeze=False)
    for j,d in enumerate(names):
        poses,s,times=data(d)
        p=world(poses,s)
        x,y,z=p.T
        for k,box in enumerate([((-90,210),(-255,45)),((-35,135),(-250,-80))]):
            a=ax[k,j]
            h,xx,yy=np.histogram2d(x,y,bins=(1050,1050),range=box)
            a.imshow(np.log1p(h.T),origin='lower',extent=(*box[0],*box[1]),cmap='Greys',vmin=0,vmax=2.5)
            a.set(xlabel='X (m)',ylabel='Y (m)')
            a.set_title(['Complete route','Library facades'][k]+'  /  '+d)
            if k==0:
                from matplotlib.patches import Rectangle
                a.add_patch(Rectangle((100,-40),55,60,fill=False,ec='#cb4800',lw=1.0))
        a=ax[2,j]
        for start,end,color,label in [(0,145,'#126cac','Outbound'),(790,935,'#ef6100','Revisit')]:
            idx=np.flatnonzero((times>=start)&(times<end))
            pts=np.concatenate([transform(s[i],poses[i]) for i in idx])
            x,y,z=pts.T
            select=(x>=100)&(x<155)&(y>=-40)&(y<20)
            a.scatter(x[select],z[select],s=.075,c=color,alpha=.38,linewidths=0,rasterized=True)
        a.set(xlim=(100,155),ylim=(-9,9),xlabel='X (m)',ylabel='Z (m)',title='Upper bend, side view  /  '+d)
        a.legend(handles=[Line2D([],[],color=c,label=l) for c,l in [('#126cac','Outbound'),('#ef6100','Revisit')]],loc='lower right')
        a.grid(alpha=.2)
    fig.savefig('comparison.png',dpi=168)
if __name__=='__main__':display(sys.argv[1:])

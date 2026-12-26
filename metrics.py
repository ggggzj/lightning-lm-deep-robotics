from geomet import *
def line(x,y):
    # Estimate facade position across a broad search box, with a vote cap
    # per metre along wall. This avoids giving a single pillar undue weight.
    dx=x-x.mean()
    u=np.floor(dx-dx.min()).astype(int)
    best=-1
    for m in np.arange(-.30,.301,.003):
        r=np.round((y-m*dx)*4).astype(int)
        rmin=r.min()
        bins=np.bincount((r-rmin)*100+u,minlength=(np.ptp(r)+1)*100).reshape(-1,100)
        h=np.minimum(bins,8).sum(1)
        j=h.argmax()
        if h[j]>best:
            best=h[j];fit=(m,(j+rmin)/4)
    m,b=fit
    for eps in (.25,.2,.15,.1):
        ok=np.abs(y-(m*dx+b))<eps
        m,b=np.polyfit(dx[ok],y[ok],1)
    return m,b-m*x.mean(),sum(ok),len(set(u[ok]))
def evaluate(d):
    t,s,times=data(d)
    xyz=world(t,s)
    x,y,z=xyz.T
    slopes=[]
    # Equal crops in the first-keyframe frame, metres
    for tag,swap,lo,hi,bottom,top in [('N',0,12,76,-133,-107),('E',1,-194,-134,81,110),('S',0,10,71,-217,-190),('W',1,-193,-130,-25,12)]:
        u,v=(y,x) if swap else (x,y)
        mask=(u>lo)&(u<hi)&(v>bottom)&(v<top)
        m,b,n,l=line(u[mask],v[mask])
        slopes.append(np.degrees(np.arctan(m))*(-1 if swap else 1))
        print(tag, 'angle %.2f offset %.2f inliers %d spans %d'%(slopes[-1],b,n,l))
    print('corner deviations',np.round(np.abs(np.diff(slopes+[slopes[0]])),2))
    def ground(a,b):
        from collections import defaultdict
        ind=np.where((times>=a)&(times<b))[0]
        bins=defaultdict(list)
        for i in ind:
            p=transform(s[i],t[i])
            g=p[(p[:,0]>0)&(p[:,0]<155)&(p[:,1]>-40)&(p[:,1]<20)&(p[:,2]<t[i,2,3]-.2)&(p[:,2]>t[i,2,3]-1.4)]
            for xx,yy,zz in g:
                bins[int(np.floor(xx)),int(np.floor(yy))].append(zz)
        return {k:np.median(v) for k,v in bins.items() if len(v)>=5}
    g,h=ground(0,145),ground(790,935)
    diffs=np.array([(k[0],k[1],h[k]-g[k]) for k in g.keys()&h.keys()])
    if len(diffs):
        print('revisit cells, absolute dz p50/90',len(diffs),np.percentile(abs(diffs[:,2]),[50,90]))
        for x0 in range(0,151,30):
            sel=diffs[(diffs[:,0]>=x0)&(diffs[:,0]<x0+30),2]
            if len(sel):print(x0,len(sel),np.round(np.percentile(sel,[10,50,90]),2))
if __name__=='__main__':
 for d in sys.argv[1:]:
    print(d)
    evaluate(d)

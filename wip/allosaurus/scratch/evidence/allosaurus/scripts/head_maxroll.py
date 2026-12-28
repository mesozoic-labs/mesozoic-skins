# outer profile of the scanned maxilla (USNM V8335 x 0.93) set into the head of USNM 4734: rolled so that the ascending process meets the nasal; compared with my bone sections
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import numpy as np
from head_maxsections import cut,e
import head_model as M
K=.93
def prof(xm,roll):
    xs=163-(565-xm)/K; s=cut(xs); 
    P=np.vstack([s[:,0],s[:,1]]); y=-P[:,0]*K; z=(P[:,1]-e(xs))*K      # y outward, z above the tooth edge
    r=np.radians(roll); z0=0; Y=y*np.cos(r)-(z)*np.sin(r); Zz=y*np.sin(r)*0+z*np.cos(r)+ (y-np.max(y[z<20]))*np.sin(r)*0
    s2=np.stack([s[:,0],s[:,1]],1); y=-s2[:,:,0]*K; z=(s2[:,:,1]-e(xs))*K
    ys=y*np.cos(r)-z*np.sin(r); zs=z*np.cos(r)+y*np.sin(r); zs-=np.interp(0,[0,1],[0,1])
    # keep the outer tooth edge at height 0
    low=np.max(y[(z<12)&(z>-2)]) if ((z<12)&(z>-2)).any() else np.max(y); zs-=low*np.sin(r)
    return ys,zs
def outer(ys,zs,h):
    b=None
    for (y0,y1),(z0,z1) in zip(ys,zs):
        if (z0-h)*(z1-h)<=0 and z0!=z1:
            y=y0+(y1-y0)*(h-z0)/(z1-z0); b=y if b is None else max(b,y)
    return b
def table(x,h):
    p=M.S[x][1:]; z=h+M.ZE(x); b=None
    for a,c in zip(p[:-1],p[1:]):
        if (a[1]-z)*(c[1]-z)<=0 and a[1]!=c[1]: y=a[0]+(c[0]-a[0])*(z-a[1])/(c[1]-a[1]); b=y if b is None else max(b,y)
    return b
if __name__=='__main__':
    H=[4,12,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,170,180]
    for roll in (0,10.5):
        print('roll',roll); print('   x      '+' '.join('%4d'%h for h in H))
        for x in (558,550,540,528,515,490,460,430,400,370,340,310):
            ys,zs=prof(x,roll); o=[outer(ys,zs,h) for h in H]; w=max(v for v in o[:6] if v is not None); yw=M.YW(x); near=min(M.S,key=lambda a:abs(a-x))
            print('%4d scan  '%x+' '.join('   .' if v is None else '%4.0f'%(v-w+yw) for v in o))
            if near==x: print('     table '+' '.join('   .' if v is None else '%4.0f'%v for v in [table(x,h) for h in H]))

# depth and width of trunk and tail: recommended animal against the drawing of MOR 693 and the volume model of Bates et al. 2009 (both x 1.038)
import json, numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts'); import sk_recon as R
W=R.EV+'work_skel/'; o=json.load(open(W+'outlines_bates.json')); d=json.load(open(R.EV+'skeleton.json'))['outlines']
def cut(P,x):
    P=np.array(P,float); q=np.r_[P,P[:1]]; z=[]
    for a,b in zip(q[:-1],q[1:]):
        if (a[0]-x)*(b[0]-x)<0: z.append(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]))
    return (min(z),max(z)) if z else (np.nan,np.nan)
side=[k for k in o if k.endswith('side')][0]; top=[k for k in o if k.endswith('top')][0]
print(side,top); f=1.038
print('   x   | mine top bot depth halfwidth | drawing top bot depth | Bates top bot depth halfwidth')
tot=[0,0,0]
for x in np.arange(1.4,-4.9,-.2):
    s=R.station(float(x)); a=(s['top']-R.H,s['bottom']-R.H); m=cut(d['MOR693_body_side_flesh']['points'],x*1000/f); b=cut(o[side]['points'],x*1000/f); w=cut(o[top]['points'],x*1000/f)
    m=[v*f/1000 for v in m]; b=[v*f/1000 for v in b]; w=[v*f/1000 for v in w]
    print('%6.2f | %6.3f %6.3f %5.3f %5.3f | %6.3f %6.3f %5.3f | %6.3f %6.3f %5.3f %5.3f'%(x,a[0],a[1],a[0]-a[1],s['half_width'],m[1],m[0],m[1]-m[0],b[1],b[0],b[1]-b[0],(w[1]-w[0])/2))

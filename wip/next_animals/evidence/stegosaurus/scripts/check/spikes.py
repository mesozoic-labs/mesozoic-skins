# spikes: distance to each other, to plates 17-19 and to the skin (bone and horn), standing pose
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
arg=sys.argv[1:]; sys.argv=[sys.argv[0],'1']
import contact as K, numpy as np
from body import Skin,load
s,r,o=load(); SK=Skin(r,o,'outline')
def spike(q,horn,dy=0.0,scale_side=None):
    k=q['outline'].replace('_side','_living_horn') if horn else q['outline']; O=np.array((K.H if horn else K.S)['outlines'][k]['points'],float)
    d=np.array(q['direction']); d/=np.linalg.norm(d); e=np.array([1.,0,0]); e-=d*(e@d); e/=np.linalg.norm(e); n=np.cross(d,e); b=np.array(q['base'])+np.array([0,np.sign(q['base'][1])*dy,0])
    ys=np.linspace(2,O[:,1].max()-2,60); front=1 if 'front' in q['name'] else 0; X=[]; Oc=np.r_[O,O[:1]]
    for y in ys:
        c=[]
        for a,bb in zip(Oc[:-1],Oc[1:]):
            if (a[1]-y)*(bb[1]-y)<0: c.append(a[0]+(y-a[1])/(bb[1]-a[1])*(bb[0]-a[0]))
        if len(c)<2: X.append((np.nan,)*3); continue
        w=(max(c)-min(c))/2; m=(max(c)+min(c))/2; f=y/O[:,1].max(); rt=(np.interp(f,[0,.5,.7],[.66,.85,1]) if front else 1.0); X.append((m,w,w*rt))
    X=np.array(X); ok=~np.isnan(X[:,0]); return dict(name=q['name'],b=b,d=d,e=e,n=n,ys=ys[ok],m=X[ok,0],a=X[ok,1],c=X[ok,2])
def surf(p):
    t=np.linspace(0,2*np.pi,24,endpoint=False); P=[]
    for y,m,a,c in zip(p['ys'],p['m'],p['a'],p['c']): P.append(p['b']+(y*p['d']+ (m+a*np.cos(t))[:,None]*p['e']+(c*np.sin(t))[:,None]*p['n'])/1000)
    return np.concatenate(P)
def dist(p,W):
    L=(W-p['b'])*1000; y=L@p['d']; x=L@p['e']; n=L@p['n']; m=np.interp(y,p['ys'],p['m']); a=np.interp(y,p['ys'],p['a']); c=np.interp(y,p['ys'],p['c']); q=np.hypot((x-m)/a,n/c); d=(q-1)*np.minimum(a,c); end=np.maximum(np.maximum(-y,y-p['ys'][-1]),0); return np.where(end>0,np.hypot(np.maximum(d,0),end),d)
if __name__=='__main__':
    for horn in (False,True):
        for dy in (0,.005,.01,.015):
            Sp=[spike(q,horn,dy) for q in r['spikes']]; Pl={p['number']:K.plate(p,horn) for p in r['plates'] if p['number']>=16}; out=[]
            for i,j in ((0,1),(2,3),(0,2),(1,3)): out.append('%s/%s %.0f'%(Sp[i]['name'],Sp[j]['name'],dist(Sp[i],surf(Sp[j])).min()))
            for i in range(4):
                for n in (18,19):
                    W=K.world(Pl[n],(np.eye(3),np.zeros(3))); d=dist(Sp[i],W); k=np.argmin(d); out.append('%s/plate%d %.0f at z %.3f'%(Sp[i]['name'],n,d[k],W[k][2]))
            print('horn' if horn else 'bone','bases out by',dy,'; '.join(out))
    # how deep the spike stands in the skin
    for q in r['spikes'][::2]:
        p=spike(q,True); A=np.array([p['b']+y*p['d']/1000 for y in np.linspace(0,480,49)]); d,t,b,w=SK.body_out(A); k=np.argmax(d>0); print(q['name'],'axis leaves the skin after',np.linspace(0,480,49)[k],'mm at',A[k].round(3),'skin top there',t[k].round(3),'base below top',(t[0]-q['base'][2]).round(3))

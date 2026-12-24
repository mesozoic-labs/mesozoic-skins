"""Bone envelope of the posed skeleton (without plates, spikes, limbs): top, bottom, half width per station."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; import json
Z=np.load(OUT+'posed.npz'); V,F,r,p=Z['V'],Z['F'],Z['fr'],Z['part']
arm=list(PL.values())+list(SP.values()); ax=(p=='axial')&~np.isin(r,arm); hip=[0]; pel=[37,34,51,55]
ribs=[1,64,73,65,56,62,58,75,61,71,72,89,103,126,86,81,50,48,46,42,60,63,78,69,88]
def dense(m,n=400000,seed=0):
    T=V[F[m]]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(seed); k=g.choice(len(T),n,p=a/a.sum()); u=g.random((n,2)); s=np.sqrt(u[:,:1]); return (1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
A=dense(ax|np.isin(p,['skull','jaw'])); I=dense(ax&(r==0),200000); R=dense(ax&np.isin(r,ribs),200000); Pe=dense(ax&np.isin(r,pel),100000); G=dense(np.isin(p,['scapula_L','scapula_R']),100000)
rows=[]
f=lambda Q,x,w=.02:Q[np.abs(Q[:,0]-x)<w]
print('x | spine top | lowest bone | half width all (at z) | ribs: half width at z, lowest rib z | ilium half width at z | pubis/ischium lowest | scapula half width')
for x in [2.8,2.7,2.6,2.5,2.4,2.3,2.2,2.1,2.0,1.9,1.8,1.7,1.6,1.5,1.4,1.3,1.2,1.1,1.0,.9,.8,.7,.6,.5,.4,.3,.2,.1,0,-.1,-.2,-.3,-.4,-.5,-.6,-.8,-1.0,-1.2,-1.4,-1.6,-1.8,-2.0,-2.2,-2.4,-2.6,-2.8]:
    q=f(A,x); m=np.abs(q[:,1])<.06; hw=np.abs(q[:,1]); i=np.argmax(hw); s='%5.2f | %.3f | %.3f | %.3f @%.2f'%(x,q[m,2].max(),q[:,2].min(),hw[i],q[i,2]); d=dict(x=x,top=float(q[m,2].max()),low=float(q[:,2].min()),hw=float(hw[i]),hwz=float(q[i,2]))
    t=f(R,x)
    if len(t)>50:
        h=np.abs(t[:,1]); lev=[]
        for zz in (1.6,1.5,1.4,1.3,1.2,1.1,1.0,.9,.8):
            k=np.abs(t[:,2]-zz)<.03
            if k.sum()>5: lev.append((zz,round(float((np.median([h[k&(t[:,1]>0)].max() if (k&(t[:,1]>0)).any() else np.nan,h[k&(t[:,1]<0)].max() if (k&(t[:,1]<0)).any() else np.nan])) ),3)))
        d['ribs']=lev; d['riblow']=float(t[:,2].min()); s+=' | ribs %s low %.2f'%(' '.join('%.1f:%.2f'%v for v in lev),t[:,2].min())
    for nm,Q in (('ilium',I),('pub/isch',Pe),('scap',G)):
        t=f(Q,x)
        if len(t)>20: h=np.abs(t[:,1]); i=np.argmax(h); s+=' | %s hw %.3f @%.2f z %.2f..%.2f'%(nm,h[i],t[i,2],t[:,2].min(),t[:,2].max()); d[nm]=[float(h[i]),float(t[i,2]),float(t[:,2].min()),float(t[:,2].max())]
    rows.append(d); print(s)
json.dump(rows,open(OUT+'bone_envelope.json','w'))

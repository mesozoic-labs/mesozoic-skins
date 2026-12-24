"""Bony points under the skin from the standing bones (left side)."""
import numpy as np,json
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'].astype(float),z['f'],z['bone'],[str(q) for q in z['names']]
P=lambda k:v[np.unique(f[b==n.index(k)])]; r=lambda a:[round(float(q),3) for q in a]; o={}
fe,sh,hu,fa,ha,fo,sc=[P(k+'_L') for k in ('femur','shin','humerus','forearm','hand','foot','scapula')]
lo=fe[fe[:,2]<.80]; o['knee, outer knob of the thigh bone']=r(lo[lo[:,1].argmax()]); o['knee, inner knob of the thigh bone']=r(lo[lo[:,1].argmin()]); o['knee, front edge of the thigh bone']=r(lo[lo[:,0].argmax()])
hi=fe[fe[:,2]>1.2]; o['thigh bone, outer corner below the hip blade']=r(hi[hi[:,1].argmax()])
t=sh[(sh[:,2]>.5)&(sh[:,2]<.72)]; o['shin, front crest below the knee']=r(t[t[:,0].argmax()]); a=sh[sh[:,2]<.30]; o['ankle, outer knob']=r(a[a[:,1].argmax()]); o['ankle, inner knob']=r(a[a[:,1].argmin()])
for q in (.6,.5,.4,.3): s=sh[np.abs(sh[:,2]-q)<.012]; print('shin at z',q,'x',s[:,0].min().round(3),s[:,0].max().round(3),'y',s[:,1].min().round(3),s[:,1].max().round(3))
o['elbow, tip of the ulna']=r(fa[(fa[:,0]).argmin()]); o['elbow, highest point of the ulna']=r(fa[fa[:,2].argmax()]); o['upper arm, front tip of the crest']=r(hu[hu[:,0].argmax()]); o['upper arm, outermost point']=r(hu[hu[:,1].argmax()]); e=hu[hu[:,2]<.62]; o['elbow, outer knob of the upper arm bone']=r(e[e[:,1].argmax()]); o['elbow, inner knob of the upper arm bone']=r(e[e[:,1].argmin()])
w=fa[fa[:,2]<.24]; o['wrist, outer edge']=r(w[w[:,1].argmax()]); o['wrist, inner edge']=r(w[w[:,1].argmin()]); o['wrist, front edge']=r(w[w[:,0].argmax()])
o['shoulder blade, upper end as in the mount']=r(sc[sc[:,2].argmax()]); o['shoulder girdle, front corner']=r(sc[sc[:,0].argmax()]); o['shoulder girdle, innermost front edge']=r(sc[sc[:,1].argmin()]); o['shoulder girdle, lowest point']=r(sc[sc[:,2].argmin()])
o['foot, front end of the bones']=r(fo[fo[:,0].argmax()]); o['hand, front end of the bones']=r(ha[ha[:,0].argmax()])
for k,q in o.items(): print('%-45s %s'%(k,q))
json.dump(o,open(E+'work_skel/bony_points.json','w'),indent=1)

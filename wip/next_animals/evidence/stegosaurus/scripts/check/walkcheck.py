import json,numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
m=json.load(open(B+'movement.json')); w=m['recommendation']['walk']; r=np.radians
def chk(name,L,limits):
    R=np.array([q for q in w[name]['rows']],float); s,t,g,x,lift,h,a,b,k,c,pitch,toes,lean=R.T
    cl=np.cos(r(lean)); X=L[0]*np.sin(r(a))+L[1]*np.sin(r(b))+L[2]*np.sin(r(c)); Z=(L[0]*np.cos(r(a))+L[1]*np.cos(r(b))+L[2]*np.cos(r(c)))*cl
    zt=h-Z; print(name,'rows',len(R),'toe joint: x error max %.3f m; height of the toe joint minus lift: %.3f to %.3f'%(np.abs(X-x).max(),(zt-lift).min(),(zt-lift).max()))
    kk=180-np.abs(a-b); print('  knee/elbow error max %.2f deg; range knee %.0f..%.0f, upper %.0f..%.0f, lower %.0f..%.0f, lean %.1f..%.1f, hand/metatarsus against lower segment %.0f..%.0f'%(np.abs(kk-k).max(),k.min(),k.max(),a.min(),a.max(),b.min(),b.max(),lean.min(),lean.max(),(c-b).min(),(c-b).max()))
    on=g>0; dx=np.diff(x[on]); print('  on the ground share %.2f; steps on the ground per row %s (constant speed = %.4f)'%(on.mean(),np.round(np.unique(np.round(dx,3)),3),-1.15*(s[1]-s[0])),'closing: first x %.3f last x %.3f'%(x[0],x[-1]),'max lift %.3f'%lift.max())
chk('hind_leg',(0.767,0.520,0.153),None); 
for hl in (0.13,0.14,0.15): chk('fore_leg',(0.355,0.3845,hl),None)
W=np.array(w['whole_body']['rows'],float); print('loads sum',np.unique(np.round(W[:,12:16].sum(1),2)),'mean hind share %.3f'%(W[:-1,12]+W[:-1,14]).mean(),'hips z %.3f..%.3f shoulders %.3f..%.3f sway %.3f..%.3f'%(W[:,1].min(),W[:,1].max(),W[:,2].min(),W[:,2].max(),W[:,11].min(),W[:,11].max()))
print(json.dumps(m['recommendation']['masses'])[:2500])
print(json.dumps(m['recommendation']['decide'])[:3000])
print(json.dumps(m['recommendation']['named_poses'])[:5000])

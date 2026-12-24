import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r,o=load(); K=Skin(r,o,'outline')
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
def pt(pred): 
    idx=[i for i,n in enumerate(names) if pred(n)]; return v[np.unique(f[np.isin(b,idx)])]
R=pt(lambda n:'rib_D' in n or '_and_rib' in n); S=pt(lambda n:n=='scapula_L'); S2=np.vstack([S,pt(lambda n:n=='scapula_R')*[1,-1,1]])
for x in (0.95,1.0,1.05,1.10,1.15,1.20,1.25,1.30,1.38,1.45,1.5):
    line=[]
    for zz in np.arange(1.6,0.75,-.05):
        m=(abs(R[:,0]-x)<.03)&(abs(R[:,2]-zz)<.03); a=(abs(S[:,0]-x)<.03)&(abs(S[:,2]-zz)<.03)
        q=np.array([[x,0,zz]]); d,t,bb,w=K.body_out(q); sk=w[0] if bb[0]<zz<t[0] else 0
        line.append('%.2f:%s/%s/%s'%(zz,'%3d'%(1000*abs(R[m][:,1]).max()) if m.any() else '  -','%3d-%3d'%(1000*S[a][:,1].min(),1000*S[a][:,1].max()) if a.any() else '   -   ','%3d'%(1000*sk)))
    print('x',x,'(z: rib outer / blade / skin half width, mm)\n   ','  '.join(line))
hb=pt(lambda n:n=='hip_block'); d,t,bb,w=K.body_out(hb); i=np.argsort(-d)[:400]; print('hip block least cover at'); 
import collections
for q in range(0,400,60): print(hb[i[q]].round(3),round(1000*d[i[q]],1))

# do the plate feet cut into the vertebrae? and do the skin points of the table lie on the skin?
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
sys.argv=[sys.argv[0],'0']
import contact as K, numpy as np
from body import Skin,load,B
s,r,o=load(); SK=Skin(r,o,'outline')
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
vb=[i for i,n in enumerate(names) if (n[:2] in('CV','CD','D1','D2','D3','D4','D5','D6','D7','D8','D9') and 'rib' not in n.replace('D6_and_rib_R','D6')) or n in('hip_block','C1_C2_CV3','D6_and_rib_R')]
idx=np.unique(np.concatenate([f[b==i].ravel() for i in vb])); V=v[idx]
# denser: add triangle centres
C=np.concatenate([v[f[b==i]].mean(1) for i in vb]); V=np.r_[V,C]
for p in r['plates']:
    out=[]
    for dy in (0,.005,.010,.015):
        q=K.plate(p,False); sg=1 if p['side']=='left' else -1; q['b']=q['b']+np.array([0,sg*dy,0]); L=V-q['b']; x=L@q['f']*1000; y=L@q['u']*1000; n=L@q['nr']*1000
        O=q['O']; m=(np.abs(n)<60)&(x>O[:,0].min())&(x<O[:,0].max())&(y>O[:,1].min()-5)&(y<O[:,1].max()); 
        if not m.any(): out.append('none near'); continue
        ins=K.Path(O).contains_points(np.c_[x[m],y[m]]); pen=(q['th'](np.clip(y[m],0,None))-np.abs(n[m]))[ins]; out.append('%.0f'%(pen.max() if len(pen) else -99))
    q=K.plate(p,False); O=q['O']; hh=O[:,1].max(); low=O[O[:,1]<.06*hh]; 
    # skin crossing: heights along the outline where the plate leaves the skin
    W=K.world(q,(np.eye(3),np.zeros(3))); d,t,bb,w=SK.body_out(W); ins=d<0; loc=np.r_[q['P'],q['P']][ins]; top=loc[np.abs(loc[:,0])<20][:,1].max() if (np.abs(loc[:,0])<20).any() else np.nan
    print('plate %2d penetration into bone (mm, + = cuts) with base moved 0/5/10/15 mm: %s | base outline x %.0f..%.0f | skin crossing at %.0f mm, table %.0f'%(p['number'],out,low[:,0].min(),low[:,0].max(),top,p['in_the_skin_m']*1000))

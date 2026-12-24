import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r,o=load(); mode=sys.argv[1] if len(sys.argv)>1 else 'outline'; K=Skin(r,o,mode)
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
hd=r['head_stations']; hx=np.array([q['x'] for q in hd])
def head_out(P):
    g=lambda k: np.interp(P[:,0],np.r_[2.42,hx],np.r_[{'top':1.338,'bottom':1.092,'half_width':.098}[k],[q[k] for q in hd]])
    t,bb,w=g('top'),g('bottom'),g('half_width'); rr=np.sqrt(((P[:,2]-(t+bb)/2)/((t-bb)/2))**2+(P[:,1]/w)**2); return (rr-1)*np.minimum(w,(t-bb)/2)
rows=[]
for i,n in enumerate(names):
    if n.startswith('plate') or n.startswith('spike'): continue
    P=v[np.unique(f[b==i])]; 
    if len(P)==0: continue
    d,t,bb,w=K.body_out(P); 
    if any(k in n for k in('femur','shin','foot')): d=np.minimum(d,K.limb_out(P,'hind'))
    if any(k in n for k in('humerus','forearm','hand','scapula')): d=np.minimum(d,K.limb_out(P,'fore'))
    if n in('skull','jaw'): d=np.minimum(head_out(P),9)
    if P[:,0].max()>2.42 and n not in('skull','jaw'): 
        m=P[:,0]>2.42; d[m]=np.minimum(d[m],head_out(P[m]))
    out=d>0; j=np.argmax(d); rows.append((n,len(P),out.mean()*100,d.max()*1000,P[j].round(3),np.quantile(-d,.02)*1000,np.min(-d)*1000))
bad=[q for q in rows if q[2]>1 or q[3]>5]
print('bones',len(rows),'with more than 1 percent of points or 5 mm outside:',len(bad))
for q in sorted(bad,key=lambda q:-q[3]): print('%-16s n %5d  outside %5.1f %%  worst %5.0f mm at %s'%(q[0],q[1],q[2],q[3],q[4]))
print('least cover (mm) of some bones:'); 
for n in ('hip_block','skull','jaw','femur_L','shin_L','humerus_L','forearm_L','foot_L','hand_L','CD5','CD10','D5','CV8','pubis_L','ischium_L','C1_C2_CV3'):
    for q in rows:
        if q[0]==n: print('  %-10s %6.0f'%(n,q[6]),end='')
print()

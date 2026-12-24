import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r0,o=load(); fx=json.load(open(B+'work_check/fixed.json')); r=fx['rec']; o=dict(o)
for k,p in fx['outlines'].items(): o[k]=dict(points=p)
z=np.load(B+'standing_bones_checked.npz'); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
hd=r['head_stations']; hx=np.array([q['x'] for q in hd]); ex=3.2
def head_out(P):
    last=r['body_stations'][-1]; g=lambda k: np.interp(P[:,0],np.r_[2.42,hx],np.r_[last[k],[q[k] for q in hd]])
    t,bb,w=g('top'),g('bottom'),g('half_width'); rr=(np.abs((P[:,2]-(t+bb)/2)/((t-bb)/2))**ex+np.abs(P[:,1]/w)**ex)**(1/ex); return (rr-1)*np.minimum(w,(t-bb)/2)
for mode in ('outline','ellipse'):
    K=Skin(r,o,mode); rows=[]
    for i,n in enumerate(names):
        if n.startswith('plate') or n.startswith('spike'): continue
        P=v[np.unique(f[b==i])]; 
        if len(P)==0: continue
        d=K.body_out(P)[0]
        if any(k in n for k in('femur','shin','foot')): d=np.minimum(d,K.limb_out(P,'hind'))
        if any(k in n for k in('humerus','forearm','hand','scapula')): d=np.minimum(d,K.limb_out(P,'fore'))
        if n in('skull','jaw'): d=np.minimum(head_out(P),9)
        elif P[:,0].max()>2.42: m=P[:,0]>2.42; d[m]=np.minimum(d[m],head_out(P[m]))
        j=np.argmax(d); rows.append((n,(d>0).mean()*100,d.max()*1000,P[j].round(3)))
    bad=[q for q in rows if q[1]>1 or q[2]>3]; print('==',mode,'bones',len(rows),'outside:',len(bad))
    for q in sorted(bad,key=lambda q:-q[2]): print('  %-14s outside %5.1f %% worst %4.0f mm at %s'%q)
    print('  least cover:','  '.join('%s %.0f'%(q[0],-q[2]) for q in rows if q[0] in('hip_block','skull','jaw','femur_L','shin_L','humerus_L','forearm_L','foot_L','hand_L','scapula_L','pubis_L','ischium_L','rib_D4_L','rib_D5_L','C1_C2_CV3','CD10','CD30')))
    if mode=='outline':
        A=2*np.trapezoid(K.W,U,axis=1)*(K.top-K.bot); print('  body volume %.4f m3'%np.trapezoid(A,K.x))

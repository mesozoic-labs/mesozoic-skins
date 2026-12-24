# own contact test of plates and spikes: standing pose and at the recommended joint limits, bone and horn
import json,sys,itertools,numpy as np
from skimage.measure import points_in_poly
class Path:
    def __init__(s,O): s.O=np.asarray(O,float)
    def contains_points(s,P): return points_in_poly(np.asarray(P,float),s.O)
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
S=json.load(open(B+'skeleton.json')); R=S['recommendation']; H=json.load(open(B+'surface.json')); M=json.load(open(B+'movement.json'))['recommendation']
move=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
if len(sys.argv)>2: R=json.load(open(B+'work_check/fixed.json'))['rec']
C={q['name'].upper().replace('CV','C'):np.array([q['x'],0,q['z']]) for q in R['spine_centres']}
order=[q['name'].upper().replace('CV','C') for q in R['spine_centres']]
fol={int(k):v[0].upper() for k,v in M['plates_and_motion']['follows'].items()}
def plate(p,horn):
    k='plate_%02d_%s'%(p['number'],'living_horn' if horn else 'side'); O=(H if horn else S)['outlines'][k]['points']; O=np.array(O,float)
    b=np.array(p['base_middle_bone']); f=np.array(p['forward_unit']); u=np.array(p['up_unit']); s=1 if p['side']=='left' else -1
    n=p['number']; b=b+np.array([0,s*move*(.005 if n<=8 else (.010 if n>=13 else 0)),0]); nrm=np.cross(f,u)
    t=np.array(p['thickness_mm_base_middle_top'],float)/2; h=O[:,1].max(); add=(3 if n in(1,2,3,4,5,6,17,18,19) else 4) if horn else 0
    base=O[:,1].min(); g=np.arange(O[:,0].min(),O[:,0].max()+1,9.); gy=np.arange(base,h+1,9.); P=np.array([(a,c) for a in g for c in gy]); P=P[Path(O).contains_points(P)]; P=np.r_[P,O[::3]]
    hb=np.array(S['outlines']['plate_%02d_side'%n]['points'],float)[:,1].max()
    th=lambda y: np.interp(y,[0,hb/2,hb],t)+add
    return dict(n=n,b=b/1.,f=f,u=u,nr=nrm,O=O,P=P,th=th,v=fol[n],skin=p['in_the_skin_m']*1000)
def world(q,T,exposed=False):
    P=q['P'] if not exposed else q['P'][q['P'][:,1]>q['skin']]; t=q['th'](P[:,1]); X=np.r_[np.c_[P,t],np.c_[P,-t]]/1000; W=q['b']+X[:,:1]*q['f']+X[:,1:2]*q['u']+X[:,2:]*q['nr']; Ro,tr=T; return W@Ro.T+tr
def segd(P,O):
    A=O; Bb=np.roll(O,-1,0); d=np.full(len(P),1e9)
    for a,b in zip(A[::2],np.roll(A[::2],-1,0)):
        e=b-a; t=np.clip(((P-a)@e)/(e@e+1e-9),0,1); d=np.minimum(d,np.hypot(*(P-a-t[:,None]*e).T))
    return d
def gap(q1,T1,q2,T2,exposed=False):
    W=world(q1,T1,exposed); Ro,tr=T2; L=(W-tr)@Ro-q2['b']; x=L@q2['f']*1000; y=L@q2['u']*1000; n=L@q2['nr']*1000
    O=q2['O']; far=(x<O[:,0].min()-80)|(x>O[:,0].max()+80)|(y<O[:,1].min()-80)|(y>O[:,1].max()+80)|(np.abs(n)>120)
    if far.all(): return 999.,None
    k=np.where(~far)[0]; Pp=np.c_[x[k],y[k]]; ins=Path(O).contains_points(Pp); de=segd(Pp,O); de[ins]=0; nn=np.maximum(np.abs(n[k])-q2['th'](np.clip(y[k],0,None)),-1e9)
    if exposed: ok=y[k]>q2['skin']-5; 
    else: ok=np.ones(len(k),bool)
    d=np.where(de>0,np.hypot(de,np.maximum(nn,0)),nn); d[~ok]=999; j=np.argmin(d); return d[j],W[k[j]]
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]]) if ax=='z' else np.array([[c,0,s],[0,1,0],[-s,0,c]])
def chain(neck_side=0,neck_up=0,back_side=0,tail_side=0,tail_up=0,frac=1.0):
    """fractions of the limit, side + = to the animal's left; returns transform per vertebra"""
    T={}; I=(np.eye(3),np.zeros(3)); 
    fixed=[n for n in order if n.startswith('S')]+['D14','CD1']
    for n in fixed: T[n]=I
    def go(names,parent,lim):
        cur=I; prev=parent
        for n in names:
            side,up=lim(prev,n); piv=(C[prev]+C[n])/2; fw=1 if n[0] in 'DC' and not n.startswith('CD') else -1
            # turn left: a forward pointing chain turns + about z; a backward pointing chain (tail) bends to the left by - about z
            Rz=rot('z',np.radians(side)*fw); Ry=rot('y',-np.radians(up)*fw); Rr=Rz@Ry; Ro,tr=cur; cur=(Ro@Rr, Ro@(piv-Rr@piv)+tr); T[n]=cur; prev=n
    back=['D%d'%k for k in range(13,0,-1)]; go(back,'D14',lambda a,b:(back_side*2,0))
    cur=T['D1']; names=['C%d'%k for k in range(13,0,-1)]; prev='D1'
    for n in names:
        k=int(n[1:]); front=(k<=7); up=(4 if front else 2)*neck_up if neck_up>0 else (4 if front else 7)*neck_up; side=6*neck_side; piv=(C[prev]+C[n])/2; Rr=rot('z',np.radians(side))@rot('y',-np.radians(up)); Ro,tr=cur; cur=(Ro@Rr,Ro@(piv-Rr@piv)+tr); T[n]=cur; prev=n
    cur=I; prev='CD1'
    for k in range(2,47):
        n='CD%d'%k
        if n not in C: break
        l=2.5 if k<=6 else 4 if k<=20 else 5 if k<=35 else 4; piv=(C[prev]+C[n])/2; Rr=rot('z',-np.radians(l*tail_side))@rot('y',np.radians(2*tail_up)); Ro,tr=cur; cur=(Ro@Rr,Ro@(piv-Rr@piv)+tr); T[n]=cur; prev=n
    return T
if __name__=='__main__':
    poses={'standing':{},'neck left':dict(neck_side=1),'neck right':dict(neck_side=-1),'neck up':dict(neck_up=1),'neck down':dict(neck_up=-1),'neck half up+left':dict(neck_side=1,neck_up=.5),'neck half up+right':dict(neck_side=-1,neck_up=.5),'neck up+left':dict(neck_side=1,neck_up=1),'back left':dict(back_side=1),'back right':dict(back_side=-1),'back+neck left':dict(back_side=1,neck_side=1),'back+neck right':dict(back_side=-1,neck_side=-1),'tail left':dict(tail_side=1),'tail right':dict(tail_side=-1),'tail up':dict(tail_up=1),'tail down':dict(tail_up=-1),'tail half up+left':dict(tail_side=1,tail_up=.5),'tail half up+right':dict(tail_side=-1,tail_up=.5),'tail up+left':dict(tail_side=1,tail_up=1),'tail up+right':dict(tail_side=-1,tail_up=1)}
    for horn in (False,True):
        Q=[plate(p,horn) for p in R['plates']]; print('=== horn' if horn else '=== bone','bases moved x',move)
        for nm,kw in poses.items():
            T=chain(**kw); res=[]
            for a,b in itertools.combinations(range(19),2):
                if abs(a-b)>3: continue
                g1=min((gap(Q[a],T[Q[a]['v']],Q[b],T[Q[b]['v']]),gap(Q[b],T[Q[b]['v']],Q[a],T[Q[a]['v']])),key=lambda t:t[0]); g2=min((gap(Q[a],T[Q[a]['v']],Q[b],T[Q[b]['v']],True),gap(Q[b],T[Q[b]['v']],Q[a],T[Q[a]['v']],True)),key=lambda t:t[0]); res.append((g1[0],g2[0],a+1,b+1))
            r1=sorted(res)[:3]; r2=sorted(res,key=lambda t:t[1])[:3]; print('%-20s whole plate: %s | above skin: %s'%(nm,'  '.join('%d-%d %.0f'%(q[2],q[3],q[0]) for q in r1),'  '.join('%d-%d %.0f'%(q[2],q[3],q[1]) for q in r2)))

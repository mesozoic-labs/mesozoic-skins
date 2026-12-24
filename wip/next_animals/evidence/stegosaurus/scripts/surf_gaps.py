# smallest gap between neighbouring plates in the standing pose, bone against bone and horn against horn
import json, numpy as np
from scipy.spatial import cKDTree
from skimage.draw import polygon2mask
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
SK=json.load(open(D+'skeleton.json')); SU=json.load(open(D+'surface.json')); PL={p['number']:p for p in SK['recommendation']['plates']}; PER={q['plate']:q for q in SU['recommendation']['plates']['per_plate']}
def cloud(n,kind,step=6.):
    P=np.array(SK['outlines']['plate_%02d_side'%n]['points'] if kind=='bone' else SU['outlines']['plate_%02d_living_horn'%n]['points'],float); p=PL[n]; q=PER[n]
    o=P.min(0)-step; sh=np.ceil((P.max(0)-o)/step).astype(int)+2; m=polygon2mask(sh,(P-o)/step); g=np.argwhere(m)*step+o
    E=[]; Q=np.vstack([P,P[:1]])
    for a,b in zip(Q[:-1],Q[1:]): k=max(1,int(np.hypot(*(b-a))/3)); E+= [a+(b-a)*i/k for i in range(k)]
    g=np.vstack([g,np.array(E)]); vis=g[:,1]>q['skin_line_above_lowest_bone_mm']; g=g[vis]
    f,u=np.array(p['forward_unit']),np.array(p['up_unit']); s=np.cross(f,u); s/=np.linalg.norm(s); W=np.array(p['base_middle_bone'])*1000+g[:,:1]*f+g[:,1:]*u
    t=np.interp(g[:,1]/(p['height_m']*1000),[.05,.5,.95],q['bone_thickness_base_middle_top_mm'] if kind=='bone' else q['living_thickness_base_middle_top_mm'])
    edge=cKDTree(np.array(E)).query(g)[0]                                    # thin at the edge
    t=np.minimum(t,np.interp(edge,[0,5,15,30,45],[2.5,5,9,12,40] if kind!='bone' else [2,3,6,9,40]))
    return np.vstack([W+s*t[:,None]/2,W-s*t[:,None]/2]), np.vstack([g,g])
C={(n,k):cloud(n,k)[0] for n in PL for k in('bone','horn')}
# --- poses: limits of movement.json, vertebra centres of skeleton.json; a plate turns with its vertebra, joints half way between the centres
SP=[(c['name'].replace('CV','C'),np.array([c['x'],0,c['z']])*1000) for c in SK['recommendation']['spine_centres']]; NM=[a for a,_ in SP]; PT=np.array([b for _,b in SP])
MV=json.load(open(D+'movement.json'))['recommendation']['plates_and_motion']['follows']; V={n:p['over_vertebra'].replace('CV','C') for n,p in PL.items()}; print('vertebra lists that differ (skeleton.json, movement.json):',[(n,V[n],MV[str(n)][0]) for n in V if V[n]!=MV[str(n)][0].upper()])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def bend(k,pose):                      # joint in front of vertebra NM[k]: (left, up) of the FREE end, degrees
    n=NM[k]; r=n[0]; num=int(n[2:]) if n.startswith('CD') else int(n[1:]); L=U=0.
    if n.startswith('CD'):
        if num>1: L=(2.5 if num<=6 else 4 if num<=20 else 5 if num<=35 else 4)*pose.get('tail_left',0); U=2*pose.get('tail_up',0)
    elif r=='C' and num>1 or n=='D1':  # joint C(n-1)/Cn; D1 = C13/D1
        L=6*pose.get('neck_left',0); U=(2 if n=='D1' or num>=9 else 4)*pose.get('neck_up',0)
    elif r=='D': L=2*pose.get('back_left',0); U=2*pose.get('back_up',0)
    return L,U
def move(X,a,b,pose):                  # points of the plate farther from the hips, seen from the other plate
    i,j=NM.index(V[a]),NM.index(V[b]); tail=NM[j].startswith('CD'); ks=range(i+1,j+1)
    order=list(ks)[::-1] if tail else list(ks)        # last joint of the chain first
    for k in order:
        L,U=bend(k,pose); pv=(PT[k-1]+PT[k])/2; q=(Rz(-np.radians(L))@Ry(np.radians(U))) if tail else (Rz(np.radians(L))@Ry(-np.radians(U))); X=(X-pv)@q.T+pv
    return X
POSES={'standing':{},'tail right':{'tail_left':-1},'tail left':{'tail_left':1},'tail up':{'tail_up':1},'tail half up':{'tail_up':.5},'tail right and up':{'tail_left':-1,'tail_up':1},'tail left and up':{'tail_left':1,'tail_up':1},'tail right and half up':{'tail_left':-1,'tail_up':.5},
 'neck left':{'neck_left':1},'neck right':{'neck_left':-1},'neck up':{'neck_up':1},'neck up and left':{'neck_left':1,'neck_up':1},'neck up and right':{'neck_left':-1,'neck_up':1},'neck half up':{'neck_up':.5},'neck half up and left':{'neck_left':1,'neck_up':.5},'neck half up and right':{'neck_left':-1,'neck_up':.5},'tail left and half up':{'tail_left':1,'tail_up':.5},'strike (0.7 left, 0.7 up)':{'tail_left':.7,'tail_up':.7},'back up and left':{'back_left':1,'back_up':1},'back up and right':{'back_left':-1,'back_up':1}}
res={}
for nm,ps in POSES.items():
    for a in sorted(PL):
        for b in(a+1,a+2):
            if b not in PL: continue
            i,j=NM.index(V[a]),NM.index(V[b]); 
            if nm!='standing' and not any(any(bend(k,ps)) for k in range(i+1,j+1)): continue
            r=[]
            for k in('bone','horn'):
                A,B=C[a,k],C[b,k]
                if NM[j].startswith('CD'): B=move(B,a,b,ps)
                else: A=move(A,a,b,ps)
                r.append(round(float(cKDTree(A).query(B)[0].min()),1))
            res.setdefault(nm,{})['%d-%d'%(a,b)]=r
for nm,v in res.items():
    lo=sorted(v.items(),key=lambda x:x[1][1])[:5]; print('%-24s'%nm,' '.join('%s bone %.0f horn %.0f |'%(k,*r) for k,r in lo))
json.dump(res,open(D+'work_surface/plate_gaps.json','w'))

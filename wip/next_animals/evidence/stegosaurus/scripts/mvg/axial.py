"""Where do snout, eyes, tail tip and spikes go for given bends per joint? Start: the posed skeleton of the bone researcher (own code)."""
import json, numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/'
S=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/spine_final.json'))['centre']; J=json.load(open(B+'posed_joints.json')); SP=json.load(open(B+'spikes.json'))
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])      # +a: front end down for x forward
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])      # +a: turn to the left
def neck(up,left,skull_up=0.,skull_left=0.,base=None,trunk_up=0.):
    """up/left: dict joint -> deg. joints named by the vertebra in front of the joint: D1 = joint D2-D1, C13 = D1-C13 ... C1 = axis-atlas"""
    N=['D3','D2','D1']+['CV%d'%i for i in range(13,2,-1)]+['C2','C1']; P=np.array([S[n] for n in N])
    head=np.array(J['head_joint']); beak=np.array(J['beak_tip']); jaw=np.array(J['jaw_joint']); eye=head+.42*(beak-head)+np.array([0,0,.035])
    pts=[P[0]]; R=np.eye(3); cur=P[0].copy(); out=[('D3',cur.copy())]
    for i in range(1,len(N)):
        mid=(P[i-1]+P[i])/2; cur=cur+R@(mid-P[i-1]); u=np.radians(up.get(N[i],0)); l=np.radians(left.get(N[i],0))
        R=R@Rz(l)@Ry(-u); cur=cur+R@(P[i]-mid); out.append((N[i],cur.copy()))
    hj=cur+R@(head-P[-1]); R=R@Rz(np.radians(skull_left))@Ry(-np.radians(skull_up)); 
    return dict(head_joint=hj,beak=hj+R@(beak-head),eye=hj+R@(eye-head),chain=out,neck_base=out[2][1])
def tail(up,left,tipadd=.03):
    N=['S4']+['CD%d'%i for i in range(1,47)]; P=np.array([S[n] for n in N]); R=np.eye(3); cur=P[0].copy(); out={}; Rs={}
    for i in range(1,len(N)):
        mid=(P[i-1]+P[i])/2; cur=cur+R@(mid-P[i-1]); u=np.radians(up.get(i,0)); l=np.radians(left.get(i,0))
        R=R@Rz(-l)@Ry(u); cur=cur+R@(P[i]-mid); out[i]=cur.copy(); Rs[i]=R.copy()
    sp={}
    for k,q in SP.items():
        v=int(q['over'][2:]); o=np.array(S['CD%d'%v]); sp[k]=out[v]+Rs[v]@(np.array(q['tip'])-o)
    return out,sp
NK=['D1']+['CV%d'%i for i in range(13,2,-1)]+['C2','C1']
if __name__=='__main__':
    r=lambda v:[round(float(a),2) for a in v]
    n=neck({},{}); print('start: beak',r(n['beak']),'eye',r(n['eye']),'neck base',r(n['neck_base']))
    for d,sk in((3,0),(4,0),(4,25),(5,25),(5,35),(6,30)):
        n=neck({k:-d for k in NK},{},-sk); print('neck down %g per joint (13 joints), skull down %g: beak'%(d,sk),r(n['beak']),'eye',r(n['eye']))
    for d,sk in((2,0),(2.5,10),(3,0),(3,15),(4,15)):
        n=neck({k:d for k in NK},{},sk); print('neck up %g per joint, skull up %g: beak'%(d,sk),r(n['beak']),'eye',r(n['eye']))
    for d in(4,6,7,8.5):
        n=neck({},{k:d for k in NK}); print('neck left %g per joint = %g: beak'%(d,13*d),r(n['beak']),'eye',r(n['eye']))
    lim={1:0,**{i:3 for i in range(2,7)},**{i:5 for i in range(7,21)},**{i:6 for i in range(21,36)},**{i:4 for i in range(36,47)}}
    rec={1:0,**{i:2.5 for i in range(2,7)},**{i:4 for i in range(7,21)},**{i:5 for i in range(21,36)},**{i:4 for i in range(36,47)}}
    for nm,L in(('limit table',lim),('recommended',rec),('2.5 each',{i:2.5 for i in range(2,47)}),('4 each',{i:4 for i in range(2,47)}),('5 each',{i:5 for i in range(2,47)}),('6 each',{i:6 for i in range(2,47)})):
        o,sp=tail({},L); print(nm,'sum',sum(L.values()),'tip',r(o[46]),'spike tips',{k:r(v) for k,v in sp.items()},'min y of tail behind x',round(min(p[1] for p in o.values()),2))
    for nm,U in(('up 1',1),('up 2',2),('up 2.5',2.5),('up 3',3),('down 2',-2),('down 3',-3),('down 4',-4)):
        o,sp=tail({i:U for i in range(2,47)},{}); print('tail',nm,'per joint tip',r(o[46]),'lowest',round(min(p[2] for p in o.values()),2),'spike L1',r(sp['L1']))
    o,sp=tail({i:(1.5 if i<20 else 0) for i in range(2,47)},{}); print('tail up 1.5 at Cd2-19 only: tip',r(o[46]),'spikes',{k:r(v) for k,v in sp.items()})
    # speed of the tip in a swing from full left to full right in time Ts, all joints together (cosine)
    for nm,L in(('recommended',rec),('2.5 each',{i:2.5 for i in range(2,47)}),('5 each',{i:5 for i in range(2,47)})):
        for Ts in(.6,1.,1.5):
            tt=np.linspace(0,Ts,121); X=np.array([tail({},{i:v*np.cos(np.pi*q/Ts) for i,v in L.items()})[1]['L2'] for q in tt]); v=np.linalg.norm(np.diff(X,axis=0),axis=1)/(tt[1]-tt[0]); print('strike',nm,Ts,'s: spike tip max speed %.1f m/s, path %.2f m'%(v.max(),v.sum()*(tt[1]-tt[0])))

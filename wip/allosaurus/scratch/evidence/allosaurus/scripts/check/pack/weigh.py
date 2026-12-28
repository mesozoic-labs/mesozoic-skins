"""Weight, centre and turning inertia of the recommended animal, from its tables alone, as ONE body (every place counted once)."""
import json,sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from geom import *
RHO=dict(tail=1060,hip=1060,chest=740,neck=930,head=990,limb=1060)
def capsules(P,rows,side=1):
    """toes or fingers: tapering tubes from joint to joint, half width across and height above / below"""
    hit=np.zeros(len(P),bool); Q=P.copy(); Q[:,1]*=side
    for a,b in zip(rows,rows[1:]):
        A_=np.array(a['centre']); B_=np.array(b['centre']); ax=B_-A_; t=np.clip((Q-A_)@ax/(ax@ax),0,1); c=A_+t[:,None]*ax; v=Q-c; u=ax/np.linalg.norm(ax); h=np.cross([0,0,1.],u); h/=np.linalg.norm(h)
        g=lambda k: a[k]+(b[k]-a[k])*t
        side_=v@h; along=v@u; up=v-side_[:,None]*h-along[:,None]*u; z=np.sign(up[:,2])*np.linalg.norm(up,axis=1); H=g('above') if 'above' in a else g('half_height'); dn=np.minimum(c[:,2],H*1.4) if 'above' in a else H
        hh=np.where(z>=0,H,dn); hit|=((side_/g('half_width'))**2+(z/np.maximum(hh,1e-3))**2+(along/np.maximum(H,1e-3))**2<=1)
    return hit
def weigh(body,head,d=.0125,n=N,verbose=True):
    A=Animal(body,head,n); s=[q for q in A.neck]; e=sorted(body['body_stations'],key=lambda q:-q['x'])[0]
    A.neck=s+[dict(at='trunk',centre=[e['x'],0,e['centre_of_vertebrae_z']],top_point=[e['x'],0,e['top']],bottom_point=[e['x'],0,e['bottom']],half_width=e['half_width'])]
    out={}
    P=grid((-4.94,-.36,.98),(1.5,.36,2.12),d); m=A.in_trunk(P); T=P[m]; x=T[:,0]; masks=dict(tail=x<-.29,hip=(x>=-.29)&(x<.28),chest=x>=.28)
    for k,q in masks.items(): out[k]=props(T[q],d,RHO[k])
    th={}
    for sd,nm in((1,'l'),(-1,'r')):
        th[nm]=A.in_seg(T,'thigh',side=sd)
    for k,q in masks.items(): out[k+'_without_thighs']=props(T[q&~th['l']&~th['r']],d,RHO[k])
    ov=th['l']; out['thigh_in_trunk']=dict(volume=ov.sum()*d**3,mass=float((ov&masks['hip']).sum()*d**3*1060+(ov&masks['chest']).sum()*d**3*740))
    P=grid((1.45,-.22,1.40),(2.35,.22,2.35),d); m=A.in_neck(P)&(P[:,0]>e['x']); out['neck']=props(P[m],d,930)
    P=grid((2.15,-.2,1.75),(2.95,.2,2.35),d*.7); out['head']=props(P[A.in_head(P)],d*.7,990)
    D=d*.6
    for k,b in(('thigh',((-.35,-.05,.95),(.5,.40,2.0))),('shank',((-.2,.05,.38),(.5,.35,1.22))),('metatarsus',((-.2,.05,.03),(.2,.35,.5))),('upper_arm',((1.0,.1,1.2),(1.45,.35,1.55))),('forearm',((1.0,.15,1.0),(1.3,.35,1.4)))):
        P=grid(b[0],b[1],D); g=A.in_seg(P,k); out[k]=props(P[g],D,1060); o=g&~A.in_trunk(P)
        out[k+'_outside']=props(P[o],D,1060)
    P=grid((-.12,0,0),(.45,.40,.22),.006); g=np.zeros(len(P),bool)
    for t in('I','II','III','IV'): g|=capsules(P,A.limbs['toes'][t])
    g&=~A.in_seg(P,'metatarsus'); out['toes']=props(P[g],.006,1060)
    P=grid((1.12,.03,.70),(1.40,.33,1.10),.006); g=np.zeros(len(P),bool)
    for t in('I','II','III'): g|=capsules(P,A.limbs['fingers'][t])
    wr=np.array(body['limb_slices']['forearm']['to_joint']); pm=A.limbs['fingers']['palm']; kn=np.mean([A.limbs['fingers'][t][0]['centre'] for t in('I','II','III')],axis=0); ax=kn-wr; L=np.linalg.norm(ax); u=ax/L; v=P-wr; t=v@u; yy=v[:,1]-t*u[1]; ff=v-t[:,None]*u; ff[:,1]=0; r=np.linalg.norm(ff,axis=1)
    g|=(t>=0)&(t<=L)&((r/(pm['breadth']/2))**2.3+(np.abs(yy)/(pm['thickness']/2))**2.3<=1); g&=~A.in_seg(P,'forearm'); out['hand']=props(P[g],.006,1060)
    return A,out
def mirror(p):
    c=p['centre']*[1,-1,1]; S=np.diag([1,-1,1.]); return dict(p,centre=c,inertia=S@p['inertia']@S)
def whole(o):
    L=[o[k] for k in('tail','hip','chest','neck','head')]
    for k in('thigh_outside','shank_outside','metatarsus','toes','upper_arm_outside','forearm_outside','hand'): L+=[o[k],mirror(o[k])]
    return join(L)
if __name__=='__main__':
    S=json.load(open(F+'skeleton.json'))['recommendation']; H=json.load(open(F+'head.json'))['recommendation']
    for n in (2.0,2.25,2.4):
        A,o=weigh(S,H,n=n,d=.0125 if n==2.25 else .017); w=whole(o); print('exponent',n,'whole',round(w['mass'],1),'kg',round(w['volume'],4),'m3 centre',w['centre'].round(3),'inertia',np.diag(w['inertia']).round(0))
        if n==2.25:
            for k,q in o.items(): print('  %-22s %.4f m3 %6.1f kg'%(k,q['volume'],q['mass']),'' if 'centre' not in q else q['centre'].round(3))

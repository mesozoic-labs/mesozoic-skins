"""The recommended animal as geometry, built from evidence.json ALONE (recommendation and outlines; no other file).

Metres, x forward from the hip joints, y to the animal's left, z up. Used for the control pictures, the self-check and for the
numbers that follow from the tables (depth of the plates in the skin, places in the named poses, gaps between plates)."""
import json, re, numpy as np
from skimage.measure import points_in_poly
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
UF=np.linspace(0,1,201)                      # fine relative heights used inside
rad=np.radians
def rot(ax,deg):
    c,s=np.cos(rad(deg)),np.sin(rad(deg)); return np.array([[c,-s,0],[s,c,0],[0,0,1]]) if ax=='z' else np.array([[c,0,s],[0,1,0],[-s,0,c]]) if ax=='y' else np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ell(n,k=96):
    """unit superellipse, half axes 1"""
    t=np.linspace(0,2*np.pi,k,endpoint=False); c,s=np.cos(t),np.sin(t); return np.c_[np.sign(c)*np.abs(c)**(2/n),np.sign(s)*np.abs(s)**(2/n)]
def polydist(P,A):
    """signed distance of points P[n,2] to closed polygons A[n,k,2] (one polygon per point), negative inside"""
    Bp=np.roll(A,-1,1); e=Bp-A; w=P[:,None]-A; t=np.clip((w*e).sum(2)/np.maximum((e*e).sum(2),1e-12),0,1); d=np.sqrt((((w-t[...,None]*e))**2).sum(2)).min(1)
    y0,y1=A[...,1],Bp[...,1]; c=(y0>P[:,1:2])!=(y1>P[:,1:2]); xi=A[...,0]+(P[:,1:2]-y0)*(Bp[...,0]-A[...,0])/np.where(y1==y0,1e-12,y1-y0); ins=((c&(P[:,0:1]<xi)).sum(1)%2)==1; return np.where(ins,-d,d)
class Animal:
    def __init__(s,E):
        s.E=E; R=s.R=E['recommendation']; s.O=E['outlines']; b=R['body_stations']; h=R['head']['stations']
        u=np.array(b['relative_heights'],float); rows=sorted([dict(q,part='body') for q in b['rows']]+[dict(q,part='head') for q in h['rows']],key=lambda q:q['x'])
        s.x=np.array([q['x'] for q in rows]); s.top=np.array([q['top'] for q in rows]); s.bot=np.array([q['bottom'] for q in rows]); s.W=np.array([s.widths(u,q) for q in rows]); s.part=[q['part'] for q in rows]
        L=R['limb_slices']; s.nl=L['section_exponent']; s.limb={}
        for k,nm in (('hind','hind_left'),('fore','fore_left')):
            q=sorted(L[nm],key=lambda q:q['z']); s.limb[k]={f:np.array([p.get(f,0) for p in q],float) for f in('z','x_rear','x_front','y_inner','y_outer','turned_outward_deg')}; s.limb[k]['about']=np.array(L.get('hind_turn_about_xy',[0,0]) if k=='hind' else [0,0],float)
        s.U=ell(s.nl)
        s.plates={int(p['number']):p for p in R['plates']['rows']}; s.spikes={p['name']:p for p in R['spikes']['rows']}
        s.C={q['name']:np.array([q['x'],0.,q['z']]) for q in R['spine_centres']['rows']}; s.order=[q['name'] for q in R['spine_centres']['rows']]
    # ---- skin
    @staticmethod
    def widths(u,q):
        h=(q['widest_at_z']-q['bottom'])/(q['top']-q['bottom']); x=np.r_[u,h]; y=np.r_[q['half_widths'],q['half_width']]; o=np.argsort(x,kind='stable'); return np.interp(UF,x[o],y[o])
    def section(s,x,k=None):
        """top, bottom, half widths at UF"""
        i=int(np.clip(np.searchsorted(s.x,x)-1,0,len(s.x)-2)); f=float(np.clip((x-s.x[i])/(s.x[i+1]-s.x[i]),0,1)); return s.top[i]*(1-f)+s.top[i+1]*f,s.bot[i]*(1-f)+s.bot[i+1]*f,s.W[i]*(1-f)+s.W[i+1]*f
    def body_sd(s,P):
        P=np.asarray(P,float); i=np.clip(np.searchsorted(s.x,P[:,0])-1,0,len(s.x)-2); f=np.clip((P[:,0]-s.x[i])/(s.x[i+1]-s.x[i]),0,1)[:,None]
        t=(s.top[i,None]*(1-f)+s.top[i+1,None]*f); b=(s.bot[i,None]*(1-f)+s.bot[i+1,None]*f); W=s.W[i]*(1-f)+s.W[i+1]*f; Z=b+UF*(t-b)
        A=np.stack([np.c_[W,-W[:,::-1]],np.c_[Z,Z[:,::-1]]],2); d=polydist(P[:,1:3],A); off=np.maximum(np.maximum(s.x[0]-P[:,0],P[:,0]-s.x[-1]),0); return np.where(off>0,np.hypot(np.maximum(d,0),off),d)
    def limb_boxes(s,kind,z):
        L=s.limb[kind]; g=lambda k: np.interp(z,L['z'],L[k]); return g('x_rear'),g('x_front'),g('y_inner'),g('y_outer'),g('turned_outward_deg')
    def limb_poly(s,kind,z):
        """sections of the LEFT limb at heights z: [n,k,2]"""
        z=np.atleast_1d(np.asarray(z,float)); a,b,c,d,w=s.limb_boxes(kind,z); X=((a+b)/2)[:,None]+((b-a)/2)[:,None]*s.U[None,:,0]; Y=((c+d)/2)[:,None]+((d-c)/2)[:,None]*s.U[None,:,1]; o=s.limb[kind]['about']; cs,sn=np.cos(rad(w))[:,None],np.sin(rad(w))[:,None]
        return np.stack([o[0]+(X-o[0])*cs-(Y-o[1])*sn,o[1]+(X-o[0])*sn+(Y-o[1])*cs],2)
    def limb_sd(s,P,kind):
        P=np.asarray(P,float); Q=np.c_[P[:,0],np.abs(P[:,1])]; d=polydist(Q,s.limb_poly(kind,P[:,2])); z=s.limb[kind]['z']; d=np.where(P[:,2]>z[-1],9.,d); return np.where(P[:,2]<z[0],np.maximum(d,z[0]-P[:,2]),d)
    def sd(s,P,parts=('body','hind','fore')):
        out=np.full(len(P),9.)
        for a in range(0,len(P),20000):
            Q=np.asarray(P[a:a+20000],float)
            for p in parts: out[a:a+20000]=np.minimum(out[a:a+20000],s.body_sd(Q) if p=='body' else s.limb_sd(Q,p))
        return out
    def voxels(s,h=.01):
        """grid of the left half, inside flags for body with head, hind and fore limb"""
        X=np.arange(-2.90,2.84,h)+h/2; Y=np.arange(0,.70,h)+h/2; Z=np.arange(0,1.92,h)+h/2; body=np.zeros((len(X),len(Y),len(Z)),bool)
        for i,x in enumerate(X):
            if x<s.x[0] or x>s.x[-1]: continue
            t,b,W=s.section(x); w=np.interp((Z-b)/(t-b),UF,W); w[(Z<b)|(Z>t)]=-1; body[i]=Y[:,None]<w[None,:]
        limb={}
        for k in('hind','fore'):
            G=np.zeros_like(body); XY=np.stack(np.meshgrid(X,Y,indexing='ij'),-1).reshape(-1,2)
            for j,z in enumerate(Z):
                if z>s.limb[k]['z'][-1]: break
                p=s.limb_poly(k,z)[0]; m=(XY[:,0]>p[:,0].min())&(XY[:,0]<p[:,0].max())&(XY[:,1]>p[:,1].min())&(XY[:,1]<p[:,1].max()); g=np.zeros(len(XY),bool); g[m]=points_in_poly(XY[m],p); G[:,:,j]=g.reshape(len(X),len(Y))
            limb[k]=G
        return X,Y,Z,body,limb,h
    # ---- plates and spikes
    def outline(s,name): v=s.O[name]; return np.array(v['points'],float)
    def plate(s,n,horn=True):
        p=s.plates[n]; O=s.outline(p['living_outline'] if horn else p['bone_outline']); b=np.array(p['base']); f=np.array(p['forward_unit']); u=np.array(p['up_unit']); nr=np.cross(f,u); hb=s.outline(p['bone_outline'])[:,1].max(); t=np.array(p['bone_thickness_mm_base_middle_top'],float); add=2*p['horn_on_each_face_mm'] if horn else 0
        return dict(n=n,b=b,f=f,u=u,nr=nr,O=O,th=lambda y: (np.interp(y,[0,hb/2,hb],t)+add)/2,v=p['vertebra'])
    @staticmethod
    def lay(q,pts,off=None,T=None):
        pts=np.asarray(pts,float); W=q['b']+pts[:,:1]/1000*q['f']+pts[:,1:2]/1000*q['u']+(0 if off is None else np.asarray(off)[:,None]/1000*q['nr']); return W if T is None else W@T[0].T+T[1]
    def spike(s,name,horn=True):
        p=s.spikes[name]; O=s.outline(p['living_outline'] if horn else p['bone_outline']); L=O[:,1].max(); y=np.linspace(max(O[:,1].min(),0),L*.999,40); w=[]
        for a in y:
            X=[]
            for q,r in zip(O,np.roll(O,-1,0)):
                if (q[1]-a)*(r[1]-a)<=0 and q[1]!=r[1]: X.append(q[0]+(a-q[1])*(r[0]-q[0])/(r[1]-q[1]))
            w.append((min(X),max(X)) if X else (0,0))
        w=np.array(w); return dict(name=name,b=np.array(p['base']),d=np.array(p['direction'])/np.linalg.norm(p['direction']),y=y,r=(w[:,1]-w[:,0])/2,mid=(w[:,1]+w[:,0])/2,L=L,v=p['vertebra'],skin=p['hidden_in_the_skin_mm'])
    def spike_axis(s,q,T=None,n=40):
        """points along the middle of a spike and their radii (half of the width front to back)"""
        P=q['b']+q['y'][:,None]/1000*q['d']; return (P if T is None else P@T[0].T+T[1]),q['r']/1000
    # ---- backbone
    def joints(s): return [(s.order[i],s.order[i+1],(s.C[s.order[i]]+s.C[s.order[i+1]])/2) for i in range(len(s.order)-1)]
    def pose(s,neck=None,back=None,tail=None,skull=(0,0),trunk=0):
        """neck, tail: function of the joint number k (Ck/Ck+1, C13/D1 = 13; Cdk/Cdk+1 = k) giving (left, up) in degrees; back (left, up) for every joint
        D1/D2 to D13/D14; skull (left, up); trunk: front down about the hip joints. Returns {vertebra or 'skull': (R, t)}"""
        z0=lambda k:(0,0); neck=neck or z0; tail=tail or z0; back=back or (0,0); hip=np.array([0,0,s.R['joints']['hip_L'][2]]); R0=rot('y',trunk); base=(R0,hip-R0@hip); T={n:base for n in s.order}
        def step(cur,piv,lr,up,ahead): M=rot('z',lr*ahead)@rot('y',-up*ahead); return cur[0]@M,cur[0]@(piv-M@piv)+cur[1]
        cur=base
        for k in range(13,0,-1): cur=step(cur,(s.C['D%d'%k]+s.C['D%d'%(k+1)])/2,*back,1); T['D%d'%k]=cur
        for k in range(13,0,-1): nx=s.C['D1'] if k==13 else s.C['C%d'%(k+1)]; cur=step(cur,(s.C['C%d'%k]+nx)/2,*neck(k),1); T['C%d'%k]=cur
        T['skull']=step(cur,np.array(s.R['head']['neck_joint_world']),*skull,1); cur=base
        for k in range(1,46): cur=step(cur,(s.C['Cd%d'%k]+s.C['Cd%d'%(k+1)])/2,*tail(k),-1); T['Cd%d'%(k+1)]=cur
        T['tail tip']=cur; return T
    def rig_pose(s,neck=(0,0),back=(0,0),tail=(0,0),skull=(0,0)):
        """the small rig: fractions of the limits (left -1..1, up -1..1) for neck, back and tail; returns {body: (R, t)}"""
        G=s.R['small_rig']['rows']; I=(np.eye(3),np.zeros(3)); T={'trunk':I}
        for q in G:
            if q['part'] not in('neck','back','tail'): continue
            lr,up={'neck':neck,'back':back,'tail':tail}[q['part']]; a=q['limit_sideways_deg']*lr; b=(q['limit_up_deg'] if up>0 else q['limit_down_deg'])*up; ahead=-1 if q['part']=='tail' else 1; cur=T[q['parent']]; piv=np.array(q['pivot'],float); M=rot('z',a*ahead)@rot('y',-b*ahead); T[q['body']]=(cur[0]@M,cur[0]@(piv-M@piv)+cur[1])
        return T
    # ---- gaps
    def gap(s,q1,T1,q2,T2,step=9.):
        """least distance in mm between two plates; both are slabs with their own thickness; negative = they cut into each other"""
        def one(a,Ta,b,Tb):
            O=a['O']; gx=np.arange(O[:,0].min(),O[:,0].max()+1,step); gy=np.arange(O[:,1].min(),O[:,1].max()+1,step); G=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2); G=np.r_[G[points_in_poly(G,O)],O]; h=a['th'](G[:,1]); W=np.r_[s.lay(a,G,h,Ta),s.lay(a,G,-h,Ta)]
            L=((W-Tb[1])@Tb[0]-b['b'])*1000; x,y,n=L@b['f'],L@b['u'],L@b['nr']; Q=b['O']; lo,hi=Q.min(0)-150,Q.max(0)+150; m=(x>lo[0])&(x<hi[0])&(y>lo[1])&(y<hi[1])&(np.abs(n)<200)
            if not m.any(): return 999.
            P2=np.c_[x[m],y[m]]; e=np.roll(Q,-1,0)-Q; w=P2[:,None]-Q[None]; t=np.clip((w*e).sum(2)/np.maximum((e*e).sum(1),1e-9),0,1); d=np.sqrt(((w-t[...,None]*e)**2).sum(2)).min(1); ins=points_in_poly(P2,Q); nn=np.abs(n[m])-b['th'](np.clip(P2[:,1],0,None))
            return float(np.where(ins,nn,np.hypot(d,np.maximum(nn,0))).min())
        return min(one(q1,T1,q2,T2),one(q2,T2,q1,T1))
    def plate_gaps(s,T,horn=True,key='v',near=3,Q=None):
        Q=Q or {n:s.plate(n,horn) for n in s.plates}; ns=sorted(Q); out=[]
        for i,a in enumerate(ns):
            for b in ns[i+1:i+1+near]: out.append((s.gap(Q[a],T[Q[a][key]],Q[b],T[Q[b][key]]),'%d-%d'%(a,b)))
        return sorted(out)
def pose_args(row):
    """arguments of Animal.pose from a row of recommendation.named_poses (evidence.json alone)"""
    def part(L):
        o=[]
        for q in L: a=[int(v) for v in re.findall(r'\d+',str(q['joints']))]; o.append((a[0],a[-1],float(q['left']),float(q['up'])))
        return lambda k: next(((l,u) for a,b,l,u in o if a<=k<=b),(0.,0.))
    return dict(trunk=row['trunk_front_down_deg'],neck=part(row['neck_per_joint']),tail=part(row['tail_per_joint']),skull=(row['skull']['left'],row['skull']['up']))
def limit_args(R,neck=(0,0),back=(0,0),tail=(0,0),skull=(0,0)):
    """fractions (left -1..1, up -1..1) of the limits per real joint of recommendation.joint_limits"""
    L=R['joint_limits']['backbone_per_real_joint']; T={k.split(',')[0]:v for k,v in L.items() if k!='columns'}
    def part(name,f):
        def g(k): r=next(r for r in T[name] if r[0]<=k<=r[1]); return r[2]*f[0],(r[3] if f[1]>0 else r[4])*f[1]
        return g
    return dict(neck=part('neck',neck),tail=part('tail',tail),back=part('back',back)(1),skull=skull)
def evidence(path=B+'evidence.json'): return json.load(open(path))

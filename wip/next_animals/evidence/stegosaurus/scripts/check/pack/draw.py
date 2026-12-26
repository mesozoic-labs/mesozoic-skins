"""Pictures of the recommended animal, from evidence.json ALONE; only the bones come from the scan (standing_bones_checked.npz).
A small renderer of points: every surface becomes a dense cloud with normals, the nearest point wins each pixel."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *; import re, time
from PIL import Image, ImageDraw, ImageFont
FONT='/usr/share/fonts/opentype/inter/Inter-Medium.otf'; BOLD='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
font=lambda s,b=False: ImageFont.truetype(BOLD if b else FONT,s)
SKIN,PLATE,SPIKE,BONE,HOOF=(172,134,98),(205,146,78),(110,90,72),(252,246,230),(58,48,42)
# No view is a mirror image: the numbers returned are (to the right on the page, up on the page, toward the eye) and form a right-handed set
VIEW={'side':(lambda P:(P[:,0],P[:,2],-P[:,1]),np.array([.25,.38,.89])),         # head to the right = seen from the animal's RIGHT side
      'side_left':(lambda P:(-P[:,0],P[:,2],P[:,1]),np.array([-.25,.38,.89])),    # seen from the animal's left side: head to the left
      'top':(lambda P:(P[:,0],P[:,1],P[:,2]),np.array([.25,.12,.95])),            # seen from above, head to the right, left side of the animal up
      'front':(lambda P:(P[:,1],P[:,2],P[:,0]),np.array([.12,.42,.9]))}           # seen from in front: the animal's left is on the right
def grid_points(V,F,step,soft=0,chunk=4):
    """dense points on the quads of a grid of vertices V[n,m,3], with normals; every chunk of rows gets as many points as it needs"""
    n,m,_=V.shape; a,b,c,d=V[:-1,:-1],V[1:,:-1],V[1:,1:],V[:-1,1:]; nr=np.cross(b-a,d-a)+np.cross(c-d,c-b); nr/=np.maximum(np.linalg.norm(nr,axis=2,keepdims=True),1e-12)
    vn=np.zeros_like(V)                          # smooth normals: mean at the vertices
    for i,j in((0,0),(1,0),(1,1),(0,1)): vn[i:n-1+i,j:m-1+j]+=nr
    if soft:
        from scipy import ndimage as nd
        vn=np.stack([nd.gaussian_filter(vn[...,q],(soft,soft),mode=('nearest','wrap')) for q in range(3)],2)
    vn/=np.maximum(np.linalg.norm(vn,axis=2,keepdims=True),1e-12); out=[];N=[]; eu=np.linalg.norm(b-a,axis=2); ev=np.linalg.norm(d-a,axis=2)
    for r in range(0,n-1,chunk):
        q=slice(r,min(r+chunk,n-1)); q1=slice(r+1,min(r+chunk,n-1)+1); A_,B_,C_,D_=a[q],b[q],c[q],d[q]; na,nb,nc,nd_=vn[q,:-1],vn[q1,:-1],vn[q1,1:],vn[q,1:]
        for h in range(0,m-1,8):
            w=slice(h,min(h+8,m-1)); nu=int(np.ceil(eu[q,w].max()/step)) or 1; nv=int(np.ceil(ev[q,w].max()/step)) or 1; s_=((np.arange(nu)+.5)/nu)[:,None,None,None,None]; t_=((np.arange(nv)+.5)/nv)[None,:,None,None,None]
            for O,(e,f,g,k) in((out,(A_,B_,C_,D_)),(N,(na,nb,nc,nd_))): O.append((e[:,w]*(1-s_)*(1-t_)+f[:,w]*s_*(1-t_)+g[:,w]*s_*t_+k[:,w]*(1-s_)*t_).reshape(-1,3))
    return np.concatenate(out),np.concatenate(N)
def tri_points(T,step):
    """dense points on triangles T[n,3,3]"""
    e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1); nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-15); k=np.clip(np.ceil(e/step).astype(int),1,400); P=[];N=[]
    for q in np.unique(k):
        U=T[k==q]; M=nr[k==q]; g=[(i,j) for i in range(q) for j in range(q-i)]; c=(np.array(g)+1/3)/q; w=np.c_[1-c.sum(1),c]; P.append(np.einsum('kc,ncd->nkd',w,U).reshape(-1,3)); N.append(np.repeat(M,len(g),0))
    return np.concatenate(P),np.concatenate(N)
class Bones:
    def __init__(s): d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); s.v,s.f,s.b,s.names=d['v'],d['f'],d['bone'],[str(q) for q in d['names']]
    def points(s,step,keep=lambda n:not re.search('plate|spike',n,re.I),move=None):
        P=[];N=[]
        for i,n in enumerate(s.names):
            if not keep(n): continue
            T=s.v[s.f[s.b==i]].astype(float)
            if not len(T): continue
            if move is not None:
                m=move(n,T.reshape(-1,3).mean(0))
                if m is None: continue
                if m is not True: T=T@m[0].T+m[1]
            p,q=tri_points(T,step); P.append(p); N.append(q)
        return np.concatenate(P),np.concatenate(N)
def blend(A,T):
    """moves points by the backbone: linear between the two nearest vertebrae; the head turns with the skull, its first 8 cm blend into the neck"""
    names=[n for n in A.order]; X=np.array([A.C[n][0] for n in names]); o=np.argsort(X); X=np.r_[X[o],2.56]; names=[names[i] for i in o]+['skull']; Rm=np.array([T[n][0] for n in names]); tm=np.array([T[n][1] for n in names])
    def f(P,N=None):
        i=np.clip(np.searchsorted(X,P[:,0])-1,0,len(X)-2); w=np.clip((P[:,0]-X[i])/(X[i+1]-X[i]),0,1)[:,None]
        a=np.einsum('nij,nj->ni',Rm[i],P)+tm[i]; b=np.einsum('nij,nj->ni',Rm[i+1],P)+tm[i+1]; Q=a*(1-w)+b*w
        return Q if N is None else (Q,np.einsum('nij,nj->ni',Rm[i],N)*(1-w)+np.einsum('nij,nj->ni',Rm[i+1],N)*w)
    return f
def body(A,step,T=None,dx=.02):
    """points of the skin of trunk, neck, tail and head"""
    X=np.unique(np.r_[np.arange(A.x[0],A.x[-1],dx),A.x]); V=[]
    k=np.linspace(0,len(UF)-1,61).astype(int)
    for x in X: t,b,W=A.section(x); z=b+UF[k]*(t-b); w=W[k]; V.append(np.c_[np.full(2*len(k),x),np.r_[w,-w[::-1]],np.r_[z,z[::-1]]])
    V=np.array(V); V=np.concatenate([V,V[:,:1]],1); P,N=grid_points(V,None,step,2.5); c=np.c_[P[:,0],np.zeros(len(P)),np.interp(P[:,0],A.x,(A.top+A.bot)/2)]; s=np.sign(((P-c)*N).sum(1)); N=N*np.where(s==0,1,s)[:,None]
    return (P,N) if T is None else blend(A,T)(P,N)
def soft_skin(A,h=.01,blend_=.012,T=None):
    """one smooth surface of body, head and limbs: the sections as voxels, blurred by blend_ metres, marching cubes. For pictures only: it rounds the corners where limb and trunk sections meet"""
    from skimage import measure; from scipy import ndimage as nd
    X,Y,Z,b,limb,h=A.voxels(h); g=b|limb['hind']|limb['fore']; XY=np.stack(np.meshgrid(X,Y,indexing='ij'),-1).reshape(-1,2)
    for side,k,ht in hoof_list(A):      # room for the hooves, so that they show
        O=np.array(A.O['left_%s_hoof_%s'%(side,k)]['points'],float)/1000; c=O.mean(0)
        for j,z in enumerate(Z):
            if z<ht: w=1.03*np.interp(z/ht,[0,.5,.75,.93,1],[1,.96,.82,.55,.05]); g[:,:,j]&=~points_in_poly(XY,c+(O-c)*w).reshape(len(X),len(Y))
    G=np.concatenate([g[:,::-1],g],1).astype(np.float32); pad=6; G=np.pad(G,pad); S=nd.gaussian_filter(G,blend_/h); v,f,_,_=measure.marching_cubes(S,.5); gr=np.gradient(nd.gaussian_filter(G,2.2*blend_/h)); i=np.round(v).astype(int); n=-np.stack([q[i[:,0],i[:,1],i[:,2]] for q in gr],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); P=(v-pad)*h+np.array([X[0],-Y[-1],Z[0]]); return P,f,n
def mesh_points(P,f,n,step):
    """dense points on a mesh with smooth normals"""
    T=P[f]; M=n[f]; e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1); k=np.clip(np.ceil(e/step).astype(int),1,12); O=[];N=[]
    for q in np.unique(k):
        U,W=T[k==q],M[k==q]; g=np.array([(i,j) for i in range(q) for j in range(q-i)],float); c=(g+1/3)/q; w=np.c_[1-c.sum(1),c]; O.append(np.einsum('kc,ncd->nkd',w,U).reshape(-1,3)); N.append(np.einsum('kc,ncd->nkd',w,W).reshape(-1,3))
    O,N=np.concatenate(O),np.concatenate(N); return O,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def limbs(A,step):
    P=[];N=[]
    for k in('hind','fore'):
        z=np.linspace(0,A.limb[k]['z'][-1],90); G=A.limb_poly(k,z); V=np.concatenate([G,np.repeat(z[:,None,None],G.shape[1],1)],2); V=np.concatenate([V,V[:,:1]],1); p,n=grid_points(V,None,step); c=np.c_[np.interp(p[:,2],z,G[...,0].mean(1)),np.interp(p[:,2],z,G[...,1].mean(1)),p[:,2]]; s=np.sign(((p-c)*n).sum(1)); n=n*np.where(s==0,1,s)[:,None]
        for m in(1,-1): P.append(p*(1,m,1)); N.append(n*(1,m,1))
    return np.concatenate(P),np.concatenate(N)
def hoof_list(A): H=A.R['feet_on_the_ground']['shape']['hoof_size_mm']; return [(q,k,H[q+'_'+k]['height']/1000) for q,k in(('hind','II'),('hind','III'),('hind','IV'),('fore','I'),('fore','II'))]
def hooves(A,step):
    P=[];N=[]
    for side,k,h in hoof_list(A):
        O=np.array(A.O['left_%s_hoof_%s'%(side,k)]['points'],float)/1000; c=O.mean(0); R=[]
        for z,w in((0,.97),(.25*h,1.),(.5*h,.96),(.75*h,.82),(.93*h,.55),(h,.02)): q=c+(O-c)*w; R.append(np.c_[q,np.full(len(q),z)])
        V=np.array(R); V=np.concatenate([V,V[:,:1]],1); p,n=grid_points(V,None,step); s=np.sign(((p-np.r_[c,h*.4])*n).sum(1)); n=n*np.where(s==0,1,s)[:,None]
        for m in(1,-1): P.append(p*(1,m,1)); N.append(n*(1,m,1))
    return np.concatenate(P),np.concatenate(N)
def plates(A,step,T=None,horn=True):
    P=[];N=[]
    for n in A.plates:
        q=A.plate(n,horn); O=q['O']; g=step*1000; G=np.stack(np.meshgrid(np.arange(O[:,0].min(),O[:,0].max(),g),np.arange(O[:,1].min(),O[:,1].max(),g)),-1).reshape(-1,2); G=G[points_in_poly(G,O)]; h=q['th'](G[:,1]); t=None if T is None else T[q['v']]
        for s in(1,-1):
            p=A.lay(q,G,s*h,t); m=s*q['nr']; m=m if t is None else t[0]@m; P.append(p); N.append(np.repeat(m[None],len(p),0))
        e=np.linspace(0,1,8)[:,None]; E=np.concatenate([O*(1-a)+np.roll(O,-1,0)*a for a in e]); 
        for f in np.linspace(-1,1,9): p=A.lay(q,E,f*q['th'](E[:,1]),t); m=(E-O.mean(0)); m=m[:,:1]*q['f']+m[:,1:]*q['u']; m/=np.linalg.norm(m,axis=1,keepdims=True); m=m if t is None else m@t[0].T; P.append(p); N.append(m)
    return np.concatenate(P),np.concatenate(N)
def spikes(A,step,T=None,horn=True):
    P=[];N=[]
    for n in A.spikes:
        q=A.spike(n,horn); w=A.spikes[n]; ra=np.array(w['width_side_to_side_mm'])/np.array(w['width_front_to_back_mm']['mm']); f=np.array(w['front_edge_unit']); s=np.cross(q['d'],f); u=np.array(w['width_front_to_back_mm']['at share of the free length, from the skin to the tip']); fr=np.clip((q['y']-q['skin'])/(q['L']-q['skin']),0,1); rs=np.interp(fr,u,ra); a=np.linspace(0,2*np.pi,49); ax,r=A.spike_axis(q); V=ax[:,None]+(r[:,None]*np.cos(a))[...,None]*f+((r*rs)[:,None]*np.sin(a))[...,None]*s; p,m=grid_points(V,None,step); c=ax[np.argmin(((p[:,None]-ax[None])**2).sum(2),1)]; g=np.sign(((p-c)*m).sum(1)); m=m*np.where(g==0,1,g)[:,None]
        if T is not None: R,t=T[q['v']]; p,m=p@R.T+t,m@R.T
        P.append(p); N.append(m)
    return np.concatenate(P),np.concatenate(N)
class Picture:
    """a canvas in metres: origin of the drawing at (ox, oz) from the lower left corner; ss = oversampling"""
    def __init__(s,W,H,scale,bg=(255,255,255),ss=2): s.W,s.H,s.k,s.ss=W,H,scale*ss,ss; s.rgb=np.empty((H*ss,W*ss,3),np.float32); s.rgb[:]=bg; s.todo=[]
    def step(s,cover=1.55): """distance of points in metres that covers every pixel with patches of 2 x 2""" ; return cover/s.k
    def layer(s,view,clouds,at,alpha=1.,edge=None,flat=.35,step=None,jump=.06,rim=1):
        """clouds: list of (P, N, colour or one colour per point); at: place of the world point 0,0 in pixels from the top left. Every point covers k x k pixels so that nothing behind shows through. Works on the box around the points only"""
        from scipy import ndimage as nd
        step=step or s.step(); f,L=VIEW[view]; L=L/np.linalg.norm(L); H0,W0=s.rgb.shape[:2]; U=[];V=[];D=[];C=[]; k=max(1,int(np.ceil(step*s.k*1.25)))
        for P,N,c in clouds:
            u,v,d=f(np.asarray(P)); x=np.round(at[0]*s.ss+u*s.k).astype(np.int32); y=np.round(at[1]*s.ss-v*s.k).astype(np.int32); m=(x>=k)&(x<W0-k)&(y>=k)&(y<H0-k); nu,nv,nd_=f(np.asarray(N)); nn=np.c_[nu,nv,nd_][m]; nn=nn*np.where(nn[:,2]<0,-1,1)[:,None]; sh=(flat+(1-flat)*np.clip(nn@L,0,1)).astype(np.float32); c=np.asarray(c,np.float32); U.append(x[m]); V.append(y[m]); D.append(d[m].astype(np.float32)); C.append((c[m] if c.ndim==2 else c)*sh[:,None])
        U,V,D,C=np.concatenate(U),np.concatenate(V),np.concatenate(D),np.concatenate(C); pad=k+2*s.ss+2; x0,y0=max(int(U.min())-pad,0),max(int(V.min())-pad,0); x1,y1=min(int(U.max())+pad+1,W0),min(int(V.max())+pad+1,H0); W,H=x1-x0,y1-y0; o=np.argsort(D,kind='stable'); D,C=D[o],C[o]; U=((V-y0)*W+(U-x0))[o]; Z=np.full(H*W,-99.,np.float32); J=np.full(H*W,-1,np.int32); r=range(-(k//2),k-k//2); idx=np.arange(len(D),dtype=np.int32)
        for dy in r:
            for dx in r:                         # the points are sorted by depth, so the last one written is the nearest
                I=np.full(H*W,-1,np.int32); I[U+dy*W+dx]=idx; np.maximum(J,I,out=J)
        m=J>=0; Z[m]=D[J[m]]; im=np.zeros((H*W,3),np.float32); im[m]=C[J[m]]; mask=m.reshape(H,W); im=im.reshape(H,W,3); Z=Z.reshape(H,W); view_=s.rgb[y0:y1,x0:x1]; view_[mask]=view_[mask]*(1-alpha)+im[mask]*alpha
        if edge is not None:
            e=mask&~nd.binary_erosion(mask,iterations=max(1,rim*s.ss)); Q=np.where(mask,Z,-3); hi=nd.maximum_filter(Q,3); e|=((hi-Q)>jump)&mask; view_[e]=view_[e]*.2+np.array(edge,np.float32)*.8
        return mask,Z
    def to(s,at,u,v): return (at[0]+u*s.k/s.ss,at[1]-v*s.k/s.ss)
    def done(s): return Image.fromarray(np.clip(s.rgb,0,255).astype(np.uint8)).resize((s.W,s.H),Image.LANCZOS)
def text(g,xy,t,size,fill=(40,36,32),anchor='lm',bold=False): g.text(xy,t,font=font(size,bold),fill=fill,anchor=anchor)

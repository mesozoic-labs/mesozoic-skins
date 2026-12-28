# simple shaded pictures of the head built from the tables alone (loft of the sections), no other input
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
from PIL import Image, ImageDraw
def resamp(p,n):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def upper(x):
    f=flesh(x)
    return f+[(max(f[-1][0]-1,0),round(lip(x)))] if x>=262 else f
def loft(secs,n,dense=4):
    xs=sorted(secs,reverse=True); R=np.array([np.c_[np.full(n,x),resamp(secs[x],n)] for x in xs])
    # smooth interpolation along x
    from scipy.interpolate import PchipInterpolator
    t=np.array([-x for x in xs],float); tt=np.unique(np.concatenate([np.linspace(t[i],t[i+1],dense+1) for i in range(len(t)-1)])); f=PchipInterpolator(t,R,axis=0); return f(tt)
def tris(G,side,col):
    A=G.copy(); A[...,1]*=side; T=[]
    for i in range(A.shape[0]-1):
        for j in range(A.shape[1]-1):
            a,b,c,d=A[i,j],A[i,j+1],A[i+1,j+1],A[i+1,j]
            q=[a,b,c,d] if side>0 else [d,c,b,a]; T.append((np.array(q),col))
    return T
def cone(t,sg,open_deg=0,col=(235,228,205),low=False):
    x,y,z=t['x'],t['y'],t['z']; tip=np.array(t['tip'],float); b,w=t['b'],t['w']; r=np.radians(t['yaw']); n=10; T=[]
    along=np.array([np.cos(r),-np.sin(r),0]); out=np.array([np.sin(r),np.cos(r),0]); base=np.array([x,y,z])
    rings=[]
    for u in (0,.35,.6,.8,.95):
        k=(1-u**2.2); th=np.linspace(0,2*np.pi,n,endpoint=False); c=base+(tip-base)*np.array([u**1.6,u**1.3,u]); rings.append([c+along*b/2*k*np.cos(a)+out*w/2*k*np.sin(a) for a in th])
    rings.append([tip]*n)
    for a,bb in zip(rings[:-1],rings[1:]):
        for i in range(n): T.append((np.array([a[i],a[(i+1)%n],bb[(i+1)%n],bb[i]]),col))
    return [(np.c_[q[:,0],q[:,1]*sg,q[:,2]],c) for q,c in T]
def ball(c,r,sg,az,el,iris,pupil):
    T=[]; n=24; g=np.array([np.cos(np.radians(el))*np.cos(np.radians(az)),np.cos(np.radians(el))*np.sin(np.radians(az)),np.sin(np.radians(el))])
    for i in range(n//2):
        for j in range(n):
            P=[]
            for a,b in ((i,j),(i,j+1),(i+1,j+1),(i+1,j)):
                u=np.pi*a/(n//2); v=2*np.pi*b/n; P.append(np.array([np.sin(u)*np.cos(v),np.sin(u)*np.sin(v),np.cos(u)]))
            m=np.mean(P,0); d=np.degrees(np.arccos(np.clip(m@g/np.linalg.norm(m),-1,1))); col=(20,20,20) if d<np.degrees(np.arcsin(pupil/2/r)) else (200,140,40) if d<np.degrees(np.arcsin(iris/2/r)) else (90,80,70)
            q=np.array(P)*r+np.array(c); q[:,1]*=sg; T.append((q,col))
    return T
def scene(gape=0):
    U={x:upper(x) for x in XS}; J={x:jaw(x) for x in XS if x>-40}
    J[648]=[(24,57),(25,47),(23,38),(14,33),(7,31),(3,29),(0,28)]; J.pop(650,None)
    U[656]=[(0,112),(3,108),(6,96),(6,84),(5,72),(4,58)]
    T=[]; c1=(150,135,110); c2=(140,126,104)
    G=loft(U,46); H=loft(J,22)
    r=np.radians(gape); rot=lambda q:np.c_[q[:,0]*np.cos(r)+q[:,2]*np.sin(r),q[:,1],-q[:,0]*np.sin(r)+q[:,2]*np.cos(r)]
    for s in (1,-1):
        T+=tris(G,s,c1); T+=[(rot(q),c) for q,c in tris(H,s,c2)]
        T+=ball(EYE['centre'],EYE['ball']/2+1.5,s,EYE['azimuth'],EYE['elevation'],EYE['iris'],EYE['pupil'])
        for t in UT: T+=cone(t,s)
        for P,xx,c in ((resamp(U[656],46),656,c1),(resamp(J[648],22),648,c2)):      # close the front of the snout and of the lower jaw
            for a,b in zip(P[:-1],P[1:]):
                k=np.array([[xx,a[0]*s,a[1]],[xx,b[0]*s,b[1]],[xx,0,b[1]],[xx,0,a[1]]]); T.append((k if c is c1 else rot(k),c))
        for t in LT: T+=[(rot(q),c) for q,c in cone(t,s)]
    return T
def render(T,fwd,up,path,W=1000,H=700,mm=1.35,center=(300,0,140),bg=(255,255,255)):
    f=np.array(fwd,float); f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); L=np.array([.35,.5,.85]); L/=np.linalg.norm(L); L2=-f
    c=np.array(center,float); items=[]
    for q,col in T:
        n=np.cross(q[2]-q[0],q[3]-q[1]); nn=np.linalg.norm(n)
        if nn<1e-6: continue
        n/=nn; 
        if n@f>0: n=-n
        sh=.35+.4*max(0,n@L)+.35*max(0,n@L2); p=q-c; X=W/2+p@r*mm; Y=H/2-p@u*mm; items.append(((p@f).mean(),[(float(a),float(b)) for a,b in zip(X,Y)],tuple(int(min(255,k*sh*1.15)) for k in col)))
    items.sort(key=lambda t:-t[0]); im=Image.new('RGB',(W,H),bg); D=ImageDraw.Draw(im)
    for _,p,c_ in items: D.polygon(p,fill=c_)
    if path: im.save(path)
    return im
if __name__=='__main__':
    T=scene(0); TO=scene(28)
    a=render(T,(0,-1,0),(0,0,1),None,900,620,1.2,(290,0,125)); b=render(T,(-1,0,0),(0,0,1),None,480,620,1.2,(300,0,125)); c=render(T,(0,0,-1),(1,0,0),None,480,900,1.2,(300,0,140))
    d=render(TO,(-.72,-.66,-.2),(0,0,1),None,900,760,1.15,(290,0,60)); e=render(T,(-.85,-.45,-.12),(0,0,1),None,700,620,1.2,(290,0,125))
    S_=Image.new('RGB',(1480,1400),'white'); S_.paste(a,(0,0)); S_.paste(b,(900,0)); S_.paste(d,(0,640)); S_.paste(c.resize((400,750)),(1030,640)); S_.save(B+'work_head/render_tables.png')

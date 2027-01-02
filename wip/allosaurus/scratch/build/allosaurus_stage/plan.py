"""plan.py OUT.png NAME=VIEW...: a drawing of what each view shows: animal, trees, edge of the bank, pools, things. Takes a second.
VIEW is x,y,z:distance,azimuth,elevation,lens."""
import sys, numpy as np
from PIL import Image, ImageDraw
import bpy, stage
from pathlib import Path
B="/tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage/"
def body():
    f=np.load(B+"animal.npz"); vs=[f[k] for k in f.files if k.endswith("_v")]
    v=np.vstack(vs)/1000; return v[np.random.default_rng(0).choice(len(v),60000)]
rng=np.random.default_rng(5)
def standing():
    # same stream of numbers as in the stage
    looks=None
    return STAND
def toward(e,a):
    e,a=np.deg2rad(e),np.deg2rad(a); return np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
def project(p,view,size):
    at,d,az,el,lens=view[:5]; away=toward(el,az); eye=np.array(at)+away*d
    back=away; right=np.cross((0,0,1),back); right/=np.linalg.norm(right); up=np.cross(back,right)
    q=p-eye; z=-(q@back); ok=z>0.1; z=np.where(ok,z,1)
    f=lens/36*size[0]
    return size[0]/2+f*(q@right)/z, size[1]/2-f*(q@up)/z, z, ok
def draw(view,size=(960,540),trees=(),shift=0.0):
    im=Image.new("RGB",size,(190,205,222)); d=ImageDraw.Draw(im)
    view=((view[0][0]+shift,*view[0][1:]),*view[1:])
    # ground: lines of edge, pools
    hx,hy,_,_=project(np.array([[0,0,0.0]]),view,size)
    for x0,x1,y0,y1,step,col,what in ((-150,60,-62,62,0.5,(170,120,80),"edge"),):
        X,Y=np.meshgrid(np.arange(-150,60,0.5),np.r_[np.arange(-64,-30,0.25),np.arange(40,64,0.25)],indexing="ij"); X,Y=X.ravel(),Y.ravel()
        e=stage.edge(X,Y); on=np.abs(e)<0.25; P=np.column_stack([X[on],Y[on],stage.land(X[on],Y[on])])
        a,b,z,ok=project(P,view,size); o=np.argsort(-z)
        for u,v,w,k in zip(a[o],b[o],z[o],ok[o]):
            if k and -50<u<size[0]+50: d.ellipse((u-1.5,v-1.5,u+1.5,v+1.5),fill=(165,110,75))
    X,Y=np.meshgrid(np.arange(-16,18,0.1),np.arange(2,10,0.1),indexing="ij"); X,Y=X.ravel(),Y.ravel(); on=stage.waters(X,Y)[0]<0
    a,b,z,ok=project(np.column_stack([X[on],Y[on],0*X[on]-0.1]),view,size)
    for u,v,k in zip(a,b,ok):
        if k and 0<=u<size[0] and 0<=v<size[1]: d.ellipse((u-1,v-1,u+1,v+1),fill=(80,110,170))
    for letter,x,y,s in sorted(trees,key=lambda t:-np.hypot(t[1]-view[0][0],t[2]-view[0][1])):
        t=stage.TREES[letter]; z0=stage.land(np.array([float(x)]),np.array([float(y)]))[0]
        P=np.array([(x,y,z0),(x,y,z0+t.bare*s),(x,y,z0+t.high*s)]); a,b,z,ok=project(P,view,size)
        if not ok.all(): continue
        w=t.reach*0.8*s*view[4]/36*size[0]/z[0]; col={"G":(190,160,40),"F":(190,160,40),"D":(150,140,130)}.get(letter,(60,80,55))
        d.line((a[0],b[0],a[2],b[2]),fill=(70,55,45),width=3); d.ellipse((a[1]-w,b[2]-0.1*w,a[1]+w,b[1]+0.2*w),outline=col,width=3); d.text((a[1],b[2]),letter,fill=(0,0,0))
    a,b,z,ok=project(BODY+(shift,0,0),view,size); d.point([(u,v) for u,v,k in zip(a,b,ok) if k],fill=(120,80,40))
    return im
BODY=body()
if __name__=="__main__":
    # run through the same numbers as _grow: forest first, far trees, then _standing
    import types
    r=np.random.default_rng(5)
    class Stop(Exception): pass
    got=[]
    old=stage._standing
    def grab(rng): got.extend(old(rng)); raise Stop
    stage._standing=grab
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: stage._grow(r,1.0)
    except Stop: pass
    ims=[]
    for k in sys.argv[2:]:
        shift=0.0
        if "@" in k: k,s=k.split("@"); shift=float(s)
        if k in stage.CAMERAS: view=stage.CAMERAS[k]
        else:
            at,rest=k.split(":"); view=(tuple(float(i) for i in at.split(",")),*[float(i) for i in rest.split(",")])
        im=draw(view,trees=got,shift=shift); ImageDraw.Draw(im).text((8,8),f"{k} @{shift}",fill=(0,0,0)); ims.append(im)
    n=2; rows=[ims[i:i+n] for i in range(0,len(ims),n)]
    W=max(sum(i.width for i in row) for row in rows); H=sum(row[0].height for row in rows); page=Image.new("RGB",(W,H)); y=0
    for row in rows:
        x=0
        for i in row: page.paste(i,(x,y)); x+=i.width
        y+=row[0].height
    page.save(sys.argv[1])

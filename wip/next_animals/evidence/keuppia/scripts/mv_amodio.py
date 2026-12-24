import subprocess,numpy as np
from skimage.feature import match_template
from scipy.ndimage import gaussian_filter1d
V='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/amodio2021/video1.mp4'; W,H=640,480
raw=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',V,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
N=len(raw)//(W*H); F=np.frombuffer(raw,np.uint8)[:N*W*H].reshape(N,H,W).astype(np.float32); print('frames',N)
def match(a,b,x,y,h,s):
    x,y=int(round(x)),int(round(y))
    if not(h+s<=x<W-h-s and h+s<=y<H-h-s): return None
    r=match_template(b[y-h-s:y+h+s+1,x-h-s:x+h+s+1],a[y-h:y+h+1,x-h:x+h+1]); i,j=np.unravel_index(np.argmax(r),r.shape)
    def q(u,v,w):
        d=u-2*v+w; return 0. if abs(d)<1e-9 else float(np.clip(.5*(u-w)/d,-.5,.5))
    dy=q(r[i-1,j],r[i,j],r[i+1,j]) if 0<i<2*s else 0.; dx=q(r[i,j-1],r[i,j],r[i,j+1]) if 0<j<2*s else 0.
    return j+dx-s,i+dy-s,r[i,j]
f0,f1=205,304
# the animal: points in frame 233 (index 232), followed both ways
P0=np.array([[380,178],[420,215],[450,200],[470,225],[495,205],[520,205],[405,170],[440,180]],float)
def follow(rng):
    p=P0.copy(); out={232:p.copy()}
    for i0,i1 in rng:
        for k in range(len(p)):
            m=match(F[i0],F[i1],p[k,0],p[k,1],13,9)
            if m and m[2]>0.5: p[k]+=m[:2]
            else: p[k]+=np.median([ (match(F[i0],F[i1],q[0],q[1],13,9) or (0,0,0))[:2] for q in p],axis=0)
        out[i1]=p.copy()
    return out
A=follow([(i,i+1) for i in range(232,f1)]); A.update(follow([(i,i-1) for i in range(232,f0,-1)]))
idx=np.arange(f0,f1+1); P=np.array([A[i] for i in idx])
# the ground: grid of patches away from the animal
bg=[]
for i in range(f0,f1):
    c=A[i].mean(0); d=[]
    for y in range(40,450,40):
        for x in range(40,620,40):
            if abs(x-(c[0]-60))<230 and abs(y-(c[1]+10))<130: continue
            if np.hypot(x-c[0],y-c[1])>330: continue
            m=match(F[i],F[i+1],x,y,14,14)
            if m and m[2]>0.75: d.append(m[:2])
    bg.append(np.median(d,axis=0) if len(d)>5 else (np.nan,np.nan))
bg=np.array(bg); C=P.mean(1); v=np.diff(C,axis=0)-bg   # px per frame over the ground, image axes
t=(idx[:-1]+.5)/30
vs=np.array([gaussian_filter1d(np.nan_to_num(v[:,k]),1.5) for k in (0,1)]).T
DML=np.hypot(P[:,5,0]-P[:,0,0],P[:,5,1]-P[:,0,1])
np.savez('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/amodio_track.npz',idx=idx,P=P,bg=bg,v=v)
sp=np.hypot(vs[:,0],vs[:,1])*30
print('eye to mantle-end marker px',DML[::10].round(0))
for a in range(0,len(t),3): print(f'{t[a]:.2f} s  v = {vs[a,0]*30:6.0f} {vs[a,1]*30:6.0f} px/s   |v|/L = {sp[a]/DML[a]:.2f} per s')
m=(t>7.73)&(t<10.03); print('mean over 7.73-10.03 s:',(np.hypot(*v[m].mean(0))*30/DML[:-1][m].mean()).round(2),'eye-to-end lengths/s; path',np.hypot(*v[m].sum(0)).round(0),'px')

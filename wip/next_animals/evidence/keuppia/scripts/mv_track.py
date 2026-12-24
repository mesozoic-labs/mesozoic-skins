"""mv_track.py VIDEO OUT.npz W H FPS F0 F1 HALF SEARCH x,y [x,y ...] : follow skin points from frame F0 to F1 by small-patch matching (previous frame, corrected with the first frame's patch)"""
import sys,subprocess,numpy as np
from skimage.feature import match_template
v,out,W,H,fps,f0,f1,h,sr=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]),int(sys.argv[8]),int(sys.argv[9])
P=np.array([[float(c) for c in s.split(',')] for s in sys.argv[10:]])
p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',v,'-vf',f'fps={fps},scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
def sub(r,i,j):
    def q(a,b,c):
        d=a-2*b+c; return 0. if abs(d)<1e-9 else float(np.clip(0.5*(a-c)/d,-.5,.5))
    dy=q(r[i-1,j],r[i,j],r[i+1,j]) if 0<i<r.shape[0]-1 else 0.; dx=q(r[i,j-1],r[i,j],r[i,j+1]) if 0<j<r.shape[1]-1 else 0.
    return i+dy,j+dx
def patch(a,x,y): 
    x,y=int(round(x)),int(round(y)); return a[y-h:y+h+1,x-h:x+h+1]
n=0; T=[]; Q=[]; prev=None; pos=P.copy(); first=[None]*len(P)
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32)
    if n==f0:
        first=[patch(a,*q).copy() for q in pos]; off=[(q[0]-round(q[0]),q[1]-round(q[1])) for q in pos]
        T.append(pos.copy()); Q.append(np.ones(len(P))); prev=a
    elif f0<n<=f1:
        qual=np.zeros(len(P))
        for k,q in enumerate(pos):
            x,y=int(round(q[0])),int(round(q[1]))
            if not (h+sr<x<W-h-sr-1 and h+sr<y<H-h-sr-1): qual[k]=-1; continue
            win=a[y-h-sr:y+h+sr+1,x-h-sr:x+h+sr+1]; tpl=patch(prev,x,y)
            r=match_template(win,tpl); i,j=np.unravel_index(np.argmax(r),r.shape); i,j=sub(r,i,j)
            nx,ny=x+j-sr+(q[0]-x),y+i-sr+(q[1]-y)
            # correct slow drift with the first patch in a narrow window
            X,Y=int(round(nx)),int(round(ny)); s2=5
            if h+s2<X<W-h-s2-1 and h+s2<Y<H-h-s2-1:
                r2=match_template(a[Y-h-s2:Y+h+s2+1,X-h-s2:X+h+s2+1],first[k]); i2,j2=np.unravel_index(np.argmax(r2),r2.shape); c=r2[i2,j2]
                if c>0.6:
                    i3,j3=sub(r2,i2,j2); nx=0.3*nx+0.7*(X+j3-s2+off[k][0]); ny=0.3*ny+0.7*(Y+i3-s2+off[k][1])
                qual[k]=c
            pos[k]=(nx,ny)
        T.append(pos.copy()); Q.append(qual); prev=a
    n+=1
    if n>f1: break
p.kill()
np.savez_compressed(out,T=np.array(T),Q=np.array(Q),f0=f0,fps=fps); print('frames',len(T),'median match',np.median(Q,axis=0).round(2))

"""Independent timing of the breathing in the two films of the sleep study: follow skin patches, take the size of the triangle between them."""
import subprocess, numpy as np, sys
from skimage.feature import match_template
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/pophale2023/'
def frames(f,t0,dur,fps,w=960,h=540):
    r=subprocess.run(['nice','-n','10','ffmpeg','-v','error','-threads','1','-ss',str(t0),'-i',K+f,'-t',str(dur),'-vf',f'fps={fps},scale={w}:{h},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,h,w).astype(np.float32)
def track(A,pts,h=22,s=14):
    P=np.array(pts,float); out=[P.copy()]; T=[A[0][int(y)-h:int(y)+h+1,int(x)-h:int(x)+h+1] for x,y in P]
    for a in A[1:]:
        for k,(x,y) in enumerate(P):
            xi,yi=int(round(x)),int(round(y)); y0,x0=max(0,yi-h-s),max(0,xi-h-s); R=a[y0:yi+h+s+1,x0:xi+h+s+1]; m=match_template(R,T[k]); j=np.unravel_index(m.argmax(),m.shape)
            dy=dx=0.0
            if 0<j[0]<m.shape[0]-1: c=m[j[0]-1:j[0]+2,j[1]]; dy=(c[0]-c[2])/(2*(c[0]-2*c[1]+c[2])+1e-9)
            if 0<j[1]<m.shape[1]-1: c=m[j[0],j[1]-1:j[1]+2]; dx=(c[0]-c[2])/(2*(c[0]-2*c[1]+c[2])+1e-9)
            P[k]=[x0+j[1]+h+dx,y0+j[0]+h+dy]
            yi,xi=int(round(P[k,1])),int(round(P[k,0])); t=a[yi-h:yi+h+1,xi-h:xi+h+1]
            if t.shape==T[k].shape: T[k]=0.8*T[k]+0.2*t
        out.append(P.copy())
    return np.array(out)
def size(Q):
    n=Q.shape[1]; d=[np.hypot(*(Q[:,i]-Q[:,j]).T) for i in range(n) for j in range(i)]; return np.mean([x/x.mean() for x in d],axis=0)
def report(name,s,fps,lo,hi):
    t=np.arange(len(s))/fps; q=s-np.convolve(np.pad(s,int(fps*1.5),mode='edge'),np.ones(int(fps*3)+1)/(int(fps*3)+1),'valid')[:len(s)]
    F=np.abs(np.fft.rfft(q*np.hanning(len(q)),8192)); f=np.fft.rfftfreq(8192,1/fps); m=(f>1/hi)&(f<1/lo); p=1/f[m][F[m].argmax()]
    pk=[i for i in range(2,len(q)-2) if q[i]==q[max(0,i-int(0.35*fps)):i+int(0.35*fps)+1].max() and q[i]>0.25*q.std()]; print(name,'main period %.2f s'%p,'swing (max-min) %.1f %%'%(100*(np.percentile(s,97)-np.percentile(s,3))),'peaks at',[round(float(t[i]),2) for i in pk][:60],'steps',[round(float(x),2) for x in np.diff(t[pk])][:60])
if sys.argv[1]=='2':
    A=frames('video2.mov',9.6,5.3,15); print(A.shape); Q=track(A,[(340,215),(430,230),(350,330),(440,320)]); print(np.round(size(Q),3)); report('awake',size(Q),15,0.5,2.5)
else:
    A=frames('video1.mov',float(sys.argv[2]),float(sys.argv[3]),6); print(A.shape); Q=track(A,[(220,110),(330,150),(440,110),(560,160),(400,60)]); report('asleep',size(Q),6,0.7,3.5); y=Q[:,0,1]; print('patch near the top moves up and down by %.1f px (12 px = 1 mm)'%(np.percentile(y,97)-np.percentile(y,3)))

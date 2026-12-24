"""Sleeping film: width of the vertical shift of horizontal strips of the mantle (phase correlation between neighbouring pictures, summed)."""
import sys; sys.argv=['x','none']; 
import numpy as np, subprocess
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/pophale2023/'
def frames(f,t0,dur,fps,w=960,h=540):
    r=subprocess.run(['nice','-n','10','ffmpeg','-v','error','-threads','1','-ss',str(t0),'-i',K+f,'-t',str(dur),'-vf',f'fps={fps},scale={w}:{h},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,h,w).astype(np.float32)
def shift(a,b):
    w=np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1])); A=np.fft.rfft2((a-a.mean())*w); B=np.fft.rfft2((b-b.mean())*w); R=A.conj()*B; R/=np.abs(R)**0.7+1e-6; c=np.fft.irfft2(R,a.shape); j=np.unravel_index(c.argmax(),c.shape)
    out=[]
    for k,n in ((0,a.shape[0]),(1,a.shape[1])):
        i=j[k]; p=[c[tuple((i+o)%n if q==k else j[q] for q in (0,1))] for o in (-1,0,1)]; d=(p[0]-p[2])/(2*(p[0]-2*p[1]+p[2])+1e-9); v=i+d; out.append(v-n if v>n/2 else v)
    return out
fps=8; A=frames('video1.mov',0,60,fps); print(A.shape)
R={'mantle top':(40,130,180,520),'mantle middle':(100,200,220,560),'eye (head)':(240,420,680,860)}
Y={}
for n,(y0,y1,x0,x1) in R.items():
    s=np.array([shift(A[i][y0:y1,x0:x1],A[i+1][y0:y1,x0:x1]) for i in range(len(A)-1)]); Y[n]=np.cumsum(np.clip(s,-6,6),axis=0)
t=np.arange(len(A)-1)/fps
for n,s in Y.items():
    y=s[:,0]; b=np.convolve(np.pad(y,12,mode='edge'),np.ones(25)/25,'valid')[:len(y)]; q=np.convolve(y-b,np.ones(3)/3,'same')
    pk=[i for i in range(3,len(q)-3) if q[i]==q[max(0,i-3):i+4].max() and q[i]>0.3*q.std()]; d=np.diff(t[pk]); print(n,'| breaths',len(pk),'| median step %.2f s'%np.median(d),'| 10-90 %% %.2f to %.2f'%tuple(np.percentile(d,(10,90))),'| up and down %.1f px, 95 %%: %.1f px'%(2*np.abs(q).mean()*np.pi/2,np.percentile(q,97.5)-np.percentile(q,2.5)))

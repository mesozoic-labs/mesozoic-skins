"""Register the shell close-up (300 ppi original) on the overview (300 ppi original) by brute force, with free size, turn and place."""
import numpy as np
from PIL import Image
from scipy import ndimage as ni
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/'
g=np.asarray(Image.open(K+'t138img/i-007.png').convert('L')).astype(float)[:690]    # 26.55 px/mm
o=np.asarray(Image.open(K+'t138img/i-005.png').convert('L')).astype(float)
# search window on the overview: rear end of the body
X0,X1,Y0,Y1=400,600,1100,1185
up=4
t=ni.zoom(o[Y0:Y1,X0:X1],up,order=1)
def band(a,s1,s2): return ni.gaussian_filter(a,s1)-ni.gaussian_filter(a,s2)
T=band(t,3,20); T/=T.std()
from numpy.fft import rfft2,irfft2
def ncc(T,A,M):
    # masked template A (zero mean inside M) slid over T
    A=(A-A[M>0].mean())*M; n=M.sum(); sh=T.shape
    fT=rfft2(T); c=irfft2(fT*np.conj(rfft2(A,sh)),sh); m1=irfft2(fT*np.conj(rfft2(M.astype(float),sh)),sh); m2=irfft2(rfft2(T*T)*np.conj(rfft2(M.astype(float),sh)),sh)
    v=np.maximum(m2-m1*m1/n,1e-6); return c/np.sqrt(v*(A*A).sum())
gs=ni.gaussian_filter(g,2.0)
res=[]
# box of the shells on the close-up: x 135..980, y 175..525
bx0,bx1,by0,by1=120,1000,165,535
for r in np.arange(0.105,0.171,0.0025):       # overview px per close-up px
    for rot in np.arange(-8,8.1,1):
        th=np.radians(rot); s=r*up
        w=int((bx1-bx0)*s*1.12)+4; h=int((by1-by0)*s*1.25)+14
        if h>T.shape[0]-4 or w>T.shape[1]-4: continue
        yy,xx=np.mgrid[0:h,0:w]; u=(xx-w/2)/s; v=(yy-h/2)/s
        xs=(bx0+bx1)/2+np.cos(th)*u+np.sin(th)*v; ysrc=(by0+by1)/2-np.sin(th)*u+np.cos(th)*v
        A=ni.map_coordinates(ni.gaussian_filter(g,0.5/s),[ysrc,xs],order=1,mode='nearest'); A=band(A,3,20)
        M=((xs>bx0)&(xs<bx1)&(ysrc>by0)&(ysrc<by1)).astype(float)
        c=ncc(T,A,M)[:T.shape[0]-h+1,:T.shape[1]-w+1]
        k=np.unravel_index(np.argmax(c),c.shape); res.append((c[k],r,rot,X0+(k[1]+w/2)/up,Y0+(k[0]+h/2)/up))
res.sort(reverse=True)
for q in res[:12]: print('ncc %.3f  size %.4f  turn %.0f  centre %.1f %.1f  -> overview px/mm %.2f'%(*q,q[1]*26.554))
best={}
for q in res: best.setdefault(round(q[1],4),q)
for r in sorted(best): print('%.4f %.3f'%(r,best[r][0]),best[r][2:])

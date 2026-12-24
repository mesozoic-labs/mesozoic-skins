import subprocess,numpy as np
from skimage.feature import match_template
from skimage.transform import resize
from scipy.ndimage import gaussian_filter1d, zoom
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
V=R+'papers/amodio2021/video1.mp4'; W,H=640,480
raw=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',V,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
N=len(raw)//(W*H*3); RGB=np.frombuffer(raw,np.uint8)[:N*W*H*3].reshape(N,H,W,3)
F=RGB[...,1].astype(np.float32)
z=np.load(R+'work/amodio_track.npz'); idx=z['idx']; P=z['P']; c0=P[232-idx[0]].mean(0); x0,y0=int(c0[0]-80),int(c0[1]-60)
pts={'lowL':(130,206),'lowR':(222,208),'top':(150,90),'midL':(158,186),'midR':(248,160),'gL':(100,150),'r1':(262,134),'r2':(318,130),'m1':(200,186),'m2':(182,150),'eyeR':(22,128),'low3':(176,207),'low4':(192,207)}
names=list(pts); p0=np.array([(x0+x/2,y0+y/2) for x,y in pts.values()],float)
h,s=8,8
def crop(i,x,y,r): 
    x,y=int(round(x)),int(round(y)); return F[i][y-r:y+r+1,x-r:x+r+1]
def sub(r,i,j):
    def q(u,v,w):
        d=u-2*v+w; return 0. if abs(d)<1e-9 else float(np.clip(.5*(u-w)/d,-.5,.5))
    dy=q(r[i-1,j],r[i,j],r[i+1,j]) if 0<i<r.shape[0]-1 else 0.; dx=q(r[i,j-1],r[i,j],r[i,j+1]) if 0<j<r.shape[1]-1 else 0.
    return i+dy,j+dx
def follow(step,end):
    p=p0.copy(); out={232:(p.copy(),np.ones(len(p)))}; first=[crop(232,x,y,h).copy() for x,y in p]; fr=p0-np.round(p0)
    i=232
    while i!=end:
        j=i+step
        # common motion first (median), from the earlier coarse track
        g=P[j-idx[0]].mean(0)-P[i-idx[0]].mean(0) if idx[0]<=j<=idx[-1] else np.zeros(2)
        c=np.zeros(len(p))
        for k in range(len(p)):
            x,y=p[k]+g; X,Y=int(round(x)),int(round(y))
            if not(h+s<X<W-h-s-1 and h+s<Y<H-h-s-1): p[k]+=g; continue
            tp=0.5*crop(i,*p[k],h)+0.5*first[k]
            r=match_template(F[j][Y-h-s:Y+h+s+1,X-h-s:X+h+s+1],tp); a,b=np.unravel_index(np.argmax(r),r.shape); c[k]=r[a,b]; a,b=sub(r,a,b)
            if c[k]>0.5: p[k]=(X+b-s+fr[k][0]*0.5+(p[k][0]-round(p[k][0]))*0.5, Y+a-s+fr[k][1]*0.5+(p[k][1]-round(p[k][1]))*0.5)
            else: p[k]+=g
        out[j]=(p.copy(),c.copy()); i=j
    return out
A=follow(1,303); A.update(follow(-1,206))
I=np.array(sorted(A)); T=np.array([A[i][0] for i in I]); Q=np.array([A[i][1] for i in I])
print({n:round(float(q),2) for n,q in zip(names,np.median(Q,axis=0))})
np.savez(R+'work/amodio_spots.npz',I=I,T=T,Q=Q,names=np.array(names))
o=Image.new('RGB',(1920,900))
for k,i in enumerate((210,218,226,232,240,248,256,262,268,274,280,286,292,298,303)):
    t=T[list(I).index(i)]; c=np.median(t,axis=0); X0,Y0=int(c[0]-96),int(c[1]-75)
    b=Image.fromarray(RGB[i]).crop((X0,Y0,X0+192,Y0+150)).resize((384,300)); d=ImageDraw.Draw(b)
    for n,q in zip(names,t): x,y=(q-[X0,Y0]+.5)*2; d.ellipse([x-3,y-3,x+3,y+3],outline=(255,0,0)); d.text((x+4,y-6),n,fill=(255,255,0))
    d.text((4,2),f'{i/30:.2f}s',fill=(255,255,255)); o.paste(b,((k%5)*384,(k//5)*300))
o.save(R+'work/amodio_spots.png')

"""mv_kymo.py VIDEO OUT.png W H FPS seg [seg...]  : space-time picture of a video along lines x0,y0,x1,y1 (pixels of the W x H frame); time runs down"""
import sys,subprocess,numpy as np
from PIL import Image
v,out,W,H,fps=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
segs=[tuple(float(c) for c in s.split(',')) for s in sys.argv[6:]]
p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',v,'-vf',f'fps={fps},scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
rows=[[] for _ in segs]; n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    for r,(x0,y0,x1,y1) in zip(rows,segs):
        L=int(np.hypot(x1-x0,y1-y0)); t=np.linspace(0,1,L); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        # mean over 5 px across the line
        nx,ny=-(y1-y0)/L,(x1-x0)/L; s=0
        for k in (-2,-1,0,1,2):
            s=s+a[np.clip((y+k*ny).round().astype(int),0,H-1),np.clip((x+k*nx).round().astype(int),0,W-1)]
        r.append(s/5)
    n+=1
print('frames',n)
np.savez_compressed(out.replace('.png','.npz'),**{f's{i}':np.array(r,dtype=np.float32) for i,r in enumerate(rows)})
im=[np.repeat(np.array(r).clip(0,255).astype(np.uint8),2 if n<700 else 1,axis=0) for r in rows]
h=max(i.shape[0] for i in im); pad=np.full((h,8,3),255,np.uint8)
o=[]
for i in im: o+= [i,pad]
Image.fromarray(np.concatenate(o[:-1],axis=1)).save(out); print(Image.open(out).size)

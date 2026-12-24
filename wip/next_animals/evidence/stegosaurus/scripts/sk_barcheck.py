"""Fig 66-77 of M15: find scale bars and the bones, print the greatest length of every piece against the bar."""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; Image.MAX_IMAGE_PIXELS=None
for n in map(int,sys.argv[1:]):
    a=np.array(Image.open(E+'papers/maidment2015/figs/g%03d.png'%n).convert('L')).astype(int); bg=int(np.median(np.r_[a[0],a[-1],a[:,0],a[:,-1]])); m=np.abs(a-bg)>28
    m=nd.binary_closing(m,iterations=2); lab,k=nd.label(m); ob=nd.find_objects(lab); out=[]
    for i,o in enumerate(ob,1):
        h,w=o[0].stop-o[0].start,o[1].stop-o[1].start; ar=int((lab[o]==i).sum())
        if max(h,w)<60: continue
        fill=ar/(h*w); y,x=np.nonzero(lab[o]==i); P=np.c_[x,y][::max(1,len(x)//4000)].astype(float)
        th=np.radians(np.arange(0,180,1.)); L=[np.ptp(P@[np.cos(t),np.sin(t)]) for t in th]; out.append((o[1].start,o[0].start,w,h,round(fill,2),round(max(L)),int(np.degrees(th[int(np.argmax(L))]))))
    print('Fig',n,a.shape[::-1],'background',bg)
    for q in sorted(out,key=lambda q:(q[1]//200,q[0])): print('   x %d y %d w %d h %d fill %.2f greatest length %d at %d deg %s'%(*q,'<== BAR?' if (q[4]>.85 and (q[2]>8*q[3] or q[3]>8*q[2])) else ''))

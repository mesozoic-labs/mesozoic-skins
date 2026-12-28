# body outline of the MOR 693 volume model, Bates et al. 2009 (Palaeontologia Electronica 12.3.14A) Fig. 2: side (2.1), top (2.2) and front (2.3) view
import numpy as np, json
from PIL import Image
from scipy import ndimage as ni
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_skel/bates/'
a=np.asarray(Image.open(W+'b-000.png').convert('L')).astype(int)
def biggest(sub,th=235):
    m=sub<th; m=ni.binary_closing(m,iterations=2); lab,n=ni.label(m); ar=ni.sum(m,lab,range(1,n+1)); return ni.binary_fill_holes(lab==1+int(np.argmax(ar)))
side=np.zeros_like(a,bool); side[30:560,5:1400]=biggest(a[30:560,5:1400])
top=np.zeros_like(a,bool); top[610:820,5:1400]=biggest(a[610:820,5:1400])
front=np.zeros_like(a,bool); front[0:857,1470:1890]=biggest(a[0:857,1470:1890])
def ext(m):
    ys,xs=np.where(m); return xs.min(),xs.max(),ys.min(),ys.max()
print('side',ext(side),'top',ext(top),'front',ext(front))
np.savez_compressed(W+'masks.npz',side=side,top=top,front=front)
if __name__=='__main__':
    for x in list(range(20,1370,30)):
        ys=np.where(side[:,x])[0]; yt=np.where(top[:,x])[0]
        print(x,'side',(ys.min(),ys.max()) if len(ys) else None,'top',(yt.min(),yt.max(),yt.max()-yt.min()+1) if len(yt) else None)
    ys=np.where(front.any(1))[0]
    for y in range(ys.min(),ys.max(),30):
        r=front[y]; d=np.diff(np.concatenate([[0],r.astype(int),[0]])); s=np.where(d==1)[0]; e=np.where(d==-1)[0]
        print(y,[(int(p),int(q-1)) for p,q in zip(s,e) if q-p>3])

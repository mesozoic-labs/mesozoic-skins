# digitise the body outline, the spine line and the long bones of MOR 693 in Chure and Loewen 2020 Fig. 3E (mirrored: the animal faces right)
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ni
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(EV+'work_skel/cl2020/E_mirror.png').convert('RGB'); a=np.asarray(im).astype(int)
print(a.shape)
g=a.mean(2); black=(g<90); white=(g>235); m=~white
m=ni.binary_fill_holes(ni.binary_closing(m,iterations=2)); lab,n=ni.label(m); ar=ni.sum(m,lab,range(1,n+1)); k=1+int(np.argmax(ar)); m=lab==k
ys,xs=np.nonzero(m); print('body box',xs.min(),xs.max(),ys.min(),ys.max(),'area',m.sum())
np.savez_compressed(EV+'work_skel/cl2020/mor693_mask.npz',m=m)
PX=480.5; hx,hy=1857,288
for x in range(xs.min(),xs.max()+1,40):
    r=np.nonzero(m[:,x])[0]
    if len(r)==0: continue
    # runs
    br=np.nonzero(np.diff(r)>1)[0]; st=np.r_[r[0],r[br+1]]; en=np.r_[r[br],r[-1]]
    print(x,round((x-hx)/PX,3),[(int(s),int(e)) for s,e in zip(st,en)])

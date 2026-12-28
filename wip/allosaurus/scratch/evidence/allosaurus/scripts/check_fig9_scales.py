# Do the scale bars of Hendrickx et al. 2022 Fig. 9 agree with each other? Template match of panel D in panel C and of panel B in panel A.
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.feature import match_template
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'papers/hendrickx2022/figs/p17-000.png').convert('L'); W,H=im.size; k=W/1700
def crop(x0,y0,x1,y1): return im.crop(tuple(int(round(v*k)) for v in (x0,y0,x1,y1)))
def best(big,small,scales,name):
    b=np.asarray(big,float); b=b-ndi.gaussian_filter(b,12); r=[]
    for s in scales:
        t=small.resize((max(8,int(small.width/s)),max(8,int(small.height/s))),Image.LANCZOS); t=np.asarray(t,float); t=t-ndi.gaussian_filter(t,12)
        if t.shape[0]>=b.shape[0] or t.shape[1]>=b.shape[1]: continue
        m=match_template(b,t); i=np.unravel_index(m.argmax(),m.shape); r.append((float(m.max()),float(s),int(i[1]/k),int(i[0]/k)))
    r.sort(reverse=True); print(name,r[:6])
C=crop(822,12,1404,448); D=crop(1417,90,1690,415)
best(C,D,np.arange(1.4,4.6,0.05),'D in C: (score, how many times larger D is drawn, x, y)')
A=crop(10,14,798,205); Bp=crop(12,250,660,450)
best(A,Bp,np.arange(1.4,4.6,0.05),'B in A')

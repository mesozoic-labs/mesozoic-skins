"""rimcount.py: unwrap the face-on suckers of Octopus vulgaris (Tramacere et al. 2014, Beilstein J. Nanotechnol. 5:561, Fig. 1a) and count rim folds and radial grooves."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import find_peaks
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=np.asarray(Image.open(b+'papers/tramacere2014_hairy/img/h-000.png').convert('RGB')).astype(float)[0:262,0:463]
g=im.mean(-1)
def unwrap(cx,cy,R,nr=120,nt=1440):
    t=np.linspace(0,2*np.pi,nt,endpoint=False); r=np.linspace(0,R,nr)
    X=cx+np.outer(r,np.cos(t)); Y=cy+np.outer(r,np.sin(t))
    return np.stack([ndi.map_coordinates(im[...,c],[Y,X],order=1,mode='nearest') for c in range(3)],-1)
res=[]
for name,cx,cy,R in [('big',139,151,102),('mid',326,221,82),('small',381,93,52)]:
    u=unwrap(cx,cy,R); Image.fromarray(np.kron(u.astype(np.uint8)[::-1],np.ones((3,1,1),np.uint8))).save(b+f'work_surface/sucker/unwrap_{name}.png')
    prof=u.mean(-1).mean(1); print(name,[int(v) for v in prof[::6]])
Image.fromarray(im.astype(np.uint8)).resize((463*4,262*4),Image.LANCZOS).save(b+'work_surface/sucker/h1a_x4.png')

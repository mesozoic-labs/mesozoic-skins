import numpy as np
from PIL import Image
from skimage.feature import match_template
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
import glob
print(glob.glob(B+'papers/chure_loewen2020_fig/hi/p09*')+glob.glob(B+'papers/chure_loewen2020_fig/hi/p9*'))
f=(glob.glob(B+'papers/chure_loewen2020_fig/hi/p09*')+glob.glob(B+'papers/chure_loewen2020_fig/hi/p9*'))[0]
im=Image.open(f).convert('L'); t=Image.open(B+'work_head/cl4_orbitB.png').convert('L'); print(im.size,t.size)
best=None
W0=im.width; 
S=im.resize((im.width//4,im.height//4)); A=np.asarray(S,float)
for k in np.arange(.05,.40,.01):
    q=t.resize((max(8,int(t.width*k)),max(8,int(t.height*k)))); q=np.asarray(q,float)
    if q.shape[0]>=A.shape[0] or q.shape[1]>=A.shape[1]: continue
    m=match_template(A,q); i=np.unravel_index(np.argmax(m),m.shape)
    if best is None or m[i]>best[0]: best=(m[i],k,i)
print(best); k=best[1]*4; print('crop scale: 1 px of crop =',k,'px of the figure; corner',[c*4 for c in best[2]][::-1])

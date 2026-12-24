import numpy as np
from PIL import Image
from scipy import ndimage as ndi
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/maid/'
for f in ('im-000.jpg','im-002.jpg','im-005.jpg','im-007.jpg','im-009.jpg','im-011.jpg'):
    a=np.asarray(Image.open(b+f).convert('L')).astype(int); m=a<235; m=ndi.binary_opening(m); l,n=ndi.label(m,np.ones((3,3))); o=ndi.find_objects(l); L=[]
    for i,s in enumerate(o):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start; ar=(l[s]==i+1).sum()
        if ar>900: L.append((s[1].start,s[0].start,w,h,round(ar/w/h,2),round(a[s][l[s]==i+1].mean())))
    bar=[q for q in L if q[4]>.95 and q[5]<40 and (q[2]>2.0*q[3] or q[3]>2.0*q[2])]
    print(f,'BAR',bar)
    if bar:
        B=max(bar[0][2],bar[0][3])
        for q in L:
            if q not in bar and q[2]*q[3]>8000: print('   x%d y%d  w %.2f h %.2f bars'%(q[0],q[1],q[2]/B,q[3]/B))

"""Breadth of the mantle over its length in the swimming octopus (video of Amodio et al. 2021): enlarged pictures with a grid."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import av, glob
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
f=glob.glob(K+'papers/amodio2021*/video1.mp4')[0]
want=[7.43,8.07,8.33,8.77]
c=av.open(f); st=c.streams.video[0]; st.thread_count=1
got={}
c.seek(int(6.5/st.time_base),stream=st)
for fr in c.decode(st):
    t=float(fr.pts*st.time_base)
    for w in want:
        if w not in got and t>=w-0.017: got[w]=(t,fr.to_image())
    if t>max(want)+0.1: break
print({w:(round(a,3),im.size) for w,(a,im) in got.items()})
np.save(K+'work_check/amodio_sizes.npy',np.array(list(got.values())[0][1].size))
for w,(a,im) in got.items(): im.save(K+f'work_check/amodio_{w:.2f}.png')

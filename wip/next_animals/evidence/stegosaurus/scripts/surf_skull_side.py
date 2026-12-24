import numpy as np, sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from PIL import Image
import surf_skull_view as v
W=v.W; P=v.P
box=(-160,225,-90,70)
# only the outer shell of one side: keep points within 26 mm of the outermost surface found in a 14 mm window
from scipy import ndimage as nd
def shell(sgn,depth):
    s=P[:,1]*sgn; g=np.full((40,20),-99.); i=((P[:,0]+165)/10).astype(int).clip(0,39); j=((P[:,2]+90)/8).astype(int).clip(0,19); np.maximum.at(g,(i,j),s); g=nd.maximum_filter(g,(3,3)); return s>g[i,j]-depth
a=[]
for sgn in(-1,1):
    k=shell(sgn,22)&(P[:,1]*sgn>4); Q=P[k]; a.append(v.view(Q[:,0],Q[:,2],Q[:,1]*sgn,box,3))
I=Image.new('RGB',(a[0].width,a[0].height*2+8),'white'); I.paste(a[0],(0,0)); I.paste(a[1],(0,a[0].height+8)); I.save(W+'sk_shell.png'); print(I.size)

# spacing of the ribs on the inner side of the brow crest and length of the lumps of the nasal rim, Madsen 1976 Plate 5 (bar 10 cm)
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.signal import find_peaks
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
g=np.asarray(Image.open(B+'work_surface/m73_crop.png').convert('L'),float); g=gaussian_filter(g,7); S=5.888
def prof(a,b,n=600):
    t=np.linspace(0,1,n); x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; L=np.hypot(b[0]-a[0],b[1]-a[1])/S
    v=map_coordinates(g,[y,x],order=1); p,_=find_peaks(v,prominence=9); d=p/(n-1)*L; return L,np.round(d,1),np.round(np.diff(d),1)
for a,b in (((95,300),(400,95)),((110,320),(330,60)),((130,300),(420,130)),((85,270),(250,60))): print('ribs',a,b,*prof(a,b))
for a,b in (((130,700),(600,730)),((250,690),(600,740)),((200,700),(560,715))): print('rim',a,b,*prof(a,b))

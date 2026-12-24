import numpy as np
from PIL import Image
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/jimenez2021_tremoctopus/'
A=np.asarray(Image.open(b+'zookeys-1012-055-g002.jpg').convert('RGB')).astype(float); B=np.asarray(Image.open(b+'zookeys-1012-055-g003.jpg').convert('RGB')).astype(float)
def s(n,A,x0,y0,x1,y1):
    p=A[y0:y1,x0:x1].reshape(-1,3); L=p.mean(1); print('%-40s mid %s pale10%% %s dark10%% %s'%(n,np.median(p,0).astype(int),np.median(p[L>=np.percentile(L,90)],0).astype(int),np.median(p[L<=np.percentile(L,10)],0).astype(int)))
s('living, underside of mantle (A)',A,90,40,150,75); s('living, underside (B)',A,325,155,365,185); s('living, web translucent (H)',A,120,470,190,520); s('living, web over water (G)',A,585,290,690,370)
k=756/860.
s('fresh dead, back of mantle',B,int((1085-870)*k),int(40*k),int((1120-870)*k),int(80*k)); s('fresh dead, underside of mantle',B,int((1390-870)*k),int(25*k),int((1425-870)*k),int(55*k)); s('fresh dead, web back',B,int((1150-870)*k),int(220*k),int((1200-870)*k),int(260*k))

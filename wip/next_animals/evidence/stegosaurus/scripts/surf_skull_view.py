import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'
P=np.load(W+'skull_cloud.npy'); r=3.0
def view(u,v,d,box,sp=2):
    H=int((box[3]-box[2])*r); X=int((box[1]-box[0])*r); Z=np.full((H,X),-1e9)
    a=((u-box[0])*r).astype(int); b=((box[3]-v)*r).astype(int)
    for i in range(-sp,sp+1):
        for j in range(-sp,sp+1):
            if i*i+j*j>sp*sp+1: continue
            x=a+i; y=b+j; k=(x>=0)&(x<X)&(y>=0)&(y<H); np.maximum.at(Z,(y[k],x[k]),d[k])
    m=Z>-1e8; Z2=np.where(m,Z,np.nan); 
    F=np.where(m,Z,0); w=nd.gaussian_filter(m.astype(float),1.6); G=nd.gaussian_filter(F,1.6)/np.maximum(w,1e-6)
    gy,gx=np.gradient(G); s=(-gx*-.5+ -gy*-.8*-1)*1.3; s=1/np.sqrt(1+(gx*r)**2+(gy*r)**2)*(1+ .5*gx*r*.6 + .8*gy*r*.6); s=np.clip(.25+.6*s,0,1)
    dep=(G-np.nanmin(Z2))/(np.nanmax(Z2)-np.nanmin(Z2)); im=np.full((H,X,3),255,np.uint8); c=(s*(.35+.65*dep)*255); im[m]=np.stack([c]*3,-1)[m]
    I=Image.fromarray(im); q=ImageDraw.Draw(I)
    for k in range(int(np.ceil(box[0]/20)),int(box[1]/20)+1):
        x=(k*20-box[0])*r; q.line([(x,0),(x,H)],fill=(120,120,220) if k%5 else (220,60,60)); q.text((x+2,2),str(k*20),fill=(0,0,160))
    for k in range(int(np.ceil(box[2]/20)),int(box[3]/20)+1):
        y=(box[3]-k*20)*r; q.line([(0,y),(X,y)],fill=(120,120,220) if k%5 else (220,60,60)); q.text((2,y+1),str(k*20),fill=(160,0,0))
    return I
view(P[:,0],P[:,2],-P[:,1],(-160,225,-90,70)).save(W+'sk_right.png')
view(P[:,0],P[:,2],P[:,1],(-160,225,-90,70)).save(W+'sk_left.png')   # left side seen from the left but NOT mirrored: forward still at the right (looking through)
view(P[:,0],P[:,1],P[:,2],(-160,225,-90,90)).save(W+'sk_top.png')
view(P[:,1],P[:,2],P[:,0],(-95,95,-90,70)).save(W+'sk_front.png')

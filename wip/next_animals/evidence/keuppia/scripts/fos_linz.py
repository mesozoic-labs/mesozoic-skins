import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as nd
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/t73/'
im=np.asarray(Image.open(K+'linz_uv_300_bright.png').convert('RGB')).astype(float)
def crop(x0,y0,x1,y1,z,o,st=50):
    a=im[y0:y1,x0:x1]
    b=np.stack([nd.gaussian_filter(a[...,k],1.2) for k in range(3)],-1)
    lo=np.stack([nd.gaussian_filter(a[...,k],40) for k in range(3)],-1)
    c=np.clip(128+(b-lo)*3.2,0,255).astype('uint8')
    I=Image.fromarray(np.hstack([np.clip(b*1.5,0,255).astype('uint8'),c])); I=I.resize((int(I.width*z),int(I.height*z)),Image.LANCZOS); d=ImageDraw.Draw(I)
    w=x1-x0
    for k in range(2):
        for x in range((x0//st+1)*st,x1,st):
            X=(x-x0+k*w)*z; d.line([(X,0),(X,I.height)],fill=(0,160,255)); d.text((X+2,2),str(x),fill=(255,0,0))
    for y in range((y0//st+1)*st,y1,st):
        Y=(y-y0)*z; d.line([(0,Y),(I.width,Y)],fill=(0,160,255)); d.text((2,Y+1),str(y),fill=(255,0,0))
    I.save(K+o); print(I.size)
crop(300,250,560,1000,1.9,'z_mid.png'); crop(1090,250,1400,1000,1.7,'z_right.png')

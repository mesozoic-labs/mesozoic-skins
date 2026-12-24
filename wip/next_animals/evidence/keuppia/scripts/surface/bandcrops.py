from PIL import Image, ImageDraw
import numpy as np
from skimage import filters
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/f21/'
im=Image.open(base+'fig8c_in_1k_frame.png').convert('RGB')
def crop(name,box,z=1.0):
    c=np.asarray(im.crop(box)).astype(float)
    g=filters.gaussian(c,2.2,channel_axis=2,preserve_range=True)
    lo=np.array([10,8,0.]); hi=np.array([120,115,75.])
    v=np.clip((g-lo)/(hi-lo),0,1)**0.9
    o=Image.fromarray((v*255).astype('uint8'))
    if z!=1: o=o.resize((int(o.width*z),int(o.height*z)),Image.LANCZOS)
    d=ImageDraw.Draw(o)
    # grid ticks every 100 px of the frame
    for x in range((box[0]//100+1)*100,box[2],100):
        X=(x-box[0])*z; d.line([(X,0),(X,8)],fill=(255,0,0)); d.text((X+2,8),str(x-1500),fill=(255,255,255))
    for y in range((box[1]//100+1)*100,box[3],100):
        Y=(y-box[1])*z; d.line([(0,Y),(8,Y)],fill=(255,0,0)); d.text((10,Y-5),str(y-900),fill=(255,255,255))
    o.save(base+name)
crop('b8_1.png',(1290,1290,2300,1830),1.6)
crop('b8_2.png',(2200,1560,3300,2150),1.5)
crop('b8_3.png',(3150,1850,4130,2350),1.6)

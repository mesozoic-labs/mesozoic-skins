import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a,b,w=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=Image.open(a).convert('RGB')
if len(sys.argv)>4:
    x0,y0,x1,y1=[float(v) for v in sys.argv[4:8]]
    if max(x0,y0,x1,y1)<=1.0: x0,x1=x0*im.width,x1*im.width; y0,y1=y0*im.height,y1*im.height
    im=im.crop((int(x0),int(y0),int(x1),int(y1)))
s=w/im.width; im=im.resize((w,int(im.height*s)),Image.LANCZOS); im.save(b,quality=92); print(b,im.size,'scale',s)

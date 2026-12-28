# convert jp2 page of Gilmore 1920 to png/jpg, with optional crop and scale
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
src,dst=sys.argv[1:3]
im=Image.open(src).convert('RGB')
if len(sys.argv)>3:
    s=float(sys.argv[3])
    box=None
    if len(sys.argv)>7:
        x0,y0,x1,y1=[int(v) for v in sys.argv[4:8]]
        im=im.crop((x0,y0,x1,y1))
    if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
im.save(dst,quality=92)
print(dst,im.size)

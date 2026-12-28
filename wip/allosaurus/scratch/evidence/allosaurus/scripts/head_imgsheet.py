import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[]
for f in fs:
    im=Image.open(f).convert('RGB'); sz=im.size; im.thumbnail((w,w)); ims.append((f.split('/')[-1]+' %dx%d'%sz,im))
rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*w,rows*(w+14)),'white'); D=ImageDraw.Draw(S)
for n,(k,i) in enumerate(ims):
    x=(n%cols)*w;y=(n//cols)*(w+14); S.paste(i,(x,y+14)); D.text((x+2,y+1),k,fill='black')
S.save(out,quality=88); print(out,S.size)

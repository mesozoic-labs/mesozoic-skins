import sys
from PIL import Image, ImageOps
a,b,x0,y0,x1,y1,z,out=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:8]),sys.argv[8]
A=Image.open(a).convert('RGB'); B=Image.open(b).convert('RGB')
c=(int(x0),int(y0),int(x1),int(y1))
def f(i):
    i=i.crop(c); i=ImageOps.autocontrast(i,cutoff=1); return i.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS)
A,B=f(A),f(B); W=Image.new('RGB',(A.width+B.width+10,A.height),'white'); W.paste(A,(0,0)); W.paste(B,(A.width+10,0)); W.save(out); print(W.size)

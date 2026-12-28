import sys, fitz
from PIL import Image
doc=fitz.open(sys.argv[1]); out=sys.argv[2]
boxes=[(int(a.split(':')[0]),[float(v) for v in a.split(':')[1].split(',')]) for a in sys.argv[3:]]
ims=[]
for p,(x0,y0,x1,y1) in boxes:
    pg=doc[p-1]; r=pg.rect; clip=fitz.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1)
    pm=pg.get_pixmap(dpi=700,clip=clip); im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples); ims.append(im)
W=max(i.width for i in ims); H=sum(i.height+6 for i in ims); S=Image.new('RGB',(W,H),'white'); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height+6
if S.width>1900: S=S.resize((1900,int(S.height*1900/S.width)))
S.save(out); print(out,S.size)

# contact sheet of PDF pages: head_sheet.py pdf first last dpi out cols
import sys, fitz
from PIL import Image, ImageDraw
pdf,a,b,dpi,out,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6])
d=fitz.open(pdf); ims=[]
for k in range(a-1,min(b,len(d))):
    pm=d[k].get_pixmap(dpi=dpi,colorspace=fitz.csGRAY); ims.append((k+1,Image.frombytes('L',(pm.width,pm.height),pm.samples)))
w=max(i.width for _,i in ims);h=max(i.height for _,i in ims);rows=(len(ims)+cols-1)//cols
S=Image.new('L',(cols*w,rows*(h+12)),255);D=ImageDraw.Draw(S)
for n,(k,i) in enumerate(ims):
    x=(n%cols)*w;y=(n//cols)*(h+12);S.paste(i,(x,y+12));D.text((x+2,y),str(k),fill=0)
S.save(out);print(out,S.size)

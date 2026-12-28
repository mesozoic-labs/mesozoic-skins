import sys,glob
from PIL import Image,ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); cell=int(sys.argv[3]); files=sys.argv[4:]
rows=(len(files)+cols-1)//cols
W=Image.new('RGB',(cols*cell,rows*(cell+16)),'white'); d=ImageDraw.Draw(W)
for k,f in enumerate(files):
    im=Image.open(f).convert('RGB'); im.thumbnail((cell-6,cell-6))
    x=(k%cols)*cell; y=(k//cols)*(cell+16)
    W.paste(im,(x+3,y+14)); d.text((x+3,y+1),f.split('/')[-1],fill='black')
W.save(out,quality=88); print(W.size)

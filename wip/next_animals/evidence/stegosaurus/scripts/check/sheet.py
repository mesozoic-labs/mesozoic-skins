import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); w=int(sys.argv[3]); h=int(sys.argv[4]); fs=sys.argv[5:]
rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*(h+14)),'white'); d=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); im.thumbnail((w-4,h-4)); x=(i%cols)*w; y=(i//cols)*(h+14)
    S.paste(im,(x+2,y+14)); d.text((x+3,y+1),f.split('/')[-1][:int(w/6)],fill='red')
S.save(out); print(S.size)

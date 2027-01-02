import sys
from PIL import Image
out,cols,*files=sys.argv[1:]; cols=int(cols)
ims=[Image.open(f).convert("RGB") for f in files]
w=max(i.width for i in ims); h=max(i.height for i in ims)
rows=(len(ims)+cols-1)//cols
S=Image.new("RGB",(w*cols,h*rows))
for k,i in enumerate(ims): S.paste(i,((k%cols)*w,(k//cols)*h))
S.save(out)

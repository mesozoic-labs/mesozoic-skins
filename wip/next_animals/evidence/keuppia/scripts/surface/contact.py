import sys,glob
from PIL import Image
fs=sorted(glob.glob(sys.argv[1])); n=int(sys.argv[3]); ims=[Image.open(f).convert('RGB') for f in fs]
w=max(i.width for i in ims); h=max(i.height for i in ims); r=-(-len(ims)//n)
S=Image.new('RGB',(w*n,h*r),'white')
for k,i in enumerate(ims): S.paste(i,((k%n)*w,(k//n)*h))
S.save(sys.argv[2]); print(S.size,len(ims))

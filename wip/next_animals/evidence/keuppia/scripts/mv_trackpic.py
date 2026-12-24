import sys,subprocess,io,numpy as np
from PIL import Image, ImageDraw
v,f,out=sys.argv[1],sys.argv[2],sys.argv[3]; W,H=int(sys.argv[4]),int(sys.argv[5]); box=[int(c) for c in sys.argv[6].split(',')]; idx=[int(c) for c in sys.argv[7].split(',')]; cols=int(sys.argv[8])
z=np.load(f); T=z['T']; fps=float(z['fps']); f0=int(z['f0'])
ims=[]
for i in idx:
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{i/fps:.4f}','-i',v,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    a=Image.frombytes('RGB',(W,H),r[:W*H*3]); d=ImageDraw.Draw(a)
    for k,(x,y) in enumerate(T[i-f0]):
        d.ellipse([x-2.5,y-2.5,x+2.5,y+2.5],outline=(255,0,0)); d.text((x+3,y-5),str(k),fill=(255,255,255))
    d.text((box[0]+6,box[1]+4),f'{i/fps:.2f} s',fill=(255,255,0)); ims.append(a.crop(box))
w,h=ims[0].size; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*rows))
for k,a in enumerate(ims): o.paste(a,((k%cols)*w,(k//cols)*h))
o.save(out); print(o.size)

"""mv_grid.py VIDEO OUT.png COLS ZOOM STEP t:x0:y0:x1:y1 ... : enlarged crops of single video frames with a pixel grid (numbers are pixels of the full frame)"""
import sys,subprocess,io
from PIL import Image, ImageDraw
v,out,cols,zoom,step=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); ims=[]
for s in sys.argv[6:]:
    t,*b=s.split(':'); b=[int(c) for c in b]
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',t,'-i',v,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    a=Image.open(io.BytesIO(r)).convert('RGB').crop(b); a=a.resize((int(a.width*zoom),int(a.height*zoom)),Image.BICUBIC); d=ImageDraw.Draw(a)
    for x in range((b[0]//step+1)*step,b[2],step): X=(x-b[0])*zoom; d.line([(X,0),(X,a.height)],fill=(255,255,0) if x%(2*step)==0 else (140,140,0)); d.text((X+2,1),str(x),fill=(255,255,255))
    for y in range((b[1]//step+1)*step,b[3],step): Y=(y-b[1])*zoom; d.line([(0,Y),(a.width,Y)],fill=(255,255,0) if y%(2*step)==0 else (140,140,0)); d.text((1,Y+1),str(y),fill=(255,255,255))
    d.text((a.width-60,a.height-14),t+' s',fill=(255,80,80)); ims.append(a)
w=max(i.width for i in ims); h=max(i.height for i in ims); rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(w*cols+4*(cols-1),h*rows+4*(rows-1)))
for k,a in enumerate(ims): o.paste(a,((k%cols)*(w+4),(k//cols)*(h+4)))
o.save(out); print(o.size)

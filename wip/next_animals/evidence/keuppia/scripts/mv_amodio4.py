import subprocess,numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
V=R+'papers/amodio2021/video1.mp4'; W,H=640,480
raw=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',V,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
RGB=np.frombuffer(raw,np.uint8)[:(len(raw)//(W*H*3))*W*H*3].reshape(-1,H,W,3)
z=np.load(R+'work/amodio_spots.npz'); I=list(z['I']); T=z['T']; n=list(z['names']); a=n.index('gL'); b=n.index('r2')
fr=[('widest',223),('narrowest',242),('widest',250),('narrowest',263),('widest',269),('narrowest',283),('widest',293),('',303)]
o=Image.new('RGB',(2000,1000))
for k,(lab,i) in enumerate(fr):
    p=T[I.index(i)]; c=np.median(p,axis=0); u=p[b]-p[a]; ang=np.degrees(np.arctan2(u[1],u[0]))
    im=Image.fromarray(RGB[i]).rotate(ang,center=tuple(c),resample=Image.BICUBIC); X0,Y0=c[0]-88,c[1]-66
    q=im.transform((500,500),Image.AFFINE,(0.3,0,c[0]-88,0,0.3,c[1]-80),resample=Image.BICUBIC); d=ImageDraw.Draw(q)
    for y in range(0,500,50): d.line([(0,y),(8,y)],fill=(255,255,0)); d.line([(492,y),(500,y)],fill=(255,255,0))
    d.text((12,6),f'{i/30:.2f}s {lab}',fill=(255,255,255)); o.paste(q,((k%4)*500,(k//4)*500))
o.save(R+'work/amodio_widths.png')

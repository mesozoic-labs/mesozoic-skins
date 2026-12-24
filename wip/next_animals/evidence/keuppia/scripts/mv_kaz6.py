import json,numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/kaz/'
F=dict(a='p4_24',b='p4_00',c='p4_06',d='p4_13',e='p4_19',f='p4_27',g='p4_03',h='p4_09',i='p4_16',j='p4_23')
J=json.load(open(R+'arms.json')); S=J['scale_px_per_mm']; w=Image.new('RGB',(2410,1812),(255,0,0))
for n,f in enumerate('dghj'):
    im=Image.open(R+F[f]+'.png').convert('RGB'); im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),0.45); d=ImageDraw.Draw(im); b=J['base'][f]
    for k,v in J['arms'][f].items():
        p=[(b[0]+x*S,b[1]-y*S) for x,y in v['line']]; d.line(p,fill=(0,0,0),width=1); d.text(p[-1],k,fill=(0,0,0))
        q=v['line']; 
    w.paste(im,((n%2)*1210,(n//2)*911))
w.save(R+'overlay.png')
for f in 'defghij':
    a=[]
    for k,v in J['arms'][f].items():
        q=np.array(v['line']); m=q[len(q)//2]-q[2]; t=q[-1]-q[2]; a.append((k,round(np.degrees(np.arctan2(m[1],m[0]))),round(np.degrees(np.arctan2(t[1],t[0]))),round(float(np.hypot(*t)/v['length_mm']),2)))
    print(f,'arm, direction of the inner half, of base to tip, chord/length',a)

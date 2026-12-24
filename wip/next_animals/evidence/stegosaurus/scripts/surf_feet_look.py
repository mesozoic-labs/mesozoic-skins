import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
O=json.load(open(D+'surface.json'))['outlines']; f=ImageFont.load_default(20)
im=Image.new('RGB',(2300,1100),'white'); d=ImageDraw.Draw(im)
x=0
for n,k in (('stegopodus_hindfoot',1.),('stegopodus_forefoot',1.),('sole_hindfoot_PBS2',1.),('print_forefoot_PBS5',1.),('hoof_bone_hindfoot_top',4.),('hoof_bone_hindfoot_side',4.)):
    P=np.array(O[n]['points'],float); lo,hi=P.min(0),P.max(0); w=(hi[1]-lo[1])*k if 'side' not in n else (hi[0]-lo[0])*k
    if 'side' in n: q=np.c_[x+20+(P[:,0]-lo[0])*k,600-(P[:,1]-lo[1])*k]
    else: q=np.c_[x+20+(hi[1]-P[:,1])*k,60+(hi[0]-P[:,0])*k]       # x forward up on the page, y (left) to the left
    d.line([tuple(p) for p in q]+[tuple(q[0])],fill='black',width=2); d.text((x+20,20),n,fill='black',font=f); print(n,lo,hi,len(P)); x+=int(w)+60
im.save(D+'work_surface/feet_look.png')

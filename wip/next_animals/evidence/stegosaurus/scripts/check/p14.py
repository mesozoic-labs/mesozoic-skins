import json,numpy as np
from PIL import Image,ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
S=json.load(open(B+'skeleton.json')); H=json.load(open(B+'surface.json'))
im=Image.new('RGB',(1500,900),'white'); d=ImageDraw.Draw(im); X0=0
for j,n in enumerate((13,14,15)):
    for src,k,c in ((S,'plate_%02d_side'%n,'black'),(H,'plate_%02d_living_horn'%n,'red')):
        O=np.array(src['outlines'][k]['points'],float); d.line([tuple(q) for q in np.c_[O[:,0]*.7+260+j*480,780-O[:,1]*.9]]+[(O[0,0]*.7+260+j*480,780-O[0,1]*.9)],fill=c)
        print(k,O.min(0).round(),O.max(0).round(),'lowest pts x',O[O[:,1]<O[:,1].min()+12][:,0].round().tolist()[:6],'...')
    d.line([(260+j*480,0),(260+j*480,900)],fill='blue'); p=S['recommendation']['plates'][n-1]
    for y in (20,60,104,111,150):
        O=np.array(S['outlines']['plate_%02d_side'%n]['points'],float); c=[]
        for a,b in zip(O,np.roll(O,-1,0)):
            if (a[1]-y)*(b[1]-y)<0: c.append(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]))
        print('  width at',y,[round(q) for q in sorted(c)])
    print({k:p[k] for k in('base_middle_bone','base_rear_bone','base_front_bone','skin_middle','skin_rear','skin_front','apex')}, S['outlines']['plate_%02d_side'%n]['note'][:500])
im.save(B+'work_check/look/p13_15.png')

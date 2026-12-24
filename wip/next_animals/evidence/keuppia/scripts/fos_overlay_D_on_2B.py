import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
from fos_drawing import D,A
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
z=4; im=Image.open(K+'papers/pharyngula2009/i-b968a0c8d751e5c216402f356d677757-keuppia_lg.jpeg').convert('RGB').crop((430,0,878,898)); im=im.resize((im.width*z,im.height*z),Image.LANCZOS)
d=ImageDraw.Draw(im); f=lambda p:[((x-430)*z,y*z) for x,y in p]
cols=[(255,0,0),(0,140,255),(0,180,0),(255,0,255),(255,140,0),(0,190,190),(150,80,255),(200,160,0)]
for k,(n,p) in enumerate(D.items()):
    q=f(p); 
    if n in ('eye_left','eye_right','buccal_mass','leaked_ink','ink_sac','blade_left','blade_right'): q.append(q[0])
    d.line(q,fill=cols[k%8],width=3)
for k,(n,a) in enumerate(A.items()):
    for e in ('outer','inner','tip_dotted'):
        if e in a: d.line(f(a[e]),fill=cols[k%8],width=3)
im.save(K+'work_fossils/holo/D_check.png'); im.crop((0,0,1792,2000)).save(K+'work_fossils/holo/D_check_top.png'); im.crop((0,1800,1792,3592)).save(K+'work_fossils/holo/D_check_low.png')

"""Recommended half profiles of a sucker (unit = rim diameter), drawn over the two traced sections of Octopus vulgaris."""
import json, numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
o=json.load(open(K+'surface.json'))['outlines']
# r, z ; z = 0 at the rim plane, + into the arm
FREE=dict(dish=[[0.42,0.02],[0.38,0.06],[0.31,0.13],[0.22,0.21],[0.14,0.27],[0.105,0.30]],
 rim=[[0.42,0.02],[0.44,0.004],[0.465,0.0],[0.49,0.015],[0.50,0.045],[0.49,0.08],[0.46,0.11]],
 outside=[[0.46,0.11],[0.455,0.16],[0.44,0.22],[0.41,0.29],[0.405,0.34],[0.43,0.41],[0.45,0.48],[0.455,0.54],[0.48,0.60],[0.54,0.65],[0.64,0.68]],
 hidden_neck_and_cup=[[0.105,0.30],[0.11,0.40],[0.17,0.46],[0.28,0.52],[0.35,0.60],[0.35,0.69],[0.28,0.74],[0.18,0.74],[0.13,0.69],[0.06,0.63],[0.0,0.62]])
ATT=dict(dish=[[0.33,0.0],[0.31,0.045],[0.23,0.09],[0.17,0.14],[0.15,0.20]],
 rim=[[0.33,0.0],[0.50,0.0],[0.505,0.02],[0.49,0.05]],
 outside=[[0.49,0.05],[0.46,0.11],[0.42,0.18],[0.395,0.25],[0.41,0.32],[0.45,0.40],[0.47,0.47],[0.50,0.55],[0.60,0.62]],
 hidden_neck_and_cup=[[0.15,0.20],[0.155,0.27],[0.19,0.33],[0.25,0.375],[0.22,0.385],[0.15,0.34],[0.07,0.28],[0.0,0.26]])
json.dump(dict(free=FREE,attached=ATT),open(K+'work_surface/suckershape.json','w'))
S=560; im=Image.new('RGB',(1500,760),'white'); D=ImageDraw.Draw(im)
def draw(P,cx,col,w): 
    for k,p in P.items():
        for s in (1,-1): D.line([(cx+s*r*S,60+z*S) for r,z in p],fill=col,width=w)
def tr(name,cx,f,col):
    p=np.array(o[name]['points'],float); q=f(p); D.line([(cx+a*S,60+b*S) for a,b in q],fill=col,width=3)
rel=lambda p: np.c_[p[:,0]/7.84,(p[:,1]+0.82)/7.84]
for n in o:
    if n.startswith('sucker_relaxed'): tr(n,380,rel,(150,150,150))
    if n.startswith('sucker_attached'): tr(n,1110,lambda p:p,(150,150,150))
draw(FREE,380,(200,0,0),3); draw(ATT,1110,(200,0,0),3)
D.text((200,20),'free sucker: grey = relaxed section, O. vulgaris; red = recommended',fill='black'); D.text((930,20),'attached sucker: grey = MR section; red = recommended',fill='black')
D.line([(40,720),(40+S,720)],fill='black',width=4); D.text((250,700),'1 rim diameter',fill='black')
im.save(K+'figures/surface/sucker_profile_recommended_over_sections.png')

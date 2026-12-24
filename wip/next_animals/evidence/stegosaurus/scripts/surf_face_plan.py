# recommended soft parts of the face, drawn on the scan of Sophie's head (side view, origin = bone tip of the premaxilla, x forward, y up, mm)
import numpy as np, json, sys
from scipy.interpolate import splprep, splev
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'; F='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/figures/'
P=np.load(W+'skull_cloud.npy'); P=P-[P[:,0].max(),0,-14.3]; J=json.load(open(W+'sophie_head.json'))
def smooth(p,n=48):
    p=np.array(p+[p[0]],float); t,u=splprep(p.T,s=len(p)*.6,per=1); return np.round(np.array(splev(np.linspace(0,1,n,endpoint=False),t)).T,1).tolist()
O={}
O['beak_upper_horn']=smooth([(-58,-13),(-50,-17.5),(-40,-19),(-30,-19.5),(-20,-19),(-10,-18),(0,-17.5),(5,-16),(8,-9),(7,0),(1,9),(-10,17),(-20,25),(-31,31),(-42,36),(-52,39),(-54,34),(-47,28),(-38,20),(-30,11),(-29,4),(-36,-1),(-46,-4),(-56,-7)])
O['beak_lower_horn']=smooth([(-66,-16),(-52,-13),(-38,-12),(-24,-12.5),(-12,-13.5),(-7,-16),(-8,-22),(-14,-31),(-24,-40),(-38,-46),(-52,-48),(-58,-44),(-54,-36),(-52,-28),(-58,-21)])
O['mouth_line']=[(-66,-13),(-90,-15),(-115,-17),(-140,-18),(-160,-18),(-176,-20)]
O['nostril_soft']=smooth([(-36,8),(-38,14),(-43,18),(-49,19),(-52,15),(-49,10),(-43,6),(-38,5)],24)
cx,cy=-221,26; O['eye_ball']=[[round(cx+25*np.cos(a),1),round(cy+25*np.sin(a),1)] for a in np.linspace(0,2*np.pi,36,endpoint=False)]
O['eye_opening']=[[round(cx+3+17*np.cos(a),1),round(cy+11.5*np.sin(a)*(1 if np.sin(a)>0 else .95),1)] for a in np.linspace(0,2*np.pi,36,endpoint=False)]
O['brow_scales']=[smooth(q,20) for q in ([(-262,47),(-262,58),(-250,64),(-237,62),(-234,54),(-245,50)],[(-233,55),(-231,63),(-217,64),(-205,61),(-206,53),(-219,53)],[(-204,53),(-203,60),(-190,57),(-179,50),(-181,42),(-192,45)])]
O['ear_patch']=[[round(-343+5*np.cos(a),1),round(22+7*np.sin(a),1)] for a in np.linspace(0,2*np.pi,20,endpoint=False)]
json.dump(O,open(W+'face_plan.json','w'))
r=4; box=(-385,30,-75,85); H=int((box[3]-box[2])*r); L=int((box[1]-box[0])*r)
im=np.full((H,L),255.); D=np.full((H,L),-1e9); a=((P[:,0]-box[0])*r).astype(int); b=((box[3]-P[:,2])*r).astype(int); d=P[:,1]
for i in range(-3,4):
    for j in range(-3,4):
        if i*i+j*j<11:
            x=(a+i).clip(0,L-1); y=(b+j).clip(0,H-1); np.maximum.at(D,(y,x),d)
m=D>-1e8; im[m]=60+150*(D[m]-D[m].min())/np.ptp(D[m]); I=Image.fromarray(np.stack([im.clip(0,255).astype(np.uint8)]*3,-1)); q=ImageDraw.Draw(I)
f=lambda p:[((x-box[0])*r,(box[3]-y)*r) for x,y in p]
for k in range(-380,31,20): q.line([((k-box[0])*r,0),((k-box[0])*r,8)],fill='black'); q.text(((k-box[0])*r+2,8),str(k),fill='black')
for k in range(-60,81,20): q.line([(0,(box[3]-k)*r),(8,(box[3]-k)*r)],fill='black'); q.text((10,(box[3]-k)*r-6),str(k),fill='black')
for n,c in dict(beak_upper_horn='red',beak_lower_horn='orange',nostril_soft='blue',eye_ball='cyan',eye_opening='lime',ear_patch='magenta').items(): p=f(O[n]); q.line(p+[p[0]],fill=c,width=3)
q.line(f(O['mouth_line']),fill='yellow',width=3)
for p in O['brow_scales']: p=f(p); q.line(p+[p[0]],fill='green',width=3)
for n in('orbit_left','orbit_right','nostril_left'): p=f(J[n]); q.line(p+[p[0]],fill=(150,80,200),width=1)
I.save(F+'overlay_recommended_face_on_scan_NHMUK_R36730.png'); print(I.size)

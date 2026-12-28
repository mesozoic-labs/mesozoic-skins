# draws the skull of USNM 4734 (head.json) in its mm frame with a grid, the jaw of DINO 2560 scaled to it, for placing eye, nostril, ear and lips
import json
from PIL import Image,ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
O=json.load(open(B+'head.json'))['outlines']; K=2.2; X0,X1,Z0,Z1=-80,700,-130,380
im=Image.new('RGB',(int((X1-X0)*K),int((Z1-Z0)*K)),'white'); d=ImageDraw.Draw(im); q=lambda x,z:((x-X0)*K,(Z1-z)*K)
for x in range(-50,700,50): d.line([q(x,Z0),q(x,Z1)],fill=(225,225,225) if x%100 else (180,180,180)); d.text(q(x+2,Z0+8),str(x),fill=(0,0,0))
for z in range(-100,380,50): d.line([q(X0,z),q(X1,z)],fill=(225,225,225) if z%100 else (180,180,180)); d.text(q(X0+2,z+8),str(z),fill=(0,0,0))
def line(p,c,w=2,close=True):
    p=[q(*a) for a in p]; d.line(p+([p[0]] if close else []),fill=c,width=w)
for k,c in (('side_USNM4734_skull',(0,0,0)),('side_USNM4734_naris',(200,0,0)),('side_USNM4734_maxillary_fenestra',(0,120,0)),('side_USNM4734_antorbital_fenestra',(0,120,0)),('side_USNM4734_orbit',(0,0,200)),('side_USNM4734_lower_temporal_opening',(150,100,0)),('side_USNM4734_crest_outer',(220,120,0))): line(O[k]['points'],c)
fx,fz=0.81,0.88
line([(x*fx,z*fz) for x,z in O['side_DINO2560_jaw_shut']['points']],(120,0,160)); line([(x*fx,z*0.84) for x,z in O['side_DINO2560_upper_tooth_edge']['points']],(0,160,160),2,False); line([(x*fx,z*0.84) for x,z in O['side_DINO2560_skull_with_teeth']['points']],(190,190,190),1); line([(x*fx,z*0.86) for x,z in O['side_DINO2560_orbit']['points']],(170,170,255),1); line([(x*fx,z*0.84) for x,z in O['side_DINO2560_naris']['points']],(255,170,170),1)
im.save(B+'work_surface/face_base.png'); print(im.size); print(O['side_USNM4734_crest_outer']['points']); print(O['side_USNM4734_orbit']['points']); print(O['side_USNM4734_naris']['points']); print([p for p in O['side_USNM4734_skull']['points']][:107:4])

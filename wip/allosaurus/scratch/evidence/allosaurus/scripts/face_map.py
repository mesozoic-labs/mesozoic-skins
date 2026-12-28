# places horn, brow, eye, nostril, ear, lips and the dark band on the skull of USNM 4734 (outline of head.json), draws them for a check and stores them
import json,math
from PIL import Image,ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
O=json.load(open(B+'head.json'))['outlines']; C=json.load(open(B+'work_surface/crest.json'))
def ell(cx,cz,a,b,rot,n=28): r=math.radians(rot); return [[round(cx+a*math.cos(t)*math.cos(r)-b*math.sin(t)*math.sin(r),1),round(cz+a*math.cos(t)*math.sin(r)+b*math.sin(t)*math.cos(r),1)] for t in [2*math.pi*i/n for i in range(n)]]
T=math.radians(-6); mv=lambda p:[[round(193+(x-27.8)*math.cos(T)-y*math.sin(T),1),round(327.5+(x-27.8)*math.sin(T)+y*math.cos(T),1)] for x,y in p]   # crest frame to head frame: highest point of the crest on (193, 327.5), turned 6 degrees front end down, the middle between the edge drawn in head.json (12) and the front end on the skull roof (0)
F=dict(
 crest_bone_edge=mv(C['edge']), crest_horn=mv(C['edge'])+mv(C['horn_lower_border'])[::-1][1:-1],
 nasal_rim=[[300,308],[340,300],[372,294],[415,294],[459,287],[482,288],[506,281],[528,271]],
 brow=[[172,292],[158,298],[140,316],[118,315],[98,305],[96,288],[112,272],[127,262],[133,276],[146,284],[170,285]],
 patch_before_eye=[[256,236],[262,262],[290,278],[325,279],[368,266],[404,244],[428,214],[446,196],[448,172],[430,158],[392,150],[340,143],[306,146],[296,164],[272,192],[256,214]],
 eye_opening=ell(163,246,19,15,-6), eye_ball=ell(163,246,30,30,0), nostril=ell(607,171,14,6.5,-30), ear=ell(-8,126,8,8,0),
 mouth_line=[[650,50],[625,46],[597,46],[565,49],[533,48],[500,45],[465,44],[430,47],[395,55],[360,66],[330,75],[300,79]],
 upper_lip_root=[[645,81],[597,82],[533,89],[506,84],[470,83],[420,84],[369,92],[322,100],[300,92]],
 lower_lip_root=[[632,24],[600,16],[560,13],[520,10],[480,10],[440,13],[400,22],[360,36],[325,54],[300,70]],
 cheek_band=[[300,86],[300,70],[262,58],[205,40],[150,30],[90,27],[70,24],[110,6],[150,13],[195,28],[240,50],[282,78]],
 dark_band=[[590,190],[566,197],[500,214],[430,226],[340,232],[262,238],[196,246],[186,262],[166,266],[146,262],[120,246],[60,214],[0,170],[-30,140],[-36,96],[-6,108],[40,138],[100,172],[140,206],[166,222],[200,222],[262,212],[340,208],[430,208],[500,200],[560,186],[586,180]])
json.dump(F,open(B+'work_surface/face_map.json','w'))
K=2.2; X0,X1,Z0,Z1=-80,700,-130,380
im=Image.new('RGB',(int((X1-X0)*K),int((Z1-Z0)*K)),'white'); q=lambda p:((p[0]-X0)*K,(Z1-p[1])*K); d=ImageDraw.Draw(im,'RGBA')
for x in range(-50,700,50): d.line([q((x,Z0)),q((x,Z1))],fill=(230,230,230)); d.text(q((x+2,Z0+8)),str(x),fill=(0,0,0))
for z in range(-100,380,50): d.line([q((X0,z)),q((X1,z))],fill=(230,230,230)); d.text(q((X0+2,z+8)),str(z),fill=(0,0,0))
def fill(k,c): d.polygon([q(p) for p in F[k]],fill=c)
fill('dark_band',(60,45,35,150)); fill('patch_before_eye',(200,150,60,170)); fill('crest_horn',(40,30,25,220)); fill('brow',(120,90,60,200)); fill('cheek_band',(200,170,130,200)); fill('eye_opening',(230,190,70,255)); fill('nostril',(60,20,20,255)); fill('ear',(90,40,30,255))
def line(p,c,w=2,close=True): p=[q(a) for a in p]; d.line(p+([p[0]] if close else []),fill=c,width=w)
for k,c in (('side_USNM4734_skull',(0,0,0)),('side_USNM4734_naris',(200,0,0)),('side_USNM4734_antorbital_fenestra',(0,120,0)),('side_USNM4734_orbit',(0,0,200)),('side_USNM4734_lower_temporal_opening',(150,100,0))): line(O[k]['points'],c)
line([(x*.81,z*.88) for x,z in O['side_DINO2560_jaw_shut']['points']],(120,0,160)); line([(x*.81,z*.84) for x,z in O['side_DINO2560_skull_with_teeth']['points']],(170,170,170),1)
line(F['eye_ball'],(230,120,0),1); line(F['nasal_rim'],(40,30,25),9,False); line(F['mouth_line'],(200,0,60),4,False); line(F['upper_lip_root'],(0,150,150),2,False); line(F['lower_lip_root'],(0,150,150),2,False)
im.save(B+'figures/own_face_map_USNM4734.png'); print(im.size)

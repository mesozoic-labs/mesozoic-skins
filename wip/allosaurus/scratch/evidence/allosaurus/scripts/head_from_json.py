# check: use nothing but head.json -> recommendation; draw side, top and front and test that teeth, lips and jaws do not cut each other
import json, numpy as np
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(B+'head.json'))['recommendation']
U={int(k):np.array(v,float) for k,v in R['sections_skin_upper'].items()}; J={int(k):np.array(v,float) for k,v in R['sections_skin_lower_jaw'].items()}
xs=sorted(U); xj=sorted(J)
def yat(D,x,z):    # skin half width at height z, interpolated between the two neighbouring sections
    ks=sorted(D); x=min(max(x,ks[0]),ks[-1]); i=min(max(np.searchsorted(ks,x),1),len(ks)-1); a,b=ks[i-1],ks[i]; f=(x-a)/(b-a)
    def one(P):
        best=0
        for (y0,z0),(y1,z1) in zip(P[:-1],P[1:]):
            if min(z0,z1)<=z<=max(z0,z1): best=max(best,max(y0,y1) if z0==z1 else y0+(y1-y0)*(z-z0)/(z1-z0))
        return best
    return one(D[a])*(1-f)+one(D[b])*f
bad=0
for t in R['teeth']['upper_left']:
    y,z=t['y'],t['z_bone_edge']; out=y+t['base_width']/2; s=yat(U,t['x'],z+4); 
    tx,ty,tz=t['tip_xyz']; j=yat(J,min(tx,640),tz)
    f=[]; 
    if out>s-3: f.append('base outside skin %.0f>%.0f'%(out,s))
    L=np.array(sorted(R['lips']['line_mouth_shut_xz']),float); lz=np.interp(tx,L[:,0],L[:,1])
    if tz<lz-4 and ty+2>j-3: f.append('tip outside lower lip %.0f>%.0f at x %.0f z %.0f'%(ty,j,tx,tz))
    if f: bad+=1; print(t['id'],f)
up=R['teeth']['upper_left']; lo=R['teeth']['lower_left']; g=[]
for t in lo:
    X=[u['x'] for u in up][::-1]; Y=[u['y'] for u in up][::-1]; W=[u['base_width'] for u in up][::-1]
    g.append((t['id'],round(np.interp(t['x'],X,Y)-t['y'],1),round(np.interp(t['x'],X,Y)-np.interp(t['x'],X,W)/2-t['y']-t['base_width']/2,1)))
print('lower teeth: center inside the upper row by, free gap between the rows:',g)
print('past the lip, upper',max(t['visible_past_lip_mouth_open'] for t in up),'lower front',max(t['visible_past_lip_mouth_open'] for t in lo[:4]),'lower rear',max(t['visible_past_lip_mouth_open'] for t in lo[4:]))
k=1.0; im=Image.new('RGB',(1500,1050),'white'); D=ImageDraw.Draw(im)
SX=lambda x,z:(70+(x+60)*1.15,430-z*1.05); TX=lambda x,y:(70+(x+60)*1.15,800-y*1.15); FX=lambda y,z:(1200+y*1.15,430-z*1.05)
red=(200,0,0); blu=(0,0,200)
D.line([SX(x,U[x][:,1].max()) for x in xs],fill=red,width=3); D.line([SX(x,U[x][0,1]) for x in xs],fill=(255,150,150),width=2)
D.line([SX(x,J[x][:,1].min()) for x in xj],fill=red,width=3); D.line([SX(x,z) for x,z in R['lips']['line_mouth_shut_xz']],fill=(0,0,0),width=3)
D.line([SX(*p) for p in R['crest']['outline_with_horn_xz']],fill=(150,80,0),width=3); D.line([SX(x,U[x][-1,1]) for x in xs if x<262 and x>-46],fill=(120,120,120),width=2)
for sg in (1,-1):
    D.line([TX(x,sg*U[x][:,0].max()) for x in xs],fill=red,width=3); D.line([TX(x,sg*J[x][:,0].max()) for x in xj],fill=(0,130,130),width=2)
    D.line([TX(int(x),sg*y) for x,y in R['crest']['outer_edge_y'].items()],fill=(150,80,0),width=3); D.line([TX(x,sg*y) for x,y,z in R['nasal_ridges']['line_bone_xyz']],fill=(150,80,0),width=2)
    for x in xs:
        if x>-46: D.line([FX(sg*y,z) for y,z in U[x]],fill=(int(200*(1-(x+50)/720)),60,int(230*(x+50)/720)),width=1)
    for x in xj: D.line([FX(sg*y,z) for y,z in J[x]],fill=(0,110,110),width=1)
def tooth(t,sg=1):
    (tx,ty,tz),x,y,z,b=t['tip_xyz'],t['x'],t['y'],t['z_bone_edge'],t['base_length']
    D.polygon([SX(x+b/2,z),SX(tx,tz),SX(x-b/2,z)],outline=blu if t['id'][0]!='d' else (0,130,130))
    for s in (1,-1): c=TX(x,s*y); D.ellipse([c[0]-b*.55,c[1]-t['base_width']*.55,c[0]+b*.55,c[1]+t['base_width']*.55],outline=blu if t['id'][0]!='d' else (0,130,130))
for t in up+lo: tooth(t)
e=R['eye']; c=e['eyeball_center_xyz']; r=e['eyeball_diameter']['value']/2
for r_ in (r,e['iris_diameter']['value']/2,e['pupil']['value']/2): p=SX(c[0],c[2]); D.ellipse([p[0]-r_*1.15,p[1]-r_*1.05,p[0]+r_*1.15,p[1]+r_*1.05],outline=(230,120,0),width=2)
for s in (1,-1): p=TX(c[0],s*c[1]); D.ellipse([p[0]-r*1.15,p[1]-r*1.15,p[0]+r*1.15,p[1]+r*1.15],outline=(230,120,0),width=2); p=FX(s*c[1],c[2]); D.ellipse([p[0]-r*1.15,p[1]-r*1.05,p[0]+r*1.15,p[1]+r*1.05],outline=(230,120,0),width=2)
for q,w,h in ((R['nostril']['center_xyz'],24,11),(R['ear']['center_xyz'],16,30)):
    p=SX(q[0],q[2]); D.ellipse([p[0]-w*.57,p[1]-h*.52,p[0]+w*.57,p[1]+h*.52],outline=(170,0,170),width=2)
for p in (SX(0,0),SX(R['neck_joint']['center_of_condyle_xyz'][0],R['neck_joint']['center_of_condyle_xyz'][2])): D.ellipse([p[0]-5,p[1]-5,p[0]+5,p[1]+5],fill=(0,0,0))
im.save(B+'figures/head_model_from_json.png'); print('problems',bad)

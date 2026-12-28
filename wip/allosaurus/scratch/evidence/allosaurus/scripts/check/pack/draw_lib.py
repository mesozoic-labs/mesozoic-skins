"""Shapes of the animal from evidence.json ALONE and a small drawing board."""
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
E=json.load(open(F+'evidence.json')); R=E['recommendation']; O=E['outlines']
J={k:np.array(v,float) for k,v in R['joints']['points'].items()}
tab=lambda t,c=None:[dict(zip(c or t['columns'],r)) for r in t['rows']]; LC=[c.replace('centre ','') for c in R['limb_slices']['columns']]
def world(p,down=2.5):
    a=math.radians(down); q=(np.asarray(p,float)-[15,0,196])/1000; x,y,z=q[...,0],q[...,1],q[...,2]
    return np.stack([2.245+x*math.cos(a)+z*math.sin(a),y,2.114-x*math.sin(a)+z*math.cos(a)],-1)
def font(s):
    for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        try: return ImageFont.truetype(f,s)
        except OSError: pass
    return ImageFont.load_default(s)
class Board:
    def __init__(s,w,h,ss=2,bg=(255,255,255)): s.ss=ss; s.im=Image.new('RGB',(w*ss,h*ss),bg)
    def view(s,ox,oy,k,flip=1): return View(s,ox,oy,k,flip)
    def text(s,x,y,t,size=15,c=(20,20,20),anchor='la'): ImageDraw.Draw(s.im).text((x*s.ss,y*s.ss),t,fill=c,font=font(size*s.ss),anchor=anchor)
    def save(s,p): s.im.resize((s.im.width//s.ss,s.im.height//s.ss),Image.LANCZOS).save(p)
class View:
    """ox, oy: place of the origin on the board in pixels; k pixels per unit; second axis up"""
    def __init__(s,b,ox,oy,k,flip): s.b,s.ox,s.oy,s.k,s.flip=b,ox,oy,k,flip
    def p(s,P): P=np.atleast_2d(np.asarray(P,float)); q=s.b.ss; return [((s.ox+s.flip*a*s.k)*q,(s.oy-c*s.k)*q) for a,c in P[:,:2]]
    def line(s,P,c,w=1.5,close=False):
        q=s.p(P); q=q+[q[0]] if close else q; ImageDraw.Draw(s.b.im).line(q,fill=c,width=max(1,round(w*s.b.ss)),joint='curve')
    def fill(s,P,c,alpha=.25,edge=None,w=1.2):
        lay=Image.new('L',s.b.im.size,0); ImageDraw.Draw(lay).polygon(s.p(P),fill=int(255*alpha)); s.b.im.paste(Image.new('RGB',s.b.im.size,c),(0,0),lay)
        if edge: s.line(P,edge,w,True)
    def union(s,polys,c,alpha=.25,edge=None,w=1.4):
        lay=Image.new('L',s.b.im.size,0); d=ImageDraw.Draw(lay)
        for P in polys: d.polygon(s.p(P),fill=255)
        from PIL import ImageFilter,ImageChops
        s.b.im.paste(Image.new('RGB',s.b.im.size,c),(0,0),lay.point(lambda v:int(v*alpha)))
        if edge:
            r=max(3,2*round(w*s.b.ss/2)+1); s.b.im.paste(Image.new('RGB',s.b.im.size,edge),(0,0),ImageChops.subtract(lay,lay.filter(ImageFilter.MinFilter(r))))
    def dots(s,P,c,r=2):
        d=ImageDraw.Draw(s.b.im)
        for x,y in s.p(P): d.ellipse([x-r*s.b.ss,y-r*s.b.ss,x+r*s.b.ss,y+r*s.b.ss],fill=c)
    def label(s,a,c,t,size=12,col=(20,20,20),anchor='la'):
        x,y=s.p([[a,c]])[0]; ImageDraw.Draw(s.b.im).text((x,y),t,fill=col,font=font(size*s.b.ss),anchor=anchor)
    def scale(s,a,c,n,step,unit='m',lab=None):
        for i in range(n): s.fill([[a+i*step,c],[a+(i+1)*step,c],[a+(i+1)*step,c+.045*step if unit=='mm' else c+.035],[a+i*step,c+.045*step if unit=='mm' else c+.035]],(0,0,0) if i%2==0 else (255,255,255),1,(0,0,0),.6)
        s.label(a+n*step,c,lab or f'{n*step:g} {unit}',12,anchor='lm')
# ------------------------------------------------------------------ silhouettes
N=R['body_stations']['section_shape']['exponent']
B=sorted(tab(R['body_stations']),key=lambda b:b['x']); X=np.array([b['x'] for b in B]); BT={k:np.array([b[k] for b in B],float) for k in('top','bottom','half_width','widest_at_z')}
NK=tab(R['neck']); NU=np.array([[q['top x'],q['top z']] for q in NK]); ND=np.array([[q['bottom x'],q['bottom z']] for q in NK]); NC=np.array([[q['x'],q['z']] for q in NK]); NW=np.array([q['half_width'] for q in NK])
def curve(x,y,n=8):      # shape-keeping curve through the stations
    from scipy.interpolate import PchipInterpolator as PI
    xx=np.unique(np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b in zip(x,x[1:])]+[[x[-1]]])); return xx,PI(x,y)(xx)
def trunk_side(): 
    a,t=curve(X,BT['top']); a2,b=curve(X,BT['bottom']); return np.concatenate([np.c_[a,t],np.c_[a2,b][::-1]])
def neck_side():
    u=np.vstack([NU,[X[-1],BT['top'][-1]]]); d=np.vstack([ND,[X[-1],BT['bottom'][-1]]]); return np.vstack([u,d[::-1]])
SG=R['head']['skin_grid']; gx=np.array(SG['x'],float); gz=np.array(SG['z'],float); _z=lambda r:np.array([[np.nan if q is None else q for q in l] for l in r],float); HU,HL=_z(SG['upper']),_z(SG['lower'])
def head_side_mm():
    s=[dict(zip(R['head']['section_summary']['columns'],r)) for r in R['head']['section_summary']['rows']]
    top=[[r['x'],max(v for v in(r['top_midline_skin'],r['roof_edge_skin_z']) if v is not None)] for r in s]; cr=R['head']['crest']['outline_with_horn_xz']; hi=max(c[0] for c in cr); lo=min(c[0] for c in cr)
    top=[t for t in top if t[0]>hi]+[list(c) for c in cr]+[t for t in top if t[0]<lo]
    low=[[r['x'],r['jaw_skin_lower_edge_z'] if r['jaw_skin_lower_edge_z'] is not None else 62] for r in s]; low=[l for l in low]; return np.array(top+low[::-1]+[[655,75],[656,100]],float)
def ball(c,r,n=28): t=np.linspace(0,2*math.pi,n,endpoint=False); return np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t)]
def seg_side(k,ax=(0,2)):
    r=tab(R['limb_slices'][k],LC); f=np.array(R['limb_slices'][k]['front_direction']); c=np.array([[q['x'],q['y'],q['z']] for q in r]); a=c+np.array([q['front'] for q in r])[:,None]*f; b=c-np.array([q['rear'] for q in r])[:,None]*f; return np.vstack([a,b[::-1]])[:,list(ax)]
def seg_front(k):
    r=tab(R['limb_slices'][k],LC); c=np.array([[q['y'],q['z']] for q in r]); return np.vstack([np.c_[c[:,0]+[q['outer'] for q in r],c[:,1]],np.c_[c[:,0]-[q['inner'] for q in r],c[:,1]][::-1]])
def bend(a,b): return float(np.mean([tab(R['limb_slices'][k],LC)[i][q] for k,i in((a,-1),(b,0)) for q in('front','rear')]))
TF=R['toes_and_fingers_flesh']; CT={r[0]:r[4] for r in R['feet_on_the_ground']['claws_with_horn']['rows']}
def capsule(p,q,r1,r2,n=12):
    p,q=np.array(p,float),np.array(q,float); d=q-p; a=math.atan2(d[1],d[0]); t1=np.linspace(a+math.pi/2,a+3*math.pi/2,n); t2=np.linspace(a-math.pi/2,a+math.pi/2,n); return np.vstack([p+r1*np.c_[np.cos(t1),np.sin(t1)],q+r2*np.c_[np.cos(t2),np.sin(t2)]])
def claw(j,tip,depth,down=1):      # simple claw: joint, tip, depth at the root; arched away from "down"
    j,tip=np.array(j,float),np.array(tip,float); d=tip-j; L=np.hypot(*d); n=np.array([-d[1],d[0]])/L; n*=np.sign(n[1])*down if n[1] else 1; t=np.linspace(0,1,14); mid=.16*L*np.sin(np.pi*np.minimum(t*1.05,1))
    up=j+t[:,None]*d+(depth/2*(1-t)+mid)[:,None]*n; lo=j+t[:,None]*d+(-depth/2*(1-t)+.62*mid)[:,None]*n; return np.vstack([up,lo[::-1]])
def foot_side():
    P=[]
    for t in('II','III','IV','I'):
        q=TF['toes'][t]; c=[np.array(v['centre'])[[0,2]] for v in q]
        for a,b in zip(range(len(q)-2),range(1,len(q)-1)):
            for i,j in((a,b),):
                if t=='I': P.append(capsule(c[i],c[j],q[i]['above'],q[j]['above']))
                else: P.append(np.array([[c[i][0]-.02,c[i][1]+q[i]['above']],[c[j][0],c[j][1]+q[j]['above']],[c[j][0]+.012,.004],[c[i][0]-.03,.012 if a==0 else .004]]))
        P.append(claw(c[-2],np.array(CT[t])[[0,2]],1.7*q[-2]['above']))
    P.append(capsule(J['toe_III_base_L'][[0,2]],[J['toe_III_base_L'][0]-.02,.05],.052,.05)); return P
def hand_side():
    P=[]
    for t in('I','II','III'):
        q=TF['fingers'][t]; c=[np.array(v['centre'])[[0,2]] for v in q]
        P.append(capsule(J['wrist_L'][[0,2]],c[0],.04,q[0]['half_height']))
        for i in range(len(q)-2): P.append(capsule(c[i],c[i+1],q[i]['half_height'],q[i+1]['half_height']))
        P.append(claw(c[-2],np.array(R['hands']['claws'][t]['tip_with_horn_xyz_m'])[[0,2]],.06 if t=='I' else .05 if t=='II' else .032))
    return P
def side_polys(arm=True):
    P=[trunk_side(),neck_side(),world(np.c_[head_side_mm()[:,0],0*head_side_mm()[:,0],head_side_mm()[:,1]])[:,[0,2]]]+[seg_side(k) for k in('thigh','shank','metatarsus')]
    P+=[ball(J['knee_L'][[0,2]],bend('thigh','shank')),ball(J['ankle_L'][[0,2]],bend('shank','metatarsus'))]+foot_side()
    if arm: P+=[seg_side(k) for k in('upper_arm','forearm')]+[ball(J['elbow_L'][[0,2]],bend('upper_arm','forearm'))]+hand_side()
    return P
def bones_side(v,c=(120,72,20)):
    for q in R['placed_outlines_side']['outlines'].values(): v.fill(q['points'],(214,180,130),.55,c,1)
    for l in R['ribs']['lines'].values(): v.line(np.array(l)[:,[0,2]],(150,105,55),1.6)
    s=tab(R['spine_centres']); v.dots([[q['x'],q['z']] for q in s],(170,60,0),1.7)
    for k,col in(('side_USNM4734_skull',c),('side_USNM4734_crest_outer',c),('side_USNM4734_orbit',c),('side_USNM4734_antorbital_fenestra',c),('side_USNM4734_lower_temporal_opening',c),('side_USNM4734_naris',c)):
        p=np.array(O[k]['points'],float); v.line(world(np.c_[p[:,0],0*p[:,0],p[:,1]])[:,[0,2]],col,1.2,k!='side_USNM4734_crest_outer')
    for a,b in(('hip','knee'),('knee','ankle'),('ankle','toe_III_base'),('shoulder','elbow'),('elbow','wrist')): v.line([J[a+'_L'][[0,2]],J[b+'_L'][[0,2]]],c,4)
    v.dots([q['position'][::2] for q in R['bony_points']['points']],(200,0,0),1.6)
def sec_outline(top,bot,hw,wz,n=N,m=60):
    t=np.linspace(0,2*math.pi,m*2,endpoint=False); c,s=np.cos(t),np.sin(t); y=hw*np.sign(c)*np.abs(c)**(2/n); z=np.where(s>=0,wz+(top-wz)*np.abs(s)**(2/n),wz-(wz-bot)*np.abs(s)**(2/n)); return np.c_[y,z]
def at(x): return [float(np.interp(x,X,BT[k])) for k in('top','bottom','half_width','widest_at_z')]

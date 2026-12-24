"""Recommended flesh of the standing animal: stations, sections, volumes. Metres, hip based axes."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from math import gamma
from PIL import Image,ImageDraw,ImageFont
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; OUT=E+'work_skel/'
# x, top, bottom, half width, z of the greatest width, exponent above, exponent below ; body without legs and plates
ST=[
 # tail
 (-2.865,1.538,1.520,.006,1.529,2.0,2.0),
 (-2.80,1.556,1.504,.017,1.529,2.0,2.0),
 (-2.60,1.592,1.484,.034,1.535,1.9,2.0),
 (-2.40,1.634,1.466,.046,1.548,1.8,2.0),
 (-2.20,1.680,1.452,.056,1.560,1.7,2.0),
 (-2.00,1.724,1.436,.066,1.572,1.6,2.0),
 (-1.80,1.764,1.420,.079,1.580,1.6,2.0),
 (-1.60,1.788,1.410,.094,1.582,1.5,2.0),
 (-1.40,1.804,1.400,.112,1.584,1.5,2.0),
 (-1.20,1.830,1.388,.132,1.582,1.5,2.0),
 (-1.00,1.852,1.370,.157,1.576,1.5,2.0),
 (-0.80,1.878,1.338,.190,1.565,1.5,2.0),
 (-0.60,1.888,1.288,.236,1.550,1.5,2.0),
 (-0.45,1.886,1.215,.285,1.532,1.5,2.0),
 (-0.32,1.888,1.115,.372,1.515,1.4,2.0),
 # hips
 (-0.20,1.892,1.055,.490,1.505,1.4,1.9),
 (-0.08,1.874,1.010,.535,1.510,1.4,1.9),
 ( 0.05,1.848,0.965,.520,1.500,1.4,1.9),
 ( 0.20,1.826,0.905,.500,1.480,1.4,1.9),
 ( 0.32,1.812,0.862,.570,1.500,1.4,1.7),
 ( 0.42,1.806,0.832,.640,1.500,1.4,1.55),
 ( 0.50,1.798,0.812,.650,1.470,1.45,1.5),
 ( 0.57,1.790,0.796,.630,1.420,1.45,1.55),
 # ribs
 ( 0.66,1.776,0.778,.575,1.330,1.5,1.7),
 ( 0.80,1.744,0.752,.520,1.200,1.55,2.0),
 ( 0.95,1.706,0.728,.492,1.130,1.65,2.1),
 ( 1.10,1.646,0.708,.466,1.100,1.9,2.1),
 ( 1.25,1.570,0.696,.434,1.080,2.1,2.1),
 ( 1.38,1.480,0.700,.386,1.050,2.0,2.1),
 ( 1.50,1.392,0.730,.310,1.045,1.9,2.1),
 ( 1.60,1.306,0.786,.242,1.040,1.9,2.1),
 # neck
 ( 1.72,1.232,0.840,.190,1.040,2.0,2.1),
 ( 1.86,1.200,0.884,.158,1.046,2.0,2.1),
 ( 2.00,1.218,0.928,.135,1.074,2.0,2.1),
 ( 2.15,1.262,0.984,.118,1.124,2.0,2.1),
 ( 2.30,1.306,1.050,.106,1.176,2.0,2.1),
 ( 2.42,1.338,1.092,.098,1.212,2.0,2.1)]
# limbs: centre x,y,z ; half depth front to back ; half width
HIND=[(.000,.285,1.38,.255,.140),(.018,.295,1.20,.240,.138),(.034,.303,1.02,.205,.125),(.046,.303,.86,.160,.112),(.051,.300,.72,.128,.108),
      (.036,.296,.60,.120,.098),(.008,.292,.46,.100,.086),(-.020,.288,.33,.082,.076),(-.042,.285,.22,.084,.082)]
FORE=[(1.345,.290,.90,.165,.105),(1.290,.296,.77,.140,.100),(1.215,.300,.66,.120,.094),(1.135,.301,.555,.110,.092),(1.150,.292,.44,.090,.080),(1.170,.281,.31,.078,.074),(1.188,.271,.19,.076,.080)]
HEAD=[(2.42,1.338,1.092,.098),(2.50,1.290,1.085,.092),(2.56,1.272,1.086,.087),(2.62,1.243,1.086,.074),(2.68,1.207,1.077,.056),(2.74,1.176,1.061,.046),(2.79,1.128,1.056,.034),(2.815,1.092,1.074,.012)]
K=lambda n:gamma(1+1/n)**2/gamma(1+2/n)
def area(s): x,t,b,w,z,a,c=s; return 2*w*((t-z)*K(a)+(z-b)*K(c))
def section(s,n=40):
    x,t,b,w,z,a,c=s; v=np.linspace(0,1,n); up=[(w*(1-q**a)**(1/a),z+q*(t-z)) for q in v[::-1]]; lo=[(w*(1-q**c)**(1/c),z-q*(z-b)) for q in v[1:]]
    return np.array(up+lo)     # right half from the top to the bottom: (half width, z)
def interp(x):
    A=np.array(ST); return tuple([x]+[np.interp(x,A[:,0],A[:,i]) for i in range(1,7)])
xs=np.array([s[0] for s in ST]); ar=np.array([area(s) for s in ST])
def vol(a,b):
    g=np.linspace(a,b,600); f=np.array([area(interp(x)) for x in g]); return np.trapezoid(f,g),np.trapezoid(f*g,g)
seg={'tail':(-2.865,-.32),'trunk':(-.32,1.55),'neck':(1.55,2.42)}
V={k:vol(*v) for k,v in seg.items()}
LEG={'head':(.0060,1000,2.62),'thigh x2':(2*.085,1000,.03),'shank x2':(2*.0195,1000,0.),'foot x2':(2*.0033,1000,0.),'upper arm x2':(2*.0194,1000,1.24),'forearm x2':(2*.0087,1000,1.16),'hand x2':(2*.0046,1000,1.22),'armour':(.0485*.6,2000,-.3)}
if __name__=='__main__':
    tot=0; mom=0
    for k,(v,m) in V.items():
        d={'tail':1000,'trunk':850,'neck':800}[k]; print('%-13s %.4f m3 %.0f kg'%(k,v,v*d)); tot+=v*d; mom+=m*d
    for k,(v,d,x) in LEG.items(): print('%-13s %.4f m3 %.0f kg'%(k,v,v*d)); tot+=v*d; mom+=v*d*x
    print('total %.0f kg, centre of mass x %.3f'%(tot,mom/tot)); print('trunk mean section %.3f'%(V['trunk'][0]/1.87))
    Z=np.load(OUT+'posed.npz'); P,F,r,part=Z['V'],Z['F'],Z['fr'],Z['part']; T=P[F]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(1); k=g.choice(len(T),900000,p=a/a.sum()); u=g.random((900000,2)); s=np.sqrt(u[:,:1]); Q=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]; qp=part[k]; qr=r[k]
    sys.path.insert(0,E+'scripts'); 
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        from sk_common import PL,SP
    arm=np.isin(qr,list(PL.values())+list(SP.values()))
    fs=ImageFont.load_default(13)
    # sections
    X=[-1.0,-.6,-.32,-.08,.2,.42,.5,.66,.8,.95,1.1,1.25,1.38,1.5,1.72,2.0,2.3]; sc=260; W=370; H=340; I=Image.new('RGB',(6*W,3*H),'white'); d=ImageDraw.Draw(I)
    for i,x in enumerate(X):
        ox=(i%6)*W+W//2; oy=(i//6+1)*H-10; z0=.62; m=np.abs(Q[:,0]-x)<.018
        for sel,c in ((m&~arm&(qp=='axial'),(150,110,60)),(m&(np.char.startswith(qp.astype(str),'scap')),(40,140,60)),(m&np.isin(np.char.partition(qp.astype(str),'_')[:,0],['femur','humerus','shin','forearm']),(200,120,90)),(m&arm,(120,150,180))):
            for p in Q[sel][::2]: 
                d.point((ox+p[1]*sc,oy-(p[2]-z0)*sc),fill=c)
        S=section(interp(x)); pts=[(ox+w*sc,oy-(z-z0)*sc) for w,z in S]; pl=[(ox-w*sc,oy-(z-z0)*sc) for w,z in S]; d.line(pts,fill=(200,0,0)); d.line(pl,fill=(200,0,0)); d.text((ox-W//2+6,oy-H+14),'x %.2f  area %.3f'%(x,area(interp(x))),fill=(0,0,0),font=fs)
        for zz in np.arange(.8,2,.2): d.line([(ox-W//2+4,oy-(zz-z0)*sc),(ox-W//2+14,oy-(zz-z0)*sc)],fill=(0,0,200)); 
    I.save(OUT+'body_sections.png')
    # side and top
    s2=430; W2=int(5.8*s2); I=Image.new('RGB',(W2,int(2.7*s2)+int(1.45*s2)),'white'); d=ImageDraw.Draw(I); fx=lambda x:(x+2.95)*s2; fz=lambda z:(2.62-z)*s2; fy=lambda y:2.7*s2+(.72-y)*s2
    for q,c in ((~arm,(205,185,150)),(arm,(170,195,215))):
        p=Q[q][::3]; 
        for a1 in p: d.point((fx(a1[0]),fz(a1[2])),fill=c); d.point((fx(a1[0]),fy(a1[1])),fill=c)
    A=np.array(ST); d.line([(fx(x),fz(z)) for x,z in A[:,[0,1]]],fill=(200,0,0),width=2); d.line([(fx(x),fz(z)) for x,z in A[:,[0,2]]],fill=(200,0,0),width=2); d.line([(fx(x),fz(z)) for x,z in A[:,[0,4]]],fill=(0,120,0))
    d.line([(fx(x),fy(w)) for x,w in A[:,[0,3]]],fill=(200,0,0),width=2); d.line([(fx(x),fy(-w)) for x,w in A[:,[0,3]]],fill=(200,0,0),width=2)
    for x in np.arange(-2.75,2.8,.25): d.line([(fx(x),0),(fx(x),I.size[1])],fill=(225,225,245)); d.text((fx(x)+2,2),'%.2f'%x,fill=(0,0,160),font=fs)
    for z in np.arange(0,2.6,.25): d.line([(0,fz(z)),(W2,fz(z))],fill=(225,225,245)); d.text((2,fz(z)-14),'%.2f'%z,fill=(0,0,160),font=fs)
    I.save(OUT+'body_side_top.png'); print(I.size)
    json.dump(dict(stations=ST,volumes={k:v[0] for k,v in V.items()},legs=LEG,mass=tot,com=mom/tot),open(OUT+'body.json','w'))

import numpy as np, json
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
o=json.load(open(B+'work_head/dig/out2560.json')); e=json.load(open(B+'work_head/dig/edges2560.json')); A=17.5
def rot(p,a):
    a=np.radians(a); c,s=np.cos(a),np.sin(a); p=np.atleast_2d(np.array(p)); return np.c_[p[:,0]*c-p[:,1]*s,p[:,0]*s+p[:,1]*c]
o2={k:np.array(v) for k,v in o.items()}
o2['jaw_with_teeth']=rot(o['jaw_with_teeth'],A); o2['mandibular_fenestra']=rot(o['mandibular_fenestra'],A); de=rot(e['dentary_edge_drawn'],A)
j=o2['jaw_with_teeth']; print('jaw closed: x %.0f..%.0f z %.0f..%.0f'%(j[:,0].min(),j[:,0].max(),j[:,1].min(),j[:,1].max()))
s=o2['skull_with_teeth']; print('skull x %.0f..%.0f z %.0f..%.0f'%(s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()))
# lower edge of jaw and upper edge of skull per station
def span(poly,x):
    p=np.vstack([poly,poly[:1]]); z=[]
    for (x0,z0),(x1,z1) in zip(p[:-1],p[1:]):
        if (x0-x)*(x1-x)<=0 and x0!=x1: z.append(z0+(z1-z0)*(x-x0)/(x1-x0))
    return (min(z),max(z)) if z else (np.nan,np.nan)
U=np.array(e['upper_edge'])
for x in range(-60,810,30): 
    a=span(s,x); b=span(j,x); print(x,'skull %.0f..%.0f'%a,'jaw %.0f..%.0f'%b,'upper edge %.0f'%np.interp(x,U[:,0],U[:,1],left=np.nan,right=np.nan),'dentary edge %.0f'%np.interp(x,de[:,0],de[:,1],left=np.nan,right=np.nan))
k=1.3; X=lambda x:(830-x)*k+10; Y=lambda z:(430-z)*k
im=Image.new('RGB',(int(920*k)+20,int(620*k)),'white'); D=ImageDraw.Draw(im)
for n,c in [('jaw_with_teeth',(0,0,200)),('skull_with_teeth',(200,0,0)),('naris',(0,140,0)),('maxillary_fenestra',(160,0,160)),('antorbital_fenestra',(0,140,140)),('orbit',(200,80,0)),('lateral_temporal_fenestra',(90,90,0)),('mandibular_fenestra',(0,120,220))]:
    D.line([(X(a),Y(b)) for a,b in np.vstack([o2[n],o2[n][:1]])],fill=c,width=2)
D.line([(X(a),Y(b)) for a,b in de],fill=(0,0,0),width=2); D.line([(X(a),Y(b)) for a,b in U],fill=(0,0,0),width=2)
im.save(B+'work_head/dig/closed2560.png'); print(im.size)
json.dump({k:np.round(v,1).tolist() for k,v in o2.items()}|{'dentary_tooth_edge':de.round(1).tolist(),'upper_tooth_edge':U.round(1).tolist(),'closing_angle':A},open(B+'work_head/dig/closed2560.json','w'))

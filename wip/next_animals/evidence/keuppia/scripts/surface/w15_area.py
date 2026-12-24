"""Skin area and number of colour dots from the body and arm tables of fossils.json and the dot densities of this file; correct distances of the drawn suckers."""
import sys, json, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
F=json.load(open(K+'fossils.json'))['recommendation']; d=load(); R=d['recommendation']
g=lambda k: R['chromatophores']['regions'][k]['all_per_mm2']
b=np.array(F['body_stations']['rows'],float); x,a,c=b[:,0],b[:,2],b[:,3]
per=lambda p,q: np.pi*(3*(p+q)-np.sqrt((3*p+q)*(p+3*q)))
s=np.hypot(np.diff(x),np.diff((a+c)/2)); P=per(a,c); da=(P[1:]+P[:-1])/2*s; xm=(x[1:]+x[:-1])/2
end=da[xm<-119].sum(); mantle=da[(xm>=-119)&(xm<-32)].sum(); head=da[xm>=-32].sum(); fine=np.linspace(x[0],x[-1],400)
t=np.array(F['arms']['stations']['rows'],float); q=np.linspace(0,188,1881); w=np.interp(q,t[:,1],t[:,2]); h=np.interp(q,t[:,1],t[:,3]); pa=per(w/2,h/2); dq=.1
A=lambda lo,hi: float((pa[(q>=lo)&(q<hi)]*dq).sum())*8
near,far,tip=A(0,100),A(100,178),A(178,188.1)
web=np.pi*(26.5**2-12**2)-8*9.3*14.5; fin=2*F['fins']['area']['value']
back=.60; # share of an arm's girth that is back and sides; the rest carries suckers
area=dict(mantle_end=end,mantle=mantle,head=head,arms_near_100mm=near,arms_far=far,arm_tips=tip,web_each_side=web,fins_each_side=fin)
tot=end+mantle+head+near+far+tip+2*web+2*fin
n=end*g('mantle_end')+mantle/3*(g('mantle_back')+g('mantle_side')+g('mantle_belly'))+head*(.5*g('head_top')+.25*g('mantle_side')+.25*g('mantle_belly'))+back*(near*g('arm_back_near')+far*g('arm_back_far')+tip*g('arm_tip'))+(1-back)*(near+far+tip)*g('between_sucker_rows')+web*(g('web_outside')+g('web_inside'))+fin*.4*g('fin_upper')
print({k:round(float(v)) for k,v in area.items()},'total mm2',round(float(tot)),'dots million',round(n/1e6,1))
S0=1001*173**.77; print('formula at 173 g',round(S0),'x230 =',round(S0*230/1e6,1))
M_={m['id']:m for m in d['measurements']}
M_['skin_area'].update(value={'at 173 g':int(round(S0,-2))},how='printed formula, evaluated by me for 173 g (weight from fossils.json)',note='check: %d mm2 when the skin of the recommended body, arms (without suckers), web and fins is added up (areas in recommendation.chromatophores.whole_animal)'%round(float(tot),-2))
M_['holo_sucker_pitch'].update(what='suckers of one row, centre to centre',value={'arm IV left, 47 to 103 mm from the mouth':'4.4 falling to 1.5','arm III left, 62 to 101 mm':'2.4 falling to 1.3','arm III right, 66 to 108 mm':'3.1 falling to 2.4','medians':[2.4,1.77,2.75]},how='centres read by the fossil team; distances corrected after fossils.json (ho_suckers_range); the rings touch in the sketch, so spacing = ring diameter there',note='ring diameter / arm width at the same place = 0.27 to 0.56, mean 0.39. fossils.json (ho_sucker_pitch) gives the law 4.1, 3.1, 2.5, 2.3, 1.85, 1.7 mm at 50, 60, 70, 80, 90, 100 mm from the mouth')
R['chromatophores']['whole_animal']=dict(value='about %d million'%round(n/1e6),range='5 to 15 million',basis='estimated',confidence='low',source='densities of this table x areas from fossils.json (body_stations, arms.stations)',note='texture work, never geometry',area_mm2={k:int(round(float(v),-1)) for k,v in area.items()})
for f in d['figures']:
    if f['path'].endswith('recommended_sucker_layout.png'): f['shows']='sucker side of a 188 mm arm drawn from the recommended table: 117 suckers per row, rows shifted by one third of the spacing, leaning 12 deg outward; no two rims touch'
save(d)

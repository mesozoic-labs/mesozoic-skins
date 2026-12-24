import json,numpy as np
from scipy.interpolate import PchipInterpolator as PC
E=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/evidence.json')); Q=E['recommendation']; B=np.array(Q['stations']['body']['rows'],float); W,Hh=PC(B[:,0],B[:,2]),PC(B[:,0],B[:,3])
c=np.array([-15.6,13,8.]); R=8.0  # ball 7.5 + 0.5 skin
g=np.arange(-8.05,8.06,0.1); X,Y,Z=np.meshgrid(g,g,g,indexing='ij'); ins=X**2+Y**2+Z**2<=R*R; x,y,z=X+c[0],Y+c[1],Z+c[2]; w,h=W(np.clip(x,-128,0)),Hh(np.clip(x,-128,0)); o=(y/w)**2+(z/h)**2
print('volume of one dome outside the head cm3',(ins&(o>1)).sum()*1e-3/1000)
# height above the local skin, perpendicular
a=np.linspace(0,2*np.pi,7201); P=np.c_[W(-15.6)*np.cos(a),Hh(-15.6)*np.sin(a)]
for r_ in (7.5,8.0):
    b=np.linspace(0,np.pi,721); q=np.c_[13+r_*np.cos(b),8+r_*np.sin(b)]; q=np.r_[q,np.c_[13+r_*np.cos(-b),8+r_*np.sin(-b)]]; out=(q[:,0]/W(-15.6))**2+(q[:,1]/Hh(-15.6))**2>1; d=np.array([np.hypot(*(P-k).T).min() for k in q[out]]); i=d.argmax(); print('ball radius',r_,'highest over the local skin %.1f mm at y %.1f z %.1f'%(d[i],*q[out][i]),'| chord across the opening %.1f mm'%np.hypot(*(q[out][0]-q[out][-1])))
    ang=np.degrees(np.arctan2(q[out][:,1]-8,q[out][:,0]-13)); print('   free part of the ball from',ang.min().round(),'to',ang.max().round(),'deg')
print({k:v for k,v in Q['weight_and_water']['volumes_cm3'].items()})
print(json.dumps(Q['eyes'],ensure_ascii=False)[:5200])

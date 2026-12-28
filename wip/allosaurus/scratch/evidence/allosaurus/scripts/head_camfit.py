# camera fit to the photograph of DINO 2560 from in front and above (Chure & Loewen 2020 Fig. 11E); side view coordinates known, widths unknown
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from PIL import Image, ImageDraw
pp=np.array([235.,600.])
def cam(p,X):
    f=p[0]*1000; r=Ro.from_rotvec(p[1:4]).as_matrix(); c=p[4:7]*1000; q=(np.asarray(X,float)-c)@r.T; return pp+f*q[:,:2]/q[:,2:3]
def look(az,el,dist,target,roll):
    # camera in front of and above the head looking back; returns rotvec and position
    a,e=np.radians(az),np.radians(el); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); c=np.array(target)+d*dist; fwd=-d; up=np.array([0,0,1.]); 
    right=np.cross(fwd,up); right/=np.linalg.norm(right); dn=np.cross(fwd,right); R=np.stack([right,dn,fwd]); rr=np.radians(roll); R=np.array([[np.cos(rr),-np.sin(rr),0],[np.sin(rr),np.cos(rr),0],[0,0,1]])@R; return Ro.from_matrix(R).as_rotvec(),c
# landmarks: (x, y sign or 0, z, key) -> image. Seen from the front: image left = animal's right (y negative)
LM=[((62,0,376),None,(210,35)),((803,0,112),None,(372,1140)),((238,-1,404),'crest',(68,252)),((238,1,404),'crest',(378,193)),((112,-1,318),'po',(48,170)),((112,1,318),'po',(398,150)),((735,0,281),None,(383,1000))]
keys=['crest','po']
def resid(v,LM=LM,full=False):
    X=[];I=[]
    for (x,s,z),k,im in LM:
        y=0 if k is None else s*v[7+keys.index(k)]*100; X.append((x,y,z)); I.append(im)
    e=(cam(v[:7],X)-np.array(I,float)); return e if full else e.ravel()
best=None
for el in (35,45,55,65):
    for dist in (1500,2500,4000):
        for az in (-8,0,8):
            rv,c=look(az,el,dist,(400,0,250),0); f=1150/ (900/dist)/1000*0.9
            v0=np.r_[f,rv,c/1000,1.2,1.6]
            try: r=least_squares(resid,v0,x_scale='jac',max_nfev=400)
            except Exception as e: continue
            if best is None or r.cost<best.cost: best=r; print(el,dist,az,round(r.cost,2),np.round(r.x,3))
v=best.x; print('residuals px',np.round(resid(v,full=True),1).tolist()); d=v[4:7]*1000-np.array([400,0,250]); print('camera at',np.round(v[4:7]*1000),'distance',np.linalg.norm(d),'elev',np.degrees(np.arcsin(d[2]/np.linalg.norm(d))),'azim',np.degrees(np.arctan2(d[1],d[0])))
print('half widths DINO 2560: crest %.0f postorbital %.0f ; x 0.81 = %.0f %.0f'%(v[7]*100,v[8]*100,v[7]*81,v[8]*81))
np.save(B+'work_head/camE.npy',v)

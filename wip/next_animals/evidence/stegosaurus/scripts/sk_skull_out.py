import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *; from skimage import measure,morphology; import json
from skimage.measure import approximate_polygon
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']; f=np.load(OUT+'skull_frames.npz')
S=np.full_like(V,np.nan)
for r in (11,28): p,x,y,u=[f['%d_%s'%(r,k)] for k in 'pxyz']; q=V[vr==r]-p; S[vr==r]=np.c_[q@x,q@y,q@u]
# drop the loose hyoid rod behind the skull (x<-128, z<-8, right side)
sk=fr==11; T=S[F]; rod=sk&(T[:,:,0].max(1)<-119)&(T[:,:,2].max(1)<-8)&(T[:,:,1].max(1)<-52); print('rod faces',rod.sum()); sk&=~rod
jw=fr==28; Q=np.array([-90.,0,-80.]); G=np.array([-125.,0,42.]); a=np.radians(31.); R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
J=S.copy(); J[vr==28]=(S[vr==28]-G)@R.T+Q
def mask(X,k,ax,box,res):
    r,u=ax; im,inf=render(X,F[k],r,u,res,box=box,colors=np.full((k.sum(),3),120)); return np.asarray(im).astype(int).sum(2)<750,im
def cont(M,box,res,tol=0.4,holes=0):
    c=[]; 
    for w in measure.find_contours(np.pad(M,1).astype(float),0.5):
        w=(w-1)[:,::-1]; P=np.c_[(w[:,0]+.5)/res+box[0],box[3]-(w[:,1]+.5)/res]; A=0.5*np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1]); c.append((abs(A),P))
    c.sort(key=lambda t:-t[0]); return [(A,approximate_polygon(P,tol)) for A,P in c]
res=4; O={}
side=((1,0,0),(0,0,1)); top=((1,0,0),(0,1,0)); front=((0,1,0),(0,0,1)); bs=(-200,230,-170,80); bt=(-200,230,-110,110); bf=(-110,110,-170,80)
M,im=mask(S,sk,side,bs,res); C=cont(morphology.binary_closing(M,morphology.disk(3)),bs,res); O['skull_side']=C[0][1]
hol=cont(~M,bs,res); print('side holes',[(round(A),P.mean(0).round().tolist(),P.min(0).round().tolist(),P.max(0).round().tolist()) for A,P in hol[1:8]])
Mt,imt=mask(S,sk,top,bt,res); O['skull_top']=cont(morphology.binary_closing(Mt,morphology.disk(3)),bt,res)[0][1]
ht=cont(~Mt,bt,res); print('top holes',[(round(A),P.min(0).round().tolist(),P.max(0).round().tolist()) for A,P in ht[1:8]])
Mf,_=mask(S,sk,front,bf,res); O['skull_front']=cont(morphology.binary_closing(Mf,morphology.disk(3)),bf,res)[0][1]
Mj,_=mask(J,jw,side,bs,res); O['jaw_side_closed']=cont(morphology.binary_closing(Mj,morphology.disk(3)),bs,res)[0][1]
Mjt,_=mask(J,jw,top,bt,res); O['jaw_top_closed']=cont(morphology.binary_closing(Mjt,morphology.disk(3)),bt,res)[0][1]
Mc,imc=mask(J,sk|jw,side,bs,res); O['head_side_closed']=cont(morphology.binary_closing(Mc,morphology.disk(6)),bs,res)[0][1]
Mcf,_=mask(J,sk|jw,front,bf,res); O['head_front_closed']=cont(morphology.binary_closing(Mcf,morphology.disk(6)),bf,res)[0][1]
np.savez(OUT+'skull_posed.npz',J=J[np.isin(vr,(11,28))],idx=np.where(np.isin(vr,(11,28)))[0],rod=np.where(rod)[0])
# stations (skull alone, jaw closed)
print(' x | skull top bottom | y right..left | jaw top bottom halfwidth'); st=[]
A=np.concatenate([S[F[sk]].reshape(-1,3)]); 
for x in range(-150,216,15):
    col=lambda M,b:np.where(M[:,int((x-b[0])*res)])[0]
    c=col(M,bs); t=col(Mt,bt); j=col(Mj,bs); jt=col(Mjt,bt); e=lambda c,b:(None,None) if len(c)==0 else (b[3]-(c.max()+.5)/res,b[3]-(c.min()+.5)/res)
    s0,s1=e(c,bs); y0,y1=e(t,bt); j0,j1=e(j,bs); k0,k1=e(jt,bt); r=lambda v:None if v is None else round(v,1); st.append([x,r(s1),r(s0),r(y0),r(y1),r(j1),r(j0),r(k0),r(k1)]); print(st[-1])
json.dump(dict(outlines={k:np.round(v,1).tolist() for k,v in O.items()},stations=st,holes_side=[np.round(P,1).tolist() for A,P in hol[1:6]],holes_top=[np.round(P,1).tolist() for A,P in ht[1:5]]),open(OUT+'skull_outlines.json','w'))
P=S[vr==11]; b=P[(np.abs(P[:,1])<16)&(P[:,0]<-100)]; print('rear mid points\n',b[np.argsort(b[:,0])][:14].round())
g=[grid(im,dict(box=bs,res=res),20,1,fs=9) if False else None]
def ov(im,box,polys,name):
    I=Image.fromarray(np.asarray(im).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(I)
    for P,c in polys: d.line([((x-box[0])*res,(box[3]-y)*res) for x,y in list(P)+[P[0]]],fill=c,width=2)
    I.save(OUT+name); print(name,I.size)
ov(imc,bs,[(O['skull_side'],(220,0,0)),(O['jaw_side_closed'],(0,80,220))]+[(P,(0,150,0)) for A,P in hol[1:6]],'skull_side_ov.png'); ov(imt,bt,[(O['skull_top'],(220,0,0)),(O['jaw_top_closed'],(0,80,220))]+[(P,(0,150,0)) for A,P in ht[1:5]],'skull_top_ov.png')

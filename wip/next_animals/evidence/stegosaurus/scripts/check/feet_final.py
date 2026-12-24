# final soles and hooves of the LEFT feet in world axes (mm); hind foot turned 20 degrees outward about the ankle; foot bones in standing_bones_checked.npz turned too
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
from feetplan import hind,fore,turn,S
from PIL import Image,ImageDraw
from skimage import measure
from skimage.measure import points_in_poly
from scipy import ndimage as nd
A=np.array([-.045,.285]); C=np.array([1.245,.275])
def res(P,n=120):
    P=np.vstack([P,P[:1]]); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,t[-1],n,endpoint=False); return np.c_[np.interp(q,t,P[:,0]),np.interp(q,t,P[:,1])]
H={'II':hind('plan_hoof_hind_right_digit_II',-19,-7),'III':hind('plan_hoof_hind_right_digit_III'),'IV':hind('plan_hoof_hind_right_digit_IV',14,7)}
# sole: plan sole with the toe lobes II and IV moved like their hooves
X,Y=np.meshgrid(np.arange(-.26,.18,.001),np.arange(.06,.46,.001),indexing='ij'); G=np.c_[X.ravel(),Y.ravel()]
ins=lambda P: points_in_poly(G,P).reshape(X.shape)
O=hind('plan_sole_hindfoot_right'); base=ins(O)
m=base&~((X>.02)&(Y<.205))&~((X>-.01)&(Y>.312))          # take the two side toes off ...
O2=hind('plan_sole_hindfoot_right',-19,-7); O4=hind('plan_sole_hindfoot_right',14,7)
m|=ins(O2)&(Y<.205)&(X>-.10); m|=ins(O4)&(Y>.312)&(X>-.06)      # ... and put them back where the hooves are
for h in H.values(): m|=ins(h)
from skimage.morphology import convex_hull_image
q=m&(X<.015); m|=convex_hull_image(q)&(X<.015)      # heel and sides without kinks
g=nd.gaussian_filter(m.astype(float),5); c=max(measure.find_contours(g,.5),key=len); sole=res(np.c_[-.26+c[:,0]*.001,.06+c[:,1]*.001])
print('hind sole straight: x %.3f..%.3f y %.3f..%.3f'%(sole[:,0].min(),sole[:,0].max(),sole[:,1].min(),sole[:,1].max()))
out={'left_hind_sole':turn(sole,20,A)}; out.update({'left_hind_hoof_'+k:turn(res(v,72),20,A) for k,v in H.items()})
# fore foot: sole scaled to 195 x 290, hooves keep their own size and move with the edge
def foreh(n):
    P=np.array(S[n]['points'],float); L=np.array(S['plan_sole_forefoot_right']['points'],float); mid=(L.max(0)+L.min(0))/2; c0=(P.max(0)+P.min(0))/2; d=(c0-mid)*[195/177,290/270]; q=(P-c0+d)*[1,-1]/1000; a=np.radians(20); return q@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+C
out['left_fore_sole']=res(fore('plan_sole_forefoot_right')); out.update({'left_fore_hoof_'+k:res(foreh('plan_hoof_fore_right_digit_'+k),72) for k in('I','II')})
for k,P in out.items(): print(k,'x %.3f..%.3f y %.3f..%.3f'%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
z=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v=z['v'].astype(float).copy(); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]; v0=np.load(B+'standing_bones_sophie.npz',allow_pickle=True)['v'].astype(float)
for n,s in (('foot_L',1),('foot_R',-1)):
    i=np.unique(f[b==names.index(n)]); P=v0[i].copy(); P[:,:2]=turn(P[:,:2],20*s,A*[1,s]); v[i]=P
np.savez_compressed(B+'standing_bones_checked.npz',v=v.astype(np.float32),f=f,bone=b,names=np.array(names))
R=json.load(open(B+'work_check/fixed.json')); tj={}
for j in R['rec']['joints']:
    if j['name'].startswith(('toe base','hoof tip')):
        p=np.array(next(q['position'] for q in json.load(open(B+'skeleton.json'))['recommendation']['joints'] if q['name']==j['name'])); q=turn(p[None,:2],20,A)[0]; tj[j['name']]=[round(float(q[0]),3),round(float(q[1]),3),p[2]]
print(tj)
json.dump(dict(outlines={k:(P*1000).round(1).tolist() for k,P in out.items()},joints=tj),open(B+'work_check/feet_final.json','w'))
im=Image.new('RGB',(1500,900),'white'); d=ImageDraw.Draw(im); k=1700
def T(P,off): return [((q[0]-off[0])*k+off[2],860-(q[1]-off[1])*k) for q in np.asarray(P)[:,:2]]
for bn,off in (('foot_L',(-.25,.05,20)),('hand_L',(1.08,.05,790))):
    P=v[np.unique(f[b==names.index(bn)])]
    for lo,hi,c in ((0,.045,'#c03030'),(.045,.09,'#e0a040'),(.09,.3,'#b0b0b0')):
        for q in T(P[(P[:,2]>=lo)&(P[:,2]<hi)],off): d.ellipse((q[0]-1,q[1]-1,q[0]+1,q[1]+1),fill=c)
for n,P in out.items():
    off=(-.25,.05,20) if 'hind' in n else (1.08,.05,790); d.line(T(np.vstack([P,P[:1]]),off),fill='blue' if 'sole' in n else '#109010',width=2)
for n,p in tj.items(): q=T([p],(-.25,.05,20))[0]; d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),outline='black')
for j in R['rec']['joints']:
    if j['name'].startswith('finger') or j['name']=='wrist': q=T([j['position']],(1.08,.05,790))[0]; d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),outline='black'); d.text((q[0]+5,q[1]-5),j['name'][:14],fill='black')
im.save(B+'work_check/look/feet_final.png')

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r,o=load(); fx=json.load(open(B+'work_check/fixed.json')); r=fx['rec']; o=dict(o)
for k,p in fx['outlines'].items(): o[k]=dict(points=p)
K=Skin(r,o,'outline'); E=Skin(r,o,'ellipse')
def vol(S):
    A=2*np.trapezoid(S.W,U,axis=1)*(S.top-S.bot); return A,np.trapezoid(A,S.x)
A,V=vol(K); A2,V2=vol(E); print('body volume from outlines %.4f, from the numbers of the table (superellipse) %.4f m3; table areas %.4f'%(V,V2,np.trapezoid([q['area_m2'] for q in r['body_stations']],K.x)))
# head
h=r['head_stations']; hx=np.array([q['x'] for q in h]); ha=np.array([(q['top']-q['bottom'])*2*q['half_width']*np.pi/4 for q in h]); 
xa=np.r_[2.42,hx]; aa=np.r_[A[-1],ha]; VH=np.trapezoid(aa,xa); print('head + last bit of the neck %.4f m3 (head alone from 2.483: %.4f)'%(VH,np.trapezoid(np.interp(np.linspace(2.483,2.815,60),xa,aa),np.linspace(2.483,2.815,60))))
def limb(L,top):
    z=np.array([q['z'] for q in L])[::-1]; a=np.array([(q['x_front']-q['x_rear'])*(q['y_outer']-q['y_inner'])*np.pi/4 for q in L])[::-1]; return z,a
# limb parts outside the body: sample points
rng=np.random.default_rng(0)
def limbvol(which,n=400000):
    L=K.hind if which=='hind' else K.fore; z0,z1=0,max(q['z'] for q in L); lo=np.array([min(q['x_rear'] for q in L),min(q['y_inner'] for q in L),z0]); hi=np.array([max(q['x_front'] for q in L),max(q['y_outer'] for q in L),z1])
    P=lo+rng.random((n,3))*(hi-lo); inn=K.limb_out(P,which)<0; out=K.body_out(P)[0]>0; return np.prod(hi-lo)*np.mean(inn),np.prod(hi-lo)*np.mean(inn&out),P[inn&out].mean(0)
vh=limbvol('hind'); vf=limbvol('fore'); print('hind limb whole %.4f outside the trunk %.4f; fore %.4f / %.4f m3'%(vh[0],vh[1],vf[0],vf[1]))
tot=V+VH+2*vh[1]+2*vf[1]; print('sum %.4f m3 without plates and spikes'%tot)
# centre of mass (uniform density)
zc=[ (np.trapezoid((K.bot[i]+U*(K.top[i]-K.bot[i]))*K.W[i],U)/max(np.trapezoid(K.W[i],U),1e-9)) for i in range(len(K.x))]
cx=(np.trapezoid(A*K.x,K.x)+np.trapezoid(aa*xa,xa)+2*vh[1]*vh[2][0]+2*vf[1]*vf[2][0])/tot; cz=(np.trapezoid(A*np.array(zc),K.x)+np.trapezoid(aa*1.17,xa)+2*vh[1]*vh[2][2]+2*vf[1]*vf[2][2])/tot
print('centre x %.3f z %.3f'%(cx,cz)); 
for d in (950,1000): print('density',d,'mass',round(tot*d))
# by zone
for z in ('tail','hips','ribs','shoulders and neck base','neck'):
    i=[k for k,q in enumerate(K.zone) if q==z]; a,b=i[0],min(i[-1]+1,len(K.x)-1); xs=np.linspace(K.x[a],K.x[b],200); print(z,'%.2f..%.2f'%(xs[0],xs[-1]),'%.4f m3'%np.trapezoid(np.interp(xs,K.x,A),xs))

"""Volume of the recommended outline without counting anything twice (voxels of 15 mm), mass at several densities."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from sk_body import HEAD
from sk_flesh import HIND,FORE
from sk_flesh import hw,XS
h=.015; X=np.arange(-2.9,2.85,h)+h/2; Y=np.arange(0,.75,h)+h/2; Zz=np.arange(0,1.92,h)+h/2; part=np.zeros((len(X),len(Y),len(Zz)),np.int8)
yy,zz=np.meshgrid(Y,Zz,indexing='ij')
for i,x in enumerate(X):
    if XS[0]<=x<=XS[-1]:
        w=hw(np.full(len(Zz),x),Zz); part[i][yy<w[None,:]]=1 if x<-.32 else 2 if x<1.55 else 3
    elif x>2.42:
        H=np.array(HEAD); t,b,w=[np.interp(x,H[:,0],H[:,k]) for k in(1,2,3)]; m=(t+b)/2
        if x<2.815: part[i][(np.abs((zz-m)/((t-b)/2))**2.4+(yy/w)**2.4)<1]=4
xx,yy2=np.meshgrid(X,Y,indexing='ij')
def limb(L,code,z0,z1):
    L=np.array(L)[::-1]
    for k,z in enumerate(Zz):
        if z0<=z<=z1:
            c=[np.interp(z,L[:,2],L[:,j]) for j in(0,1,3,4)]; ins=((xx-c[0])/c[2])**2+((yy2-c[1])/c[3])**2<1; s=part[:,:,k]; s[ins&(s==0)]=code
limb(HIND,5,0,1.38); limb(FORE,6,0,.90)
V=[2*(part==i).sum()*h**3 for i in range(1,7)]; names=['tail','trunk','neck','head','hind limbs outside the trunk, with feet','forelimbs outside the trunk, with hands']
extra={'plates and spikes, bone and horn above the skin':.0165*1.35}
for n,v in zip(names,V): print('%-50s %.4f'%(n,v))
tot=sum(V)+sum(extra.values()); den=[1000,850,800,1000,1000,1000]; m1=sum(v*d for v,d in zip(V,den))+extra['plates and spikes, bone and horn above the skin']*1800
cx=[ (X[:,None,None]*(part==i)).sum()/max(1,(part==i).sum()) for i in range(1,7)]; com=(sum(v*d*c for v,d,c in zip(V,den,cx))+extra['plates and spikes, bone and horn above the skin']*1800*-.35)/m1
cz=[ (Zz[None,None,:]*(part==i)).sum()/max(1,(part==i).sum()) for i in range(1,7)]; comz=(sum(v*d*c for v,d,c in zip(V,den,cz))+extra['plates and spikes, bone and horn above the skin']*1800*2.0)/m1
masses={n:round(v*d,1) for n,v,d in zip(names,V,den)}
print('total %.3f m3; densities of Dempsey: %.0f kg; 950: %.0f; 1000: %.0f; centre of mass x %.3f z %.3f'%(tot,m1,tot*950,tot*1000,com,comz)); print(masses,[round(q,3) for q in cx])
json.dump(dict(volumes=dict(zip(names,V)),extra=extra,total=tot,mass_D25_densities=m1,mass_950=tot*950,mass_1000=tot*1000,com=[com,comz],mass_parts=masses),open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/union.json','w'))

import numpy as np, stage
for f,c in stage.SOLES.items(): print(f,"circles",len(c),"long",round(np.ptp(np.r_[c[:,0]-c[:,2],c[:,0]+c[:,2]])*1000),"wide",round(np.ptp(np.r_[c[:,1]-c[:,2],c[:,1]+c[:,2]])*1000), "x from",round((c[:,0]-c[:,2]).min()*1000),"to",round((c[:,0]+c[:,2]).max()*1000))
x,y=np.linspace(-0.25,0.65,901),np.linspace(-0.05,0.5,551)
a,b=np.meshgrid(x,y,indexing="ij")
h,c,f=stage.PRINTS(a.ravel(),b.ravel(),[(stage.SOLES["left_toe_3"],0)])
c=c.reshape(a.shape); h=h.reshape(a.shape)
for k in (0.5,0.1): ins=c<k; print("print where clear <",k,round(1000*np.ptp(a[ins])), round(1000*np.ptp(b[ins])), "area", round(ins.sum()*1e-6,4))
g=stage.height(a.ravel(),b.ravel()); print("lowest",g.min().round(4),"highest",g.max().round(4),"level",stage.land(np.array([0.9]),np.array([0.2]))[0].round(4))
X=np.linspace(-9,-1,4000); Y=np.linspace(-0.45,0.45,40); a,b=np.meshgrid(X,Y); g=stage.height(a.ravel(),b.ravel()); print("older: lowest",g.min().round(4),"highest",g.max().round(4))

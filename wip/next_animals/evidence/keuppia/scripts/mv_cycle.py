import json,numpy as np
D="/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/"
b=json.load(open(D+"work/bartol3.json")); t=np.array(b["t_s"])
f=lambda k,x: np.interp(x,t,b[k])
wide=[0.635,1.28,1.88]
# refine the widest moments
fine=np.arange(0.02,1.98,0.001)
w=[]
for a,bb in ((0.5,0.75),(1.15,1.4),(1.75,1.97)):
    s=fine[(fine>a)&(fine<bb)]; v=f("mantle",s); top=v.max(); w.append(s[v>top-0.0008].mean())
print("widest at",np.round(w,3),"periods",np.diff(w).round(3))
ph=np.arange(0,1.0001,0.05)
tab={}
for k in ("mantle","speed","accel","mantle_angle","arm_angle","fin"):
    cyc=[f(k,w[i]+ph*(w[i+1]-w[i])) for i in range(2)]
    tab[k]=np.array(cyc)
m=tab["mantle"].mean(0); mean_d=1.585
print("phase width/widest speed(rel) speed/6 accel mantleangle armangle")
for i,p in enumerate(ph): print(f"{p:4.2f} {m[i]/m.max():.3f} {tab['speed'].mean(0)[i]:6.2f} {1+tab['speed'].mean(0)[i]/6:.2f} {tab['accel'].mean(0)[i]:6.1f} {tab['mantle_angle'].mean(0)[i]:.1f} {tab['arm_angle'].mean(0)[i]:.1f}")
json.dump({"phase":ph.round(3).tolist(),"width_over_widest":(m/m.max()).round(4).tolist(),"speed_over_mean":(1+tab['speed'].mean(0)/6).round(3).tolist(),"accel_cm_s2":tab['accel'].mean(0).round(1).tolist(),"mantle_angle":tab['mantle_angle'].mean(0).round(1).tolist(),"arm_angle":tab['arm_angle'].mean(0).round(1).tolist(),"widest_at_s":np.round(w,3).tolist()},open(D+"work/bartol3_cycle.json","w"))

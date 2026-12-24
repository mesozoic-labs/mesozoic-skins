import numpy as np, json
fits={'Octopus vulgaris':(0.452,2.989,238,'3 to 30'),'Octopus salutii':(0.678,2.705,66,'2.9 to 11.6'),'Eledone cirrhosa':(0.534,2.618,516,'1.9 to 11.4'),'Eledone moschata':(1.154,2.281,644,'2.9 to 14.8'),'Tremoctopus violaceus, females':(2.999,1.940,5,'7.5 to 10.3'),'Ocythoe tuberculata, females':(0.799,2.484,9,'17 to 33.5'),'Bathypolypus sponsalis':(2.727,1.684,6,'2.7 to 6.3'),'Octopus (Amphioctopus) aegina':(1.069,2.269,15,'3.2 to 5.2')}
for k,(a,b,n,r) in fits.items(): print(k,round(a*11.0**b),round(a*11.2**b),n,r)
# arms and body from the fossil team's living shape
g=json.load(open('work_fossils/geo.json'))['G']; print('body',g['body_volume_cm3'],'mantle',g['mantle_volume_cm3'],'arm',g['one_arm_volume_cm3'],'all',g['body_volume_cm3']+8*g['one_arm_volume_cm3'])
V=g['body_volume_cm3']+8*g['one_arm_volume_cm3']
for rho in (1.03,1.045,1.06): print('mass if solid',rho,round(V*rho,1))
# upper body volume: flattened width taken as the living width
print('ellipsoid 112x63x55',np.pi/6*11.2*6.3*5.5)
# sinking of kazakidi's octopus: 180 g at 51 mm/s with arms open
rho=1027
for A in (0.011,0.03): F=0.5*rho*1.1*A*0.051**2; W=0.180*9.81; print('area',A,'force',round(F,4),'share of weight',round(F/W*100,2),'%','density excess kg/m3 approx',round(F/W*1027/(1-F/W),1))
# weight in water of a 0.2 to 0.3 kg animal for excess density of 0.9 to 4 %
for m in (0.20,0.24,0.30): print(m,[round(m*9.81*s,3) for s in (0.0005,0.009,0.025,0.04)])
# jet check with the living body
A=np.pi/4*0.050*0.042; rho=1027
for v in (0.12,0.17,0.45): print('v',v,'drag Cd .4',round(0.5*rho*v*v*A*0.4,4),'Cd .8',round(0.5*rho*v*v*A*0.8,4))
Vm=g['mantle_volume_cm3']
for w in (0.9,0.87,0.845,0.72): print('width',w,'water out cm3',round(Vm*(1-w*w),1))
for w,d,t in ((0.87,0.009,0.85),(0.845,0.009,0.85),(0.72,0.011,0.35)):
    Q=Vm*1e-6*(1-w*w); a=np.pi/4*d*d; u=Q/t/a; I=rho*Q*u; print('w',w,'jet m/s',round(u,2),'impulse N s',round(I,4),'mean thrust over 1.35 s',round(I/1.35,4),'Froude eff. at .124',round(2*0.124/(u+0.124),2))

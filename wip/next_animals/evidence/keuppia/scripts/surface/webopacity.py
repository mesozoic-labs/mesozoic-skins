import numpy as np
lin=lambda c: np.where(np.array(c)/255<=.04045,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4)
bg=lin([66,74,85]); su=lin([162,165,169]); tray=lin([172,171,176])
print('spread web against dark wall, share of white (0 clear, 1 as white as the suckers), linear light R G B')
for n,c in dict(outer1=[88,91,101],outer2=[95,96,99],inner1=[122,112,107],inner2=[115,111,111]).items(): print('  ',n,np.round((lin(c)-bg)/(su-bg),2))
print('web over a white tray, light left R G B')
for n,c in dict(near_arm_bases=[129,89,60],middle=[151,124,93],outer=[160,158,153]).items(): print('  ',n,np.round(lin(c)/tray,2))
print('depth m, share of surface light left at 625/550/475 nm')
for t,k in dict(IB=[.315,.072,.033],II=[.335,.089,.062]).items():
    for z in (10,20,40,60,80): print('  ',t,z,np.round(np.exp(-np.array(k)*z),4))

import sys, json, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); R=d['recommendation']; O=d['outlines']
t=np.radians(np.arange(0,180,7.5)); top=np.c_[.5*np.cos(t),.5*np.sin(t)]
u=np.radians(np.arange(180,360,5)); f=lambda v: np.sign(v)*np.abs(v)**(2/2.4); y=.5*f(np.cos(u)); z=.45*f(np.sin(u))+.04*np.exp(-(y/.05)**2)*(np.sin(u)<-.5)
O['recommended_arm_section']['points']=np.r_[top,np.c_[y,z]].round(4).tolist()
R['setting']['company_basis']='species and sizes measured (printed; Hay 1903, Garassino 1994, Klug et al. 2021, Rowe et al. 2024), names as printed there, all from Hadjoula or Hakel; where and how they swim is chosen'
R['fins']['bending']['source']='vecchione1997 Fig. 4C, D (core ends at 0.47 and 0.49 of the fin length in two finned deep-sea octopuses); fin crusts of Keuppia 9 to 11 mm long (fossils_json)'
R['chromatophores']['whole_animal']['value']='about 7.5 million'
save(d)

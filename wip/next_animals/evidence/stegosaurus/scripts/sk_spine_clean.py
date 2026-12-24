"""Cleaned line of the vertebra bodies in the recommended pose (importable): CEN[name]=(x,z), TOP=[(name,x,z)], LEN along the curve, JOINTS."""
import json,numpy as np
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; W=E+'work_skel/'
sp=json.load(open(W+'posed_spine.json')); C={k:[v[0],v[2]] for k,v in sp['centre'].items()}
FIX=dict(CV7=2.058,CV8=1.975,D9=.664,D10=.553,D14=.176,S1=.103,S2=.030,S3=-.042,S4=-.115,CD2=-.256,CD3=-.324,CD4=-.391,CD8=-.648,CD9=-.718,CD12=-.947,CD13=-1.027,CD19=-1.467,CD20=-1.538,CD21=-1.608,CD22=-1.678,CD23=-1.749,CD26=-1.927,CD27=-1.974,CD28=-2.021)
good=[k for k in C if k not in FIX]; gx=np.array([C[k][0] for k in good]); gz=np.array([C[k][1] for k in good]); o=np.argsort(gx)
CEN={k:(round(FIX.get(k,C[k][0]),3),round(float(np.interp(FIX.get(k,C[k][0]),gx[o],gz[o])),3)) for k in C}
NAMES=list(CEN)
TOP=[]; seen=set()
for k,v in sp['top'].items():
    t=(round(v[0],3),round(v[2],3))
    if t not in seen: seen.add(t); TOP.append((k,)+t)
HEADJ=(2.483,1.239)
def path(a,b):
    P=np.array([CEN[k] for k in NAMES[NAMES.index(a):NAMES.index(b)+1]]); return float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
mid=lambda a,b:tuple(round((CEN[a][i]+CEN[b][i])/2,3) for i in(0,1))
J=[('neck 1, behind the 3rd neck vertebra','CV3','CV4'),('neck 2','CV5','CV6'),('neck 3','CV8','CV9'),('neck 4','CV11','CV12'),('neck base, between the last neck and first back vertebra','CV13','D1'),('back 1','D3','D4'),('back 2','D5','D6'),('back 3','D7','D8'),('back 4','D9','D10'),('back 5, in front of the hip block','D12','D13'),('tail root','CD1','CD2'),('tail 1','CD3','CD4'),('tail 2','CD5','CD6'),('tail 3','CD8','CD9'),('tail 4','CD11','CD12'),('tail 5','CD14','CD15'),('tail 6','CD17','CD18'),('tail 7','CD20','CD21'),('tail 8','CD24','CD25'),('tail 9','CD28','CD29'),('tail 10','CD32','CD33'),('tail 11, before the front spikes','CD35','CD36'),('tail 12, between the spike pairs','CD37','CD38'),('tail 13','CD41','CD42')]
JOINTS=[(n,'%s/%s'%(a,b))+mid(a,b) for n,a,b in J]
if __name__=='__main__':
    for k in NAMES: print(k,CEN[k],end='; ')
    print(); print(TOP); print([ (n,x,z) for n,_,x,z in JOINTS]); print('neck',path('C1','CV13'),'back',path('D1','D14'),'CV13-D1',path('CV13','D1'),'D14-S4',path('D14','S4'),'tail',path('CD1','CD46'),'S4-CD1',path('S4','CD1'))
    P=[CEN[k] for k in NAMES]
    a=np.array([CEN['D8'],CEN['CV13']]); print('slope of the front back D1-D5 %.0f deg; D8-D13 %.0f; neck CV13-CV10 %.0f; CV8-C1 %.0f; tail CD1-CD10 %.0f; CD14-CD30 %.0f; CD30-CD46 %.0f'%tuple(np.degrees(np.arctan2(CEN[a][1]-CEN[b][1],CEN[a][0]-CEN[b][0])) for a,b in(('D1','D5'),('D8','D13'),('CV10','CV13'),('C1','CV8'),('CD1','CD10'),('CD14','CD30'),('CD30','CD46'))))

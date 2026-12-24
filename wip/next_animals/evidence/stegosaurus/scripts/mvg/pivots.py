"""Pivot points of single and grouped joints of neck, trunk and tail in the standing pose; standing centre of mass from the published segments (own code)."""
import json
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
c=json.load(open(R+'work/spine_final.json'))['centre']; N=['C1','C2']+['CV%d'%i for i in range(3,14)]+['D%d'%i for i in range(1,15)]+['S1','S2','S3','S4']+['CD%d'%i for i in range(1,47)]
vn=lambda s:{'C1':'atlas','C2':'axis'}.get(s,s.replace('CV','C').replace('CD','Cd'))
J={}
for a,b in zip(N[:-1],N[1:]): J['%s/%s'%(vn(a),vn(b))]=[round((c[a][k]+c[b][k])/2,3) for k in(0,2)]
print(json.dumps(J))
def grp(js):                      # middle joint of a group (or the mean of the two middle ones)
    n=len(js); m=[js[n//2]] if n%2 else [js[n//2-1],js[n//2]]; return [round(sum(J[q][k] for q in m)/len(m),3) for k in(0,1)]
cd=lambda a,b:['Cd%d/Cd%d'%(k-1,k) for k in range(a,b+1)]
G={'neck base':['C13/D1','C12/C13','C11/C12','C10/C11'],'neck middle':['C9/C10','C8/C9','C7/C8','C6/C7'],'neck front':['C5/C6','C4/C5','C3/C4','axis/C3','atlas/axis'],
   'trunk front':['D%d/D%d'%(k,k+1) for k in range(1,7)],'trunk rear':['D%d/D%d'%(k,k+1) for k in range(7,14)],
   'tail 1':cd(2,6),'tail 2':cd(7,11),'tail 3':cd(12,16),'tail 4':cd(17,21),'tail 5':cd(22,27),'tail 6':cd(28,32),'tail 7':cd(33,35),'tail 8':cd(36,46)}
side={}
def deg(k):  # sideways limit of the joint in front of Cd k
    return 2.5 if k<=6 else 4 if k<=20 else 5 if k<=35 else 4
out={'joints':J,'groups':{}}
for g,js in G.items():
    p=grp(js); d=dict(joints='%s to %s'%(js[0],js[-1]),count=len(js),pivot_x=p[0],pivot_z=p[1]); 
    if g.startswith('tail'): ks=[int(j.split('Cd')[-1]) for j in js]; d.update(side_sum=sum(deg(k) for k in ks),up_sum=2*len(js),down_sum=2*len(js))
    out['groups'][g]=d; print(g,d)
print(sum(d.get('side_sum',0) for d in out['groups'].values()))
json.dump(out,open(R+'work/pivots.json','w'),indent=0)
# centre of mass, published segments (soft parts) + plates and spikes
m=dict(head=6.46,neck=49.2,torso=1010.7,tail=196.2,ua=45.8,fa=21.6,ha=13.4,th=179.4,sh=47.2,ft=8.6,ost=97.1); x=dict(head=2.757,neck=1.917,torso=.614,tail=-.895,ua=1.339,fa=1.309,ha=1.323,th=.017,sh=.021,ft=.012,ost=-.318); z=dict(head=-.185,neck=-.104,torso=-.079,tail=.111,ua=-.714,fa=-1.107,ha=-1.402,th=-.395,sh=-1.106,ft=-1.5,ost=.525)
M=sum(m.values()); print('mass',M,'com x',sum(m[k]*x[k] for k in m)/M,'com z',sum(m[k]*z[k] for k in m)/M)
# hind share standing with hands at 1.20 and feet at 0.0
for cx in(.38,.42,.46,.50): print(cx,'hind share',round(1-cx/1.20,3))

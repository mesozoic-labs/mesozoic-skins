"""Use skeleton.json the way a sculptor would and compare with the bone file."""
import json,numpy as np
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; d=json.load(open(E+'skeleton.json')); R=d['recommendation']; O=d['outlines']
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'].astype(float),z['f'],z['bone'],[str(q) for q in z['names']]; P=lambda k:v[np.unique(f[b==n.index(k)])]
print(len(n),'names',v.shape,f.shape)
bad=0
for q in R['plates']:
    o=np.array(O[q['outline']]['points'],float); W=np.array(q['base_middle_bone'])+o[:,:1]/1000*np.array(q['forward_unit'])+o[:,1:]/1000*np.array(q['up_unit'])
    nm=[k for k in n if k.startswith('plate_%02d'%q['number'])][0]; A=P(nm); e=np.r_[W.min(0)-A.min(0),W.max(0)-A.max(0)][[0,2,3,5]]*1000; h=W[W[:,2].argmax()]
    print('plate %2d %-24s outline against bone file, box error mm (x min, z min, x max, z max) %s; highest %s table %s; base z %.3f skin z %.3f'%(q['number'],nm,e.round().astype(int),h.round(3),q['highest_point'],q['base_middle_bone'][2],q['skin_middle'][2])); bad=max(bad,abs(e).max())
print('largest error',round(bad),'mm')
def ins(poly,p):
    x,y=p; c=False; j=len(poly)-1
    for i in range(len(poly)):
        if (poly[i][1]>y)!=(poly[j][1]>y) and x<(poly[j][0]-poly[i][0])*(y-poly[i][1])/(poly[j][1]-poly[i][1])+poly[i][0]: c=not c
        j=i
    return c
S={float(k.split('x')[1]):np.array(o['points'])/1000 for k,o in O.items() if k.startswith('section_skin_x')}; print(len(S),'sections'); xs=np.array(sorted(S))
for q in R['body_stations']:
    s=S[min(S,key=lambda x:abs(x-q['x']))]; assert abs(s[:,1].max()-q['top'])<.004 and abs(s[:,1].min()-q['bottom'])<.004 and abs(s[:,0].max()-q['half_width'])<.006,(q['x'],s.max(0),s.min(0),q)
out=[]
for q in R['spine_centres']+[dict(name=j['name'],x=j['position'][0],z=j['position'][2]) for j in R['joints'] if j['name'].startswith('spine') or j['name'] in('hip joint','shoulder joint')]:
    if xs[0]<q['x']<xs[-1]:
        s=S[min(S,key=lambda x:abs(x-q['x']))]
        if not ins(s,(0.,q['z'])) and not ins(s,(.001,q['z'])): out.append(q['name'])
print('centres outside the skin section:',out)
J={j['name']:np.array(j['position']) for j in R['joints']}; dd=lambda a,b:round(float(np.linalg.norm(J[a]-J[b])),3)
print('spacings',dd('hip joint','knee'),dd('knee','ankle'),dd('shoulder joint','elbow'),dd('elbow','wrist'),'; joints',len(J))
print('stations',len(R['body_stations'])+len(R['head_stations']))

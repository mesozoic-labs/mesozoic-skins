import json,numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
M=json.load(open(B+'work_check/model_measured.json')); P=np.array(M['profile']); r=json.load(open(B+'work_check/fixed.json'))['rec']
print('   x    evid top bot hw wz | model top bot hw wz | diff mm')
for q in r['body_stations']+[dict(x=h['x'],top=h['top'],bottom=h['bottom'],half_width=h['half_width'],widest_at_z=0) for h in r['head_stations']]:
    x=q['x']; g=[np.interp(x,P[:,0],P[:,k]) for k in(1,2,3,4)]
    print('%6.2f  %.3f %.3f %.3f %.3f | %.3f %.3f %.3f %.3f | top %+4.0f bottom %+4.0f half width %+4.0f'%(x,q['top'],q['bottom'],q['half_width'],q['widest_at_z'],*g,1000*(g[0]-q['top']),1000*(g[1]-q['bottom']),1000*(g[2]-q['half_width'])))
A=np.pi*P[:,3]*(P[:,1]-P[:,2])/2; print('model body volume (ellipses) %.3f m3'%np.trapezoid(A,P[:,0]))
E=json.load(open(B+'skeleton.json'))['comparison']; print(len(E),E[0].keys() if isinstance(E,list) else E.keys())
L=E if isinstance(E,list) else E.get('rows')
for q in L: print(' | '.join(str(v)[:70] for v in (q.values() if isinstance(q,dict) else q)))

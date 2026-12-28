import json,numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
h=json.load(open(B+'head.json')); O=h['outlines']
for k,v in O.items(): print(k,len(v['points']),np.round(np.min(v['points'],0)),np.round(np.max(v['points'],0)),'|',v.get('scale','')[:90])
P=np.array(O['top_Madsen_composite']['points'],float)
print(O['top_Madsen_composite'].get('note','')[:600]); print(O['top_Madsen_composite']['scale'])
L=P[:,0].max()-P[:,0].min()
def span(poly,x):
    p=np.vstack([poly,poly[:1]]); z=[]
    for (x0,z0),(x1,z1) in zip(p[:-1],p[1:]):
        if (x0-x)*(x1-x)<=0 and x0!=x1: z.append(z0+(z1-z0)*(x-x0)/(x1-x0))
    return (min(z),max(z)) if z else (np.nan,np.nan)
print('Madsen composite: distance behind tip as share of length -> half width / length')
for q in np.arange(.02,1.0,.05):
    a,b=span(P,P[:,0].max()-q*L); print('%.2f:%.3f'%(q,(b-a)/2/L),end='  ')
print()
for k in ('top_USNM4734_cheek_right','top_USNM4734_cheek_left','top_USNM4734_roof_right','top_USNM4734_roof_left'):
    print(k,[(round(a),round(b)) for a,b in O[k]['points']][::max(1,len(O[k]['points'])//22)])

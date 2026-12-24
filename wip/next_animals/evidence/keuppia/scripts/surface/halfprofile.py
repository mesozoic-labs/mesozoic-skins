import json, numpy as np
d=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/surface.json')); o=d['outlines']
for k in o:
    if k.startswith('sucker_'):
        p=np.array(o[k]['points'],float); print(k,'| n',len(p),'x',p[:,0].min().round(2),p[:,0].max().round(2),'y',p[:,1].min().round(2),p[:,1].max().round(2),'|',o[k]['scale'][:60],'|',o[k]['note'][:230])
print(o['sucker_attached_vulgaris_hollow']['points'])
print(o['sucker_relaxed_vulgaris_hollow']['points'][::3])

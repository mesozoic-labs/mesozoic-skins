import sys, json, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; N='/tmp/claude-0/s/175075497205/scratchpad/evidence/nanaimoteuthis/papers/'
d=load(); R=d['recommendation']; O=d['outlines']
# 1. seven fossil suckers as plain point lists
q=O.pop('fossil_suckers_LI2011',None)
if q:
    for k,v in q['points'].items():
        if isinstance(v,list): O['fossil_sucker_LI2011_%s'%k]={**{a:b for a,b in q.items() if a!='points'},'points':v}
        else: print('kept aside',k,v)
# 2. one unbroken line for each recommended sucker
for n,w in (('free','chosen'),('attached','estimated')):
    p=R['suckers']['profile_'+n]['points']; line=[[0.0,p['dish'][-1][1]+(.2 if n=='free' else .1)],[p['dish'][-1][0]*.98,p['dish'][-1][1]+(.2 if n=='free' else .1)]]+p['dish'][::-1]
    for part in ('rim','outside'):
        for a in p[part]:
            if line[-1]!=a: line.append(a)
    O['recommended_sucker_half_profile_'+n]={'source':'tramacere2013','figure':'after Fig. 2A and 4C','scale':'unit = rim diameter D','points':[[round(float(a),4),round(float(b),4)] for a,b in line],'status':w,'note':'spin round the axis r = 0. First number r = distance from the sucker axis, second z: 0 = rim plane, + into the arm. Order: floor of the hole, dish, rim, outside wall down to the arm skin. The hole is closed by a dark floor; the hidden cup is left out.'}
# 3. recommended arm section, unit = arm width
t=np.radians(np.arange(0,181,10)); top=np.c_[.5*np.cos(t),.5*np.sin(t)]
y=np.linspace(-.5,.5,41)[1:-1]; z=-.45*(1-np.abs(y/.5)**2.6)**(1/2.6)+.04*np.exp(-(y/.05)**2); bot=np.c_[y,z]
O['recommended_arm_section']={'source':'olson2025; west_wardill2025','figure':'after Fig. 1a (diagram) and Fig. 2A (section)','scale':'unit = arm width (table arm.width)','points':np.r_[top,bot].round(4).tolist(),'status':'chosen','note':'x = sideways, y = up, away from the suckers; skin included, suckers left out. Back half a circle, sucker side flatter (0.45 below the middle) with a valley 0.04 deep between the two rows. Height / width 0.95 without the valley.'}
R['arm']['section']['note']='height / width without suckers; outline recommended_arm_section; the fossil team uses the same 0.95'
R['arm']['section']['value']='nearly round: back half a circle, sucker side a little flatter, valley between the rows; height 0.95 x width'
# 4. sources that I have now read myself in the older pack's copies
s={x['id']:x for x in d['sources']}
s['nixon2011'].update(opened='full text',url_opened='copy in the Nanaimoteuthis pack; passage on colour organs (PDF page 15) read by me')
s['wozniak1991'].update(opened='full text',url_opened='copy in the Nanaimoteuthis pack; Table 1 (PDF page 3) read by me')
s['vecchione1997'].update(opened='full text',url_opened='copy in the Nanaimoteuthis pack; summary, p. 106-107 and Fig. 4C, D looked at by me',local_path=N+'vecchione_young_1997/paper.pdf')
m={x['id']:x for x in d['measurements']}
m['fin_thickness'].update(where='Fig. 4C, D (sections along the fin); numbers from evidence.json of that pack, id fin_thick_table',how='digitised by the Nanaimoteuthis team; I looked at the figure: blade thickest over the shell and the cartilage core, thinning evenly to the tip')
st={x['id']:x for x in d['statements']}
st['fin_look'].update(statement='Small fins are pale and see-through toward the edge. Bobtail squid Euprymna brenneri: "chromatophores absent from fins" except dots near the root on the upper side; cuttlefish Sepia papuensis: "fins are very narrow, thin and transparent". Finned deep-sea octopuses: the inner part has "a flat central core" of fin cartilage under "densely packed muscle", the outer part has "dorsal and ventral layers of muscle somewhat similar to a typical decapod fin". So the inner part is stiff and opaque, the outer part bends and lets light through, and a squid or cuttlefish fin is a fair model for it. No warts on any fin seen.',evidence='Sanchez et al. 2019 Fig. 4 and text; Roper & Hochberg 1988; Vecchione & Young 1997, summary and Fig. 4C, D')
st['skin_claim_yes']['evidence']='Nixon 2011: "Chromatophores are present in all coleoids but one, although those of Vampyroteuthis lack muscles"; ring muscles are present in squids, cuttlefishes and incirrate octopuses, so on both sides of Keuppia; the ink sac is preserved'
R['fins']['bending']=dict(value='inner 0.4 of the length stiff (cartilage and thick muscle), outer 0.6 bends in a wave',range=[0.3,0.5],basis='estimated',confidence='middle',source='vecchione1997 Fig. 4C, D (core ends at about 0.5 of the length); fin crusts of Keuppia 9 to 11 mm long (fossils_json)',note='opaque and dotted over the stiff part, clear beyond it')
for c in d['conflicts']:
    if c['topic']=='colour organs in every relative': c['one']='Treatise 17 (Nixon 2011): "present in all coleoids but one, although those of Vampyroteuthis lack muscles"; the exception is Cirrothauma murrayi'
if not any(c['topic']=='size of open colour organs' for c in d['conflicts']):
    d['conflicts'].append(dict(topic='size of open colour organs',one='Treatise 17: "from about 0.3 mm to 1.5 mm in diameter" for all living coleoids together (after Hanlon & Messenger 1996)',other='octopus: up to 0.30 mm (hadjisolomou2021, second-hand); 0.10 mm on a photographed O. conispadiceus',use='0.06 to 0.30 mm',why='the large ones belong to squids; octopus skin is much finer'))
save(d); print({k:len(v) for k,v in d.items()})

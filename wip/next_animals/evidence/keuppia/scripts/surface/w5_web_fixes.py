import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; P=K+'papers/'; F=K+'figures/surface/'
def m(id,what,v,u,spec,src,where,st,how,note=''): M(d,id,what,v,u,spec,src,where,st,how,note)
w=json.load(open(K+'work_surface/webedge.json'))['web']
cz='Callistoctopus xiaohongxu, male, mantle 63.2 mm (OUC-201812050304), preserved, seen from below'
m('call_web_depth','web edge, middle of each sector to the mouth: arms I-I, I-II, II-III, III-IV, IV-IV',[39.3,35.9,30.1,25.9,23.9],'mm',cz,'zheng2022','Fig. 2C, bar 10 mm = 90 px of the enlarged picture','measured','outline of the animal extracted and overlaid (figure saved); right and left averaged','0.62 / 0.57 / 0.48 / 0.41 / 0.38 x mantle length; deepest between the upper arms, shallowest between the lower ones; the paper prints 15.7 to 22.9 % of the longest arm for the deepest sector')
m('call_web_edge','web edge: width of the thickened darker border; how far the web runs up the arm side beyond the middle of the sector',[0.5,1.3],'mm; ratio',cz,'zheng2022','Fig. 2C','estimated','border is about 5 px of 9 px per mm; the edge leaves the arm side at about 1.25 to 1.35 x the distance of the middle','smooth hollow curve, no lappets, no points')
m('call_mantle_opening','mantle opening seen from below: width / mantle length',0.53,'ratio',cz,'zheng2022','Fig. 2C, 305 px at 9 px per mm = 33.9 mm','measured','measured by me on the scale-barred figure','lip even and rounded, about 1 mm thick, curving toward the mantle end in the middle')
names={'88':'web_edge_arms_I_I','53':'web_edge_arms_I_II','6':'web_edge_arms_II_III','-35':'web_edge_arms_III_IV'}
for k,n in names.items():
    r=w[k]; d['outlines'][n+'_callistoctopus']=dict(source='zheng2022',figure='Fig. 2C',scale='bar 10 mm',points=r['points'],status='measured',note='mm, animal with mantle 63.2 mm; origin = mouth; first number = distance from the mouth along the middle of the sector, second = sideways. Runs from one arm side over the web edge to the next arm side. Multiply by 1.74 for a mantle of 110 mm.')
FIG(d,F+'web_edge_callistoctopus_zheng2022_fig2C_traced.png','underside of a smooth-skinned octopus with the web edges traced','web shape, sucker rows at the mouth, mantle opening')
# corrections of my own slips
r=[x for x in d['measurements'] if x['id']=='set_shrimp'][0]; r['value']={('Homarus hakelensis (lobster)' if k.startswith('Notahomarus') else k):v for k,v in r['value'].items()}
r=[x for x in d['measurements'] if x['id']=='set_temp'][0]; r['specimen']='Kefar Shaul Formation, Judea, about 270 km south of Hadjoula'
r=[x for x in d['measurements'] if x['id']=='seg_shrink'][0]; r['specimen']='two arms of Octopus bimaculoides'
S(d,'fin_look','fins of living swimmers','Small fins are pale and see-through toward the edge. Bobtail squid Euprymna brenneri: "chromatophores absent from fins" except dots near the root on the upper side; cuttlefish Sepia papuensis: "fins are very narrow, thin and transparent"; finned deep-sea octopuses: white solid core inside, glowing rim. No warts on any fin seen.','Sanchez et al. 2019 Fig. 4 and text; Roper & Hochberg 1988; Nanaimoteuthis pack','sanchez2019; roper_hochberg1988; vecchione1997','measured')
S(d,'mouth_look','mouth','Closed mouth: a small dark dimple where the eight arms meet, the first suckers begin right beside it; no beak is seen. The beak of an open-water octopus is glossy black-brown at the cutting edge, fading through amber to clear at the hidden plates.','Zheng et al. 2022 Fig. 2C; Jimenez-Badillo et al. 2021 Fig. 4','zheng2022; jimenez2021','measured')
m('beak_tremo','beak size: upper beak height, hood length; lower beak length / mantle length',[0.132,0.081,0.104],'ratio','Tremoctopus violaceus, mantle 135 mm','jimenez2021','Table 1 (17.8, 11.0, 14.0 mm)','measured','printed table, divided by 135','at 110 mm mantle: 14.5 mm high, hidden inside the mouth mass (16 x 11 mm in the holotype sketch)')
save(d); print({k:len(v) for k,v in d.items()})

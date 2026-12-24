"""Outlines of fossils.json."""
import json
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
g=json.load(open(K+'work_fossils/geo.json')); G,O=g['G'],g['O']; h=json.load(open(K+'work_fossils/geo2.json')); H,Q=h['H'],h['Q']; T=json.load(open(K+'work_fossils/holo/arm_table.json')); W=json.load(open(K+'work_fossils/pal/pal_woodward.json'))
OUT={}
fr='mm; origin = mouth, x toward the arms, y to the animal\'s left, seen from the back; flattened as on the slab'
sc_h='0.1388 mm per pixel (animal 112.3 x 62.9 mm)'
def o(n,src,fig,scale,pts,status,note='',**k):
    OUT[n]=dict(source=src,figure=fig,scale=scale,points=[[round(float(a),2) for a in p] for p in pts],status=status,axes=k.pop('axes',fr),note=note,**k)
dr='fig. 2B of fuchs2009 (labelled drawing) laid over fig. 31,2a of fuchs2020 (photograph) by a smooth warp; checked by eye on overlay_holotype_keuppia_levante_outline_on_photo.png'
o('holotype_body',' + '.join(['fuchs2009','fuchs2020']),dr,sc_h,O['body'],'measured','closed: head sides, mantle, rear end. In front of x = -57 the authors drew the edge dashed: less sure there',closed=True)
o('holotype_body_left_edge','fuchs2009 + fuchs2020',dr,sc_h,O['body_left_edge'],'measured','rear end to head',closed=False)
o('holotype_body_right_edge','fuchs2009 + fuchs2020',dr,sc_h,O['body_right_edge'],'measured','rear end to head',closed=False)
for n,t in (('eye_left','eye capsule, animal\'s left'),('eye_right','eye capsule, animal\'s right'),('buccal_mass','mouth muscle with the beak inside'),('leaked_ink','spilt ink'),('ink_duct','duct of the ink sac'),('ink_sac','ink sac'),('gill_left','gill trace'),('gill_right','gill trace'),('longmuscle_left','labelled "longitudinal muscle (adductor?)"'),('longmuscle_right','labelled "longitudinal muscle (adductor?)"'),('muscle_left','labelled "preserved musculature (nuchal muscle?)"'),('muscle_right','labelled "preserved musculature (nuchal muscle?)", with the patch "dorsal mantle"')):
    o('holotype_'+n,'fuchs2009 + fuchs2020',dr,sc_h,O[n],'measured',t,closed=True)
cl='fig. 31,2b of fuchs2020 = fig. 13c of donovan_fuchs2016, checked on overlay_holotype_keuppia_levante_shell_and_crusts.png'; cs='0.014777 mm per pixel of the 600 dpi crop (pair 36.9 mm wide on the overview)'
o('holotype_blade_left','fuchs2020',cl,cs,O['blade_left'],'measured','shell remnant, whole outline with the crusted part',closed=True)
o('holotype_blade_right','fuchs2020',cl,cs,O['blade_right'],'measured','shell remnant, whole outline with the crusted part',closed=True)
o('holotype_crust_left','fuchs2020',cl,cs,O['crust_left'],'measured','radially striated crust read as basal fin cartilage; it covers the front outer part of the blade',closed=True)
o('holotype_crust_right','fuchs2020',cl,cs,O['crust_right'],'measured','as on the left',closed=True)
o('holotype_crust_left_free_edge','fuchs2020',cl,cs,O['crust_left_free_edge'],'measured','the edge of the crust on the blade',closed=False)
o('holotype_crust_right_free_edge','fuchs2020',cl,cs,O['crust_right_free_edge'],'measured','the edge of the crust on the blade',closed=False)
for n in ('III_left','II_left','IV_left','IV_right','I_left','I_right','II_right','III_right'):
    a=T[n]; o('holotype_arm_'+n+'_centreline','fuchs2009 + fuchs2020',dr,sc_h,a['centre'],'measured',f'middle line of the arm from its base to the end of the trace; flattened width {a["width"]} mm at {a["stations"]} mm from the mouth',closed=False)
for n,p in T['suckers'].items(): o('holotype_suckers_'+n,'fuchs2009 + fuchs2020','suckers drawn in fig. 2B',sc_h,p['xy'],'measured','centres of the suckers of one column (L = column on the animal\'s left side of the arm, R = right)',closed=False)
pf='fig. 12.4 and 12.5 of fuchs2016_vestige, checked on overlay_keuppia_hyperbolaris_CRE045_blades_and_crust_discs.png'; pax='mm; x forward from the rear end of the mantle, y to the animal\'s left, seen from the back; flattened'; ps='print taken as x0.8 (0.0735 mm per pixel); if the printed x1.3 were right, multiply by 0.615'
for n in ('mantle','ink_sac','blade_left','blade_right','disc_left','disc_right'): o('K_hyperbolaris_'+n,'fuchs2016_vestige',pf,ps,Q['keuppia_hyperbolaris_'+n],'measured','holotype MNHNL CRE045'+('; radially striated disc in front of the blade, read as fin cartilage' if 'disc' in n else ''),axes=pax,closed=True)
wa='mm; origin = mouth, x toward the arms, y to the left of the picture when the arms point up (the animal\'s left if its back is seen; which side is seen is not stated); flattened'
for n,p in [(a,b) for a,b in W.items() if a!='outline']:
    if isinstance(p,list) and p and isinstance(p[0],list) and len(p[0])==2: o('Palaeoctopus_'+n,'woodward1896','Plate VI, checked on overlay_palaeoctopus_body_fins_woodward1896.png','plate printed natural size, set by the 64 mm over the fins in the text',p,'measured','holotype NHMUK C32324'+('; fin, open at the root' if 'fin' in n else ''),axes=wa,closed='fin' not in n)
o('Proteroctopus_fin','fuchs2020','fig. 13,2, checked on overlay_proteroctopus_MNHN03801_fin.png','bar 10 mm = 101 px',Q['proteroctopus_fin'],'measured','the single visible fin of the holotype MNHN 03801, open at the root',axes='mm; x forward from the rear end of the mantle toward the arm base, y across; which side of the animal is not settled',closed=False)
rx='mm; origin = mouth, x toward the arms, y to the animal\'s left, z to the back; living body'
st=G['stations']
o('recommended_body_top_view','own_calc','recommended_body_top_and_side.png','see recommendation.body_stations',[[s[0],s[2]] for s in st]+[[s[0],-s[2]] for s in st[::-1][:-1]],'estimated','half widths of the living body on both sides',axes=rx,closed=True)
o('recommended_body_side_view','own_calc','recommended_body_top_and_side.png','see recommendation.body_stations',[[s[0],s[3]] for s in st]+[[s[0],-s[3]] for s in st[::-1][:-1]],'estimated','points are [x, z]',axes=rx,closed=True)
o('recommended_fin_left_top_view','own_calc','recommended_body_top_and_side.png','mean of both fins of Palaeoctopus x 1.5',Q['recommended_fin_left_top_view'],'chosen','starts at the rear end of the root, goes round the tip, ends at the front end of the root; mirror y for the right fin',axes=rx,closed=False)
json.dump(OUT,open(K+'work_fossils/outl.json','w'))
if __name__=='__main__':
    print(len(OUT)); [print(k,len(v['points']),v['status']) for k,v in OUT.items()]

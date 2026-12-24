"""w9: strict labels, clean source ids, new records, sucker table of the fossil team, corrected recommendations and conflicts"""
import sys, json, re; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; R=d['recommendation']; P=K+'papers/'
ms={m['id']:m for m in d['measurements']}; st={s['id']:s for s in d['statements']}
def v(value,rng,basis,conf,source,note=''):
    assert basis in ('measured','estimated','chosen') and conf in ('high','middle','low')
    r=dict(value=value,range=rng,basis=basis,confidence=conf,source=source)
    if note: r['note']=note
    return r
# ---- 1. labels: a share read on a picture without a (reliable) scale, or a ratio computed by me = "estimated"
noscale='share read on a picture without a scale bar, therefore "estimated"'
for i in ('suck_face_dish','suck_face_hole','suck_face_rim','suck_rim_folds','ocon_ratio','eye_opening_A','eye_opening_B'):
    ms[i]['status']='estimated'
    if noscale not in ms[i]['how']: ms[i]['how']+='; '+noscale
for i in ('suckA_height','suckA_hole','suckA_funnel_depth','suckA_contact','suckA_waist','suckA_boss'):
    ms[i]['status']='estimated'; ms[i]['how']='measured by me on the MR picture (hand-traced line, overlay checked); its scale bar cannot be right, so only shares of the rim width are given'
for i in ('tet_sucker_ratio','tet_sucker_arm','tet_arm_width','eye_tremo','funnel_tremo','beak_tremo','seg_shrink','suck_attach_change','musp_muscle','musp_skin'):
    ms[i]['status']='estimated'
    if 'computed' not in ms[i]['how']: ms[i]['how']+='; computed by me from the printed numbers'
for i in ('bim_colour','tremo_colour','eye_colour','ocon_colour','call_colour'):
    ms[i]['status']='estimated'
    if 'light not calibrated' not in ms[i]['how']: ms[i]['how']+='; lamp and camera unknown, light not calibrated'
# ---- 2. sources: ids only
ref={'fossil_scale_check':'donovan_fuchs2016; fuchs2021','preserved_1':'fuchs2021; donovan_fuchs2016','preserved_4':'donovan_fuchs2016; fuchs2020','preserved_7':'donovan_fuchs2016; kear1995; maksoud2025','skin_claim_yes':'nixon2011; fuchs2020'}
for i,s in ref.items(): (ms.get(i) or st.get(i))['source']=s
d['outlines']['fossil_suckers_LI2011']['source']='fuchs2021'
# ---- 3. new sources
SRC(d,'kier1989','Kier W. M. 1989. The fin musculature of cuttlefish and squid (Mollusca, Cephalopoda): morphology and mechanics. J Zool Lond 217: 23-38','','file found in the folder (downloaded by the movement team)','full text',P+'kier1989/paper.pdf','journal copyright, private use')
SRC(d,'nakayama2026','Nakayama A. et al. 2026. Transmission through muscle tissue shapes polarization signals during cuttlefish courtship. PNAS 123(6): e2517167123','10.1073/pnas.2517167123','PMC12890899 (official open-data copy)','full text',P+'nakayama2026/full.txt','CC BY-NC-ND')
SRC(d,'chromas2025','Ukrow J., Renard M. D. M., Moghimi M., Laurent G. 2025. A computational pipeline to track chromatophores and analyze their dynamics. eLife 14: RP106509','10.7554/eLife.106509','PMC12303566 (official open-data copy)','full text',P+'chromas2025/full.txt','CC BY')
SRC(d,'commbiol2026','Wang et al. 2026. Dynamic climate and ecological expansion drive body morphology evolution in fossil and extant neocoleoid cephalopods. Commun Biol 9: 1424','10.1038/s42003-026-11173-0','Europe PMC full text','full text',P+'commbiol2026/full.txt','CC BY-NC-ND')
SRC(d,'fuchs2009_text','Fuchs D., Bracchi G., Weis R. 2009. New octopods (Cephalopoda: Coleoidea) from the Late Cretaceous (Upper Cenomanian) of Hakel and Hadjoula, Lebanon. Palaeontology 52(1): 65-81; its TEXT, known only second-hand (a passage read by the fossil team in the index of a web search; the project\'s own notes)','10.1111/j.1475-4983.2008.00828.x','','not opened','','journal copyright')
SRC(d,'fossil_part','fossils.json, the other half of this evidence pack (fossils and proportions of Keuppia); used here in its working state work_fossils/geo.json and geo2.json of 24 December 2026','','','full text',K+'work_fossils/geo.json','own work')
# ---- 4. new measurements
M(d,'pub_sucker_5mm','sucker diameter at the arm base as published, and the wording on the rows',{'mm':5,'wording':'decreasing toward the tip; "two parallel rows (i.e. they do not seem to alternate)"'},'mm','K. levante holotype MSNM i26320a, Hadjoula','fuchs2009_text','text and fig. 3B (a ventrolateral arm under ultraviolet light)','estimated','second-hand: read by the fossil team in the index of a web search, and quoted in the project\'s README ("about 5 mm at the base. Figure 3B shows the two rows aligned"); the paper itself was not opened','the sketch of the same paper gives 2.8 x 3.3 mm at 48 mm from the mouth')
f=json.load(open(K+'work_surface/kierfin.json'))
M(d,'fin_sepia','fin of a muscular swimmer in section: muscle from the upper to the lower sheet; skin outside it that is still in the picture, above and below',{'muscle mm, Plate IIa':f['a_muscle_mm'],'muscle mm, Plate IIb':f['b_muscle_mm'],'skin above, at least mm':f['b_skin_seen_above'],'skin below, at least mm':f['b_skin_seen_below']},'mm','Sepia officinalis (cuttlefish), size of the animal and place in the fin not given','kier1989','Plate IIa and b, bars 1 mm = 208 and 225 px','measured','measured by me on the scale-barred figure (marks drawn and checked)','whole fin therefore about 3.6 to 4.2 mm thick; the text says fins are "thickest at their base ... and taper toward their edges" and ten times as long as wide. A muscular fin is a thick, fleshy blade, not a membrane.')
M(d,'skin_layers','depth of the layers of octopus skin: outer skin thickness; colour organs below the surface; reflecting cells below the surface',{'outer skin mm':[0.010,0.020],'colour organs mm':[0.025,0.045],'reflecting cells mm':[0.040,0.060]},'mm','Octopus vulgaris, small dorsal papilla','allen2014','Fig. 2E and F, bars 100 um','measured','read by me on the scale-barred section, error about 0.005 mm','everything that makes colour lies in the outer 0.06 mm; below it comes loose clear tissue and then white muscle')
M(d,'skin_area','skin area of an octopus: S = 1001 x mass^0.77 (mm2, g)',{'at 190 g':56900},'mm2','Octopus rubescens (living)','sonner2024','Methods, formula','estimated','printed formula, evaluated by me for 190 g (body 142 ml and eight arms of 5.5 ml in the fossil team\'s model)','with 230 colour organs per mm2 = about 13 million: paint them, never model them')
M(d,'set_density','fossils per square metre of bed at Hakel',{'Eurypholis (fish)':15,'Armigatus (small fish)':15,'Pseudastacus (small lobster)':10,'small crabs, richest layer':100},'per m2','Hakel section, beds 11 to 26','maksoud2025','description of the beds','measured','printed field estimates','fishes and crustaceans were plentiful: small animals in the water round Keuppia are honest')
# ---- 5. statements
st=lambda i: next(s for s in d['statements'] if s['id']==i)
st('preserved_1').update(statement='Suckers of the second specimen, LI2011, are preserved as pale round discs beside the muscle strip of the arm and stand in a zigzag (alternating) in two rows.')
S(d,'preserved_9','rows of suckers in the holotype','The authors of the species describe the holotype\'s suckers as "two parallel rows (i.e. they do not seem to alternate)", about 5 mm wide at the arm base and smaller toward the tip. Their sketch shows nearly paired rings.','text seen second-hand only; sketch fig. 2B measured by me (shift 0.08 to 0.21 of the spacing)','fuchs2009_text; fuchs2009_fig2','estimated')
st('preserved_7').update(statement='Muscular. Arms, mantle and suckers of these octopods are preserved as muscle turned into calcium phosphate, with cross striation in the mantle; experiments lose muscle structure within about 1.5 days, so there was firm muscle that turned to mineral fast. In the table of Kear et al. every jelly-bodied octopod family is "Oceanic" and the only "Shelf" family (Octopodidae) is muscular; the Lebanese beds lay on the shelf, in less than about 100 m.')
ms['kear_families']['note']='the table lists all six jelly-bodied families as "Oceanic"; the only "Shelf" family is the muscular Octopodidae; muscular open-water octopuses (Tremoctopus, Ocythoe, Argonauta) exist and are heavier than water'
S(d,'flesh_clear','how clear the flesh is','The arms of a cuttlefish are "composed largely of transparent muscle": light reflected on one side passes through the arm to the other side. Fresh octopus and squid muscle is likewise glassy and turns opaque white only after death.','PNAS 2026, text on arms of Doratosepion andreanum; decay table of Kear et al. ("muscle turns opaque white" after one day)','nakayama2026; kear1995','measured')
S(d,'sucker_sheen','sheen on suckers','In a living white-spotted octopus the white spots and "the circumference of the suckers are visible as a vivid bluish-green iridescence" under a lamp at night. A faint blue-green glint on the sucker rims is therefore possible, not proven.','species account','roper_hochberg1988','measured')
S(d,'dots_growth','colour organs and body size','While a cuttlefish grows, new colour organs are "continuously added between older ones and change color as they age". In Octopus vulgaris the young skin of an arm tip carries 1400 to 1750 small closed dots per mm2, grown skin about 230 per mm2. So a larger octopus has more dots, not dots enlarged in step with the body.','eLife 2025 after Reiter et al. 2018; my count on Imperadore et al. 2022; Packard & Sanders 1971 second-hand','chromas2025; imperadore2022; hadjisolomou2021','estimated')
save(d); print({k:len(x) for k,x in d.items()})

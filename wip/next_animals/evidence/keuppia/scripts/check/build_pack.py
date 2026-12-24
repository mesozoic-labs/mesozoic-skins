"""Builds evidence.json from the three researchers' files, the checker's verdicts (pack_verdicts.py), the corrected tables (work_check/recon.json) and the mujoco numbers (work_check/model.json)."""
import json, os, sys, copy, numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; sys.path.insert(0,P+'scripts/check')
from pack_verdicts import SRC, V, C, K, N
load=lambda f: json.load(open(P+f))
F,S,M,R,MOD,GP=load('fossils.json'),load('surface.json'),load('movement.json'),load('work_check/recon.json'),load('work_check/model.json'),load('work_check/ground_poses.json')
PARTS=(('fossils',F),('surface',S),('movement',M))
ALIAS={'fuchs2020_treatise138':'fuchs2020','fuchs2009_fig2':'fuchs2009','fuchs2009_text':'fuchs2009','fuchs2021_f1i':'fuchs2021','vecchione1997':'vecchione_young1997','kier2016b':'kier2016','surface_part':'this_pack','fossil_part':'this_pack','fossils_json':'this_pack','fossils.json (companion part)':'this_pack','this file':'this_pack','own_calc':'this_pack','geometry':'this_pack'}
import re
WHOLE={'geometry','this file','own_calc'}  # replaced only when they are the whole entry or stand between separators
def al(s):
    if not isinstance(s,str): return s
    if s.strip() in ALIAS: return ALIAS[s.strip()]
    for a in sorted(ALIAS,key=len,reverse=True):
        if a in WHOLE: s=re.sub(r'(^|; |, )'+re.escape(a)+r'(?=$|;|,)',lambda m:m.group(1)+ALIAS[a],s) if a!='geometry' else s
        else: s=re.sub(r'(?<![\w])'+re.escape(a)+r'(?![\w])',ALIAS[a],s)
    return s
r2=lambda a,n=2: np.round(np.array(a,float),n).tolist()
E={}
# ================================================================= about
E['about']=dict(animal='Keuppia levante Fuchs, Bracchi & Weis, 2009; Late Cretaceous (late Cenomanian, about 95 million years), Hadjoula and Hakel, Lebanon',
 what='merged and checked evidence for a life-size photographic model: three researchers (fossils, surface, movement), then one checker who opened the sources again',
 frame='millimetres. Origin = mouth (front of the mouth mass, centre of the arm crown). x toward the arms, y to the animal\'s left, z to the back. The rear end of the mantle is at x = -128. The animal swims toward -x. (The Nanaimoteuthis pack uses the opposite x.)',
 labels=dict(measured='a paper, its data file or a photograph was opened and gives this number, or it was measured on a picture with a scale',estimated='scaled from another animal, read off a drawing without a scale, computed from measured numbers, or known only second-hand (then second_hand is true)',chosen='no evidence settles it; a defensible range and a recommendation are given'),
 check=dict(confirmed='the checker opened the source again and found the number, or repeated the calculation',corrected='the number, its scale, its label or its wording was wrong; "before_check" keeps the old value',**{'not checkable':'the source could not be opened, or only its abstract'}),
 living_animals='a number measured on a living octopus stays "measured" for that animal in "measurements"; as soon as it is used for Keuppia (in "recommendation") it is only "estimated"',
 words=dict(ML='mantle length: rear end of the mantle to the middle between the eyes (112 mm)',flattened='as the body lies on the slab',living='worked back to a round body',D='rim diameter of a sucker',left_and_right='the animal\'s own'),
 arm_numbers='I next to the back, II, III, IV next to the belly, left and right each. Web sectors: A between the two arms I, B between I and II, C between II and III, D between III and IV, E between the two arms IV',
 holotype_scale='0.1388 mm per pixel on the 600 dpi crop of Treatise 138 fig. 31,2a. The uncropped photograph in the same PDF shows a millimetre ruler beside the fossil; it gives all lengths 2 to 3 % smaller (110.3 instead of 112.3 mm from the rear end to the eyes). The larger scale is kept because it fits the published 112 x 63 mm; every length of the holotype therefore carries +-3 %.',
 made_with='scripts/check/build_pack.py')
# ================================================================= measurements
PART={'fossils':'fossils and proportions','surface':'skin, suckers, eyes, colour, setting','movement':'movement'}
E['measurements']=[]
for name,d in PARTS:
    for m in d['measurements']:
        m=copy.deepcopy(m); v=V.get(m['id']) or SRC[m['source']]; ch=v[2] if len(v)>2 else {}
        if ch: m['before_check']={k:m.get(k) for k in ch}; m.update(ch)
        if m['id']=='mass_keuppia': m['note']='low end: a slim living Callistoctopus scaled to this length (95 g); high end: body as wide as the flattened fossil (vol_upper)'
        if m['id']=='water_in_mantle': m['note']='the first version of the fossil part had 24 cm3, less than one jet needs'
        m['source']=al(m['source']); m['part']=PART[name]; m['check']=v[0]; m['check_note']=v[1]; E['measurements'].append(m)
H='K. levante holotype MSNM i26320a (Hadjoula)'
add=lambda **k: E['measurements'].append(dict(k,part='added by the checker',check=C,check_note=k.pop('cn','measured by the checker')))
add(id='chk_holotype_by_ruler',what='holotype by the millimetre ruler beside it: rear end to the eyes, rear end to the mouth, greatest width, arms III L, II L, IV L, I L from the mouth',value=[110.3,125.3,61.0,175.2,181.8,183.4,189.3],unit='mm',specimen=H,source='fuchs2020',where='uncropped photograph of fig. 31,2a inside the PDF',status='measured',how='ruler marks counted; arms follow the authors\' drawing',note='2 to 3 % below the scale used for the outlines')
add(id='chk_cup_arcs',what='cup-like arcs on the arms of the photograph, 41 to 87 mm from the mouth: mean width',value=4.2,unit='mm',specimen=H,source='fuchs2020',where='fig. 31,2a',status='estimated',how='arcs read by eye on the enlarged photograph',note='larger than the circles of the drawing (2.8 x 3.3 mm at 48 mm)')
add(id='oct_swim_breadth_ratio',what='breadth of a freely swimming octopus over its length from the eye to the mantle end, at four moments: full, squeezed, full, full',value=[0.59,0.46,0.57,0.54],unit='ratio',specimen='wild Octopus vulgaris, about 100 to 150 g',source='amodio2021',where='supplementary film, 7.43, 8.07, 8.33 and 8.97 s',status='estimated',how='read on enlarged pictures with a pixel grid; seen from the side and a little above',note='at ML 112 mm: 60 to 66 mm full, 51 mm squeezed. The recommended 50 mm (0.45) is therefore the slender end')
add(id='chk_palaeoctopus_ruler',what='Palaeoctopus holotype by the centimetre ruler beside it: rear end to mouth, breadth of the body stain',value=[61,[38,43]],unit='mm',specimen='Palaeoctopus newboldi, holotype NHMUK C32324',source='fuchs2020',where='uncropped photograph of fig. 31,1a',status='measured',how='65.3 pixels per cm',note='the numbers of 1896 hold; the printed bar of fig. 31,1a is about 10 % too long')
add(id='chk_jet_balance',what='independent force balance of the recommended mean jet: mean speed, mantle lengths per jet, lowest and highest speed over the mean, heave',value=[0.127,1.53,0.83,1.12,[-0.8,1.0]],unit='m/s, -, ratio, ratio, mm',specimen='Keuppia levante, 170 g, drag coefficient 0.8',source='this_pack',where='scripts/check/jet_balance.py',status='estimated',how='squeeze and funnel opening from the jet table; thrust = density x flow^2 / area',note='agrees with force_check, speed_swing_check and heave_check; peak thrust 41 mN here, 54 mN there (depends on how the curve is smoothed)')
# ================================================================= outlines
E['outlines']={}
sc=0.8723; X=lambda p:[round(-125.3+(p[0]+125.26)*sc,2),round(1.5+(p[1]-1.68)*sc,2)]
for name,d in PARTS:
    for k,o in d['outlines'].items():
        o=copy.deepcopy(o); o['source']=al(o['source']); key=k
        if k in E['outlines']: key=k+'_'+name
        chk_,note=C,'overlay looked at: the line lies on the edge'
        if k.startswith(('holotype_blade','holotype_crust')): o['points']=[X(p) for p in o['points']]; o['scale']='0.01289 mm per pixel on the 900 dpi crop (ruler in the picture)'; chk_,note=K,'scale of the close-up was 14.6 % too large; all points x 0.8723 round the rear tips'
        elif k.startswith('K_hyperbolaris'): o['points']=[r2([p[0]*0.606,p[1]*0.606]) for p in o['points']]; o['scale']='ruler in the picture, 15.9 px per mm of the uncropped photograph'; chk_,note=K,'magnification was wrong; all points x 0.606'
        elif k=='holotype_body' or k.startswith('holotype_body'): note='overlay looked at: 1 to 1.5 mm outside the visible edge on the animal\'s left, 1.7 mm behind the visible rear edge, elsewhere on it'
        elif k.startswith('holotype_arm') or 'sucker' in k and k.startswith('holotype') or k.startswith(('holotype_eye','holotype_buccal')): note='overlay looked at; the line is the authors\' drawing laid over the photograph'
        elif k.startswith('recommended'): note='own proposal of the pack; looked at and measured again'
        elif k.startswith('jet_side'): note='overlay looked at; the source is a drawing without a scale bar'
        o['check']=chk_; o['check_note']=note; o['part']=PART[name]; E['outlines'][key]=o
# ================================================================= statements
E['statements']=[]
ABS={('movement',i) for i in (13,14,15,21,31,32,34)}
for name,d in PARTS:
    for i,s in enumerate(d['statements']):
        s=copy.deepcopy(s); s['source']=al(s.get('source')); s['part']=PART[name]; s['check']=C; s['check_note']='text read again; quoted words found in the local copy' if '"' in s['statement']+str(s.get('evidence')) else 'followed in the source'
        if (name,i) in ABS: s['check']=N; s['check_note']='only the abstract of the source could be read'
        if (name,i)==('movement',10): s['check_note']='the first half stands in huffard2006; the second only in the abstract of wells1987'
        old=s['statement']
        if (name,i)==('fossils',2): s['statement']='On each shell blade of the holotype sits a crust with rays, 7.5 to 9.6 mm long; in K. hyperbolaris a radially striated disc of about 8.8 x 6.5 mm lies in front of each blade. The authors read them as the cartilage at the base of a fin. NO outline of a fin is preserved in any Keuppia'
        if (name,i)==('fossils',13): s['statement']='Two blades 16 to 17 mm long that together span 32 mm stiffen the back of the last 15 mm of the body. In life they were a little curved with the skin at most; the rear end of the back should be smooth and a little flatter there, without wrinkles crossing it'
        if (name,i)==('movement',20): s['statement']='Keuppia had an ink sac, long arms (more than one mantle length) with two rows of suckers and no cirri. Crusts that the authors read as fin cartilage are preserved; the fins themselves are an assumption, no fin outline was ever seen'
        if (name,i)==('surface',18): s['check']=N; s['check_note']='the quoted sentence is second-hand; the sketch was seen and shows nearly paired rows'
        if (name,i)==('fossils',0): s['check_note']='captions read again; the sizes of MSNM i26742 and of the two small ones stay second-hand'
        if s['statement']!=old: s['before_check']=old; s['check']=K; s['check_note']='sizes follow the corrected scales' if name=='fossils' else 'the source lists fin cartilage; "had small fins" was more than it says'
        E['statements'].append(s)
E['statements'].append(dict(topic='breadth of the living animal',statement='Every swimming octopus and every living species with numbers is at least as broad for its length as the recommended Keuppia (0.45 of the mantle length): Callistoctopus 0.46, a swimming Octopus vulgaris 0.46 squeezed to 0.59 full, Octopus insularis 0.58, the Octopus tetricus group 0.68. Widths of 50 to 58 mm are equally defensible',evidence='oct_swim_breadth_ratio, living_octopuses',source='amodio2021; zheng2022; gonzalez2018; amor2014',status='estimated',part='added by the checker',check=C,check_note='worked out by the checker'))
# ================================================================= specimens, living octopuses
E['specimens']=copy.deepcopy(F['specimens'])
for s in E['specimens']:
    s['check']=C if 'photograph' in str(s.get('seen_by_me')) or 'plate' in str(s.get('seen_by_me')) else N; s['seen_by_the_pack']=s.pop('seen_by_me')
    if s['id']=='MNHNL CRE045': s['size_mm']={'mantle_flattened':[68.9,37.2],'ink_sac':[25.0,9.2],'blade_to_disc_centre':[9.3,10.6],'disc':[8.8,7.0]}; s['note']='measured with the ruler in the photograph (corrected: the first version used a wrong magnification)'; s['check']=K
    if s['id']=='MSNM i26320a+b': s['note']='number second-hand; printed "MSNM i2632" in Treatise 138 (cut off). i26323 is the holotype of Styletoctopus, not of Keuppia'
    if s['id']=='MNHN B18834': s['size_mm']={'span_of_the_pair':37}
E['living_octopuses']=copy.deepcopy(F['living_octopuses'])
# ================================================================= conflicts
E['conflicts']=[]
CF={('fossils',1):(K,'the two bars do not contradict each other',dict(topic='size of the holotype against its printed bars',one='published mantle 112 x 63 mm',other='ruler beside the fossil: 110.3 x 61 mm; printed bar of fig. 31,2a: 105.4 x 59.0 mm',use='112 x 63 mm, +-3 %',why='published size and ruler agree within 3 %; the printed bar of the overview is 4 to 5.5 % too long. The bar of the close-up (31,2b) is right and gives the shell pair a width of 31 to 32 mm')),
 ('fossils',10):(K,'the idea of swapped captions is withdrawn',dict(topic='magnifications in Treatise 83 fig. 12',one='K. hyperbolaris x1.3 (as printed)',other='x0.8 (swapped captions, first version of this pack)',use='x1.3, that is the ruler in the photograph',why='the ruler gives a mantle of 68.9 x 37.2 mm. Open point: the second-hand published blade length of 18 mm does not fit (14 to 15 mm to the front of the discs), the second-hand 9 mm of the crust does (8.8)')),
 ('fossils',7):(K,'new sucker table',dict(topic='largest sucker',one='5 mm at the arm base, decreasing outward (published, second-hand)',other='drawn circles 2.8 x 3.3 mm at 48 mm; cup-like arcs of 4.2 mm on the photograph between 41 and 87 mm; discs of 3.0 mm on a 7 mm muscle strip in LI2011',use='3.8 mm for the first sucker, 4.9 mm at 19 mm, 3.6 mm at 48 mm, 2.05 mm at 90 mm (recommendation.suckers.table), +-30 %',why='one even curve runs through the published 5 mm, the photograph and LI2011; the circles of the drawing are a symbol')),
 ('fossils',8):(K,'solved',dict(use='the positions in outlines (sucker rows)',why='the field "from_mouth" of a helper file was wrong; the positions are right')),
 ('fossils',12):(K,'measured with the ruler',dict(why='the centimetre ruler on the uncropped photograph gives 38 to 43 mm: Woodward is right; the printed bar of that figure is about 10 % too long')),
 ('fossils',2):(C,'',dict(why='this is how octopus mantle length is always taken; a model that starts the arms at 112 or 114 mm from the rear end is 14 mm too short')),
 ('surface',1):(K,'new sucker table',dict(use='4.9 mm at 19 mm from the mouth, 3.7 at 46 mm, 2.45 at 74 mm (recommendation.suckers.table)',why='see "largest sucker"')),
 ('surface',2):(K,'new sucker table',dict(use='1.2 (1.0 to 1.8)',why='between the touching circles of the drawing (1.0 to 1.3) and LI2011 (1.8)')),
 ('surface',14):(C,'the phrase "several hundred metres" was not found in the opened texts',{}),
 ('movement',11):(K,'computed again',dict(one='0.239 kg (training model); 0.170 kg, 0.095 to 0.245 (this pack, from the shape)',use='0.17 kg on a scale, 0.204 kg moving mass with the mantle water')),
 ('movement',12):(K,'computed again',dict(one='24 cm3 (first version of the fossil part)',use='33 cm3 at rest width, 40 when widest, 11 when narrowest',why='a mantle cannot squeeze out more than it holds; the jet of 13 % loss needs 29 cm3'))}
for name,d in PARTS:
    for i,s in enumerate(d['conflicts']):
        s=copy.deepcopy(s); c=CF.get((name,i)); s['part']=PART[name]
        if c: s['before_check']={k:s.get(k) for k in c[2]}; s.update(c[2]); s['check']=c[0]; s['check_note']=c[1]
        else: s['check']=C; s['check_note']='both sides looked at; choice stands'
        for k in ('one','other','use','why'): s[k]=al(s.get(k))
        E['conflicts'].append(s)
for t in (dict(topic='mantle and head in the resting and crawling poses',one='mantle drawn as a loose ellipse, up to 13 mm away from the head or 17 mm above the ground (first version of the movement part)',other='one body line of fixed length (128 mm) bent at five places',use='the body line',why='the parts must hang together; the neck then bends by 80 to 110 degrees in all, so the limit rises from 80 to 110'),
 dict(topic='length of the beak',one='14 mm, 12 to 15 (both parts, after living octopuses)',other='the mouth mass of the holotype is 15.9 x 11.2 mm and must hold it',use='10 x 8 mm (8 to 12), hidden',why='a beak of 14 mm height does not fit into a mouth mass 11 mm wide'),
 dict(topic='funnel line',one='first version: middle line from z -11 to -20 mm',other='that tube stood 7 mm out of the body below the mantle edge',use='middle line from z -7.5 to -20 mm (stations.funnel)',why='it must come out of the mantle opening, not through the wall')):
    E['conflicts'].append(dict(t,part='added by the checker',check=K,check_note='found by drawing the recommendation'))
# ================================================================= not found
E['not_found']=[]
for name,d in PARTS:
    for s in d['not_found']:
        s=dict(what=s) if isinstance(s,str) else copy.deepcopy(s); s['part']=PART[name]; s['check']=N; E['not_found'].append(s)
E['not_found']+=[dict(what=w,part='added by the checker',check=N) for w in ('a published weight of any Keuppia','a scan or 3D model of any Keuppia','breadth of a living octopus of exactly this size seen from straight above while it swims (only ratios from an oblique film were found)','the place of the largest sucker along the arm of Keuppia')]
# ================================================================= sources
E['sources']=[]; seen={}
BEST={'full text':3,'figures only':2,'abstract only':1,'not opened':0}
MAPDOI={}
for name,d in PARTS:
    for s in d['sources']:
        s=copy.deepcopy(s); i=ALIAS.get(s['id'],s['id'])
        if i=='this_pack': continue
        s['id']=i
        if i in seen:
            o=seen[i]
            if BEST.get(s.get('opened'),0)>BEST.get(o.get('opened'),0) and i not in('fuchs2009','commbiol2026'): o['opened']=s['opened']
            for k in ('doi','local_path','url_opened','license'):
                if not o.get(k) and s.get(k): o[k]=s[k]
            if i=='commbiol2026': o['citation']=s['citation']
            continue
        seen[i]=s; E['sources'].append(s)
E['sources'].append(dict(id='this_pack',citation='Calculations and drawings of this pack (scripts/, scripts/check/)',doi='',url_opened='',opened='full text',local_path=P+'scripts/check',license='own work'))
seen['this_pack']=E['sources'][-1]
seen['fuchs2009']['opened']='figures only'; seen['fuchs2016_locomotion']['opened']='abstract only'
seen['commbiol2026']['citation']=[x for x in S['sources'] if x['id']=='commbiol2026'][0]['citation']
for s in E['sources']:
    o=s.get('opened'); s['check']=C if o=='full text' else (C if o=='figures only' and s['id']!='fuchs2009' else N)
    s['check_note']={'full text':'local copy opened again','figures only':'only pictures were seen','abstract only':'only the abstract was read','not opened':'could not be opened'}.get(o,'')
    if s['id']=='fuchs2009': s['check_note']='figure 2 seen as a web copy; the text could not be opened. All numbers from it are second-hand'
import build_model as BM
E['model_comparison']=dict(model='/home/user/mesozoic-labs/proportions/examples/keuppia_levante, state of 2026-12-24, only read',difference='(model / evidence - 1) in percent',verdicts='fits; off = differs, but the evidence is an estimate or the difference is under 10 percent; clearly wrong = more than 10 percent off and outside a measured range, or many times outside an estimate',rows=BM.rows_json,proposed_numbers=dict(ARM_LENGTH=0.188,mantle_ellipsoid=dict(pos=[-0.064,0,0.015],size=[0.064,0.025,0.021]),mantle_rear=[-0.128,0,0.015],body_sections_and_suckers='MODEL_COMPARISON.md',tried_on_a_private_copy=BM.NEWM,before=BM.OLD))
exec(open(P+'scripts/check/build_pack_recommendation.py').read())
exec(open(P+'scripts/check/build_pack_figures.py').read())
def clean(o):
    if isinstance(o,str) and 'the file surface.json' not in o:
        for a,b in (('fossils.json','the fossil part'),('surface.json','the surface part'),('movement.json','the movement part')): o=o.replace(a,b)
        return o
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,np.generic): return o.item()
    return o
E=clean(E); json.dump(E,open(P+'evidence.json','w'),ensure_ascii=False,indent=1)
E2=json.load(open(P+'evidence.json')); from collections import Counter
print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in E2.items()}); print('size',os.path.getsize(P+'evidence.json')//1024,'kB')
for k in ('measurements','statements','conflicts','sources'): print(k,Counter(x['check'] for x in E2[k]))
print('outlines',Counter(x['check'] for x in E2['outlines'].values()))

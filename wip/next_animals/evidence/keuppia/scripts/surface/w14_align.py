"""Bring the shared numbers into line with fossils.json (first complete version, 24 December 2026, 21:12 UTC)."""
import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=load(); R=d['recommendation']; S_=R['suckers']
# rows: one third
S_['step']=dict(value=0.33,range=[0.08,0.5],basis='estimated',confidence='middle',source='photograph of LI2011: 0.31 and 0.34 (fossil_sucker_phase, counted from the nearer neighbour); fossils.json: "a third to a half"; sketch of the holotype 0.08 to 0.21',note='share of the spacing by which one row is shifted against the other: a loose zigzag that still reads as leaning pairs. Make it one parameter: 0.1 = the holotype as its authors describe it, 0.5 = a full zigzag as in most living octopuses.')
S_['size_table']['source']='fossils.json, recommendation.suckers.table (same numbers); pub_sucker_5mm, holo_sucker_pitch'
S_['size_table']['note']='This is the table of fossils.json, so that both files agree; the place and width of every single sucker of a row are listed there too (positions_of_one_row, diameters_of_one_row). Published size 5 mm at the arm base (second-hand); spacing at 47 to 103 mm measured on the holotype sketch; farther out carried on with the arm width; the smaller first suckers are chosen after living octopuses. Check: specimen LI2011 has discs of 2.2 to 3.7 mm where its muscle strip is 4.5 to 9.1 mm wide.'
# eye
E=R['eye']
E['centre']=dict(value=[-15.6,13.0,8.0],range='y 12 to 14, z 5 to 9',basis='estimated',confidence='middle',source='fossils.json, recommendation.eyes; holo_eye_place',note='x from the mouth, y to each side, z above the axis, mm. Pressed centres lie 15.0 and 13.0 mm from the middle line; 13 mm is what fits a living head 36.4 mm wide')
E['bulge']=dict(value='dome 18 mm across, 2.8 mm proud of the head: 42 mm over both eyes, head beside them 36.4 mm',range=[2,4],basis='estimated',confidence='middle',source='fossils.json, recommendation.head; O. vulgaris opening = 0.57 x bulge')
# funnel, mantle opening, web: numbers of the fossil team
F=R['funnel_and_mantle_opening']
F['funnel']=dict(value={'free_length':20,'width_where_it_leaves_the_mantle':15,'width_at_tip':9,'wall':0.9},range=[13,34],basis='estimated',confidence='low',source='fossils.json, recommendation.funnel (centre line from x -34 to -14.5, z -15.5 to -20); free part 0.148 (Tremoctopus), 0.12 to 0.31 (Callistoctopus), 0.28 x mantle length (O. bimaculoides)',note='mm; under the head on the middle line, tip pointing forward and turnable to all sides. range = free length')
F['mantle_opening']=dict(value={'length_along_the_curve':54,'lip':1.0},range=[40,73],basis='estimated',confidence='middle',source='fossils.json, recommendation.mantle.opening; 0.53 (Callistoctopus) to 0.66 (Tremoctopus) x mantle length',note='mm; only below and at the sides (front edge at x -36 below, -32 at the sides), closed on the back')
W=R['web']
W['depth']=dict(value={'arms_I_I':26,'arms_I_II':28,'arms_II_III':28,'arms_III_IV':26,'arms_IV_IV':20},range=[15,40],basis='chosen',confidence='low',source='fossils.json, recommendation.web (0.15 x arm length as in Palaeoctopus; arms of the holotype drawn apart from 24 to 43 mm outward)',note='mm from the mouth to the middle of the web edge. My own first proposal after a living Callistoctopus (call_web_depth x 0.84) was 33, 30, 25, 22, 20: same mean, deeper on the back')
W['thickness']=dict(value={'at_the_arms':1.0,'half_way':0.6,'just_inside_the_edge':0.35,'border':0.5},range=[0.2,2.0],basis='chosen',confidence='low',source='no thickness of an octopus web was found; same numbers in fossils.json',note='mm')
# skin over the shell blades
reg=R['skin_relief']['regions']; new={}
for k,v in reg.items():
    new[k]=v
    if k=='mantle_end':
        new['over_the_shell_blades']={'where':'back of the mantle, x -128 to -110, 18 mm to each side of the middle line','recommended_spacing_height_mm':[[0.5,0.04]],'shape':'grain only, no cross wave, a little flatter than round: two stiff blades lie under the skin','reef_look_spacing_height_mm':[[3.0,0.3]],'basis':'chosen','reason':'fossils.json: two blades 19 mm long, together 37 mm wide, in the back wall'}
R['skin_relief']['regions']=new
reg=new; reg['fin_root']['reason']='folds when the fin beats; if the fins are left out, this place gets the skin of mantle_side'
R['fins']['note']='size, outline, place and the question whether to show them belong to the fossil team (root 20.7 mm long, 20.1 mm from root to tip, own judgement about 6 to 4 for fins, built as a part that can be switched off)'
for c in d['conflicts']:
    t=c['topic']
    if t.startswith('suckers in pairs'):
        c.update(use='0.33 of the spacing, as one adjustable parameter (0.08 to 0.5); same choice as fossils.json ("a third to a half")',why='the only photograph (LI2011) measures 0.31 and 0.34, and a photograph goes before a sketch. A shift of one third also explains why the same first author could write "do not seem to alternate" in 2009 and "zigzag" in 2021. Exact pairs down to the tip are not possible in living octopuses: the buds start in a single file.')
    if t=='fins':
        c.update(one='Treatise 138 (2020): family with "fins subterminal, basal fin cartilage present"; rayed crusts on both shell blades of the holotype read as fin cartilage',other='no fin outline in any Keuppia; lead author in the press text of 2009: "they didn\'t have these structures"; Wang et al. 2026 (Commun Biol): "Incirrata and certain fossil taxa such as Keuppia lack fin structures"',use='small fins as a separate part that can be switched off, called inferred in the caption',why='judgement of the fossil team (about 6 to 4 for fins); see fossils.json')
    if t=='eye size': c.update(use='15 mm, centre 13 mm from the middle line')
d['conflicts'].append(dict(topic='web depth',one='my first proposal after a living Callistoctopus: 33, 30, 25, 22, 20 mm',other='fossils.json: 26, 28, 28, 26, 20 mm (after Palaeoctopus)',use='fossils.json',why='nothing is preserved; in the holotype sketch the arms are apart from 24 to 43 mm on'))
R['caption']='Seen in the fossils: eight arms with two rows of round suckers without rings or fringe, eyes about 15 mm wide, a muscular body, an ink sac, two shell blades with crusts read as fin cartilage. Inferred: the fins. Taken from living octopuses: skin, colour, web, funnel and pupil.'
if 'fossils_json' not in {s['id'] for s in d['sources']}:
    SRC(d,'fossils_json','fossils.json, part of the same evidence pack (fossils, proportions, fins), first complete version of 24 December 2026','','','full text',K+'fossils.json','own work')
M_={m['id']:m for m in d['measurements']}
M_['tet_count']['status']='estimated'
save(d); d=load(); print({k:len(v) for k,v in d.items()}, len(d['recommendation']['skin_relief']['regions']))

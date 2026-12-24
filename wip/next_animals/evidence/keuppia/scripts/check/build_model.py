"""Main project's model against the evidence: rows for evidence.json (model_comparison) and MODEL_COMPARISON.md. Called by build_pack.py (rows) and by itself (file and picture)."""
import json, numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
M_=json.load(open(P+'work_check/model.json')); OLD=json.load(open(P+'work_check/model_measured_old.json')); NEWM=json.load(open(P+'work_check/model_measured_new.json'))
FIT,OFF,BAD='fits','off','clearly wrong'
B_='surface.py line 20 BODY_SECTIONS, build.py lines 158 to 166'
ROWS=[('Size of the body',[
 ('rear end of the mantle to the middle between the eyes','mm',97.5,112.3,[109,116],'measured',BAD,True,'move the rear end back to x -128 mm ('+B_+'); then 111.5'),
 ('rear end to the mouth (start of the forward arm)','mm',114.0,128.0,[124,132],'measured',BAD,True,'same change; then 128'),
 ('arm, first joint to tip','mm',202.0,188.0,[180,195],'measured',OFF,True,'ARM_LENGTH = 0.188 (build.py line 10). 202 is counted from about the eyes, not from the start of the arm'),
 ('arm / (rear end to mouth)','ratio',1.77,1.47,[1.38,1.57],'measured',BAD,True,'follows from the two changes above'),
 ('whole animal, rear end to the tip of the straight arm','mm',316.0,316.0,[305,327],'estimated',FIT,False,'nothing: stays 316 (128 + 188), so "31.6 cm" on the website stays right'),
 ('greatest width of the living body','mm',63.0,50.0,[43,63],'estimated',OFF,False,'half width 25 mm, up to 29. 63 mm is the width of the SQUASHED fossil: right only if the body did not spread at all when it was pressed flat'),
 ('greatest height of the living body','mm',48.0,42.0,[36,53],'chosen',FIT,False,'42 mm together with the width (0.84 of it)'),
 ('girth at the widest place','mm',175.1,144.8,[125,182],'estimated',OFF,False,'follows. A bag that measures 62.6 mm when pressed flat has a girth of at least 125 mm'),
 ('volume of mantle and head','cm3',183.8,141.8,[100,212],'estimated',OFF,False,'follows; 143 cm3 with the proposed table'),
 ('greatest width lies in front of the rear end by','mm',47.0,40.0,[36,45],'measured',BAD,True,'follows from the proposed table (x -88). As a share of the body length: 0.41 in the model, 0.31 in the fossil'),
 ('width at the narrowest place behind the eyes','mm',42.8,35.4,[30,44],'estimated',OFF,False,'follows from the proposed table'),
 ('head width beside the eyes','mm',43.4,36.4,[33,43.3],'estimated',OFF,True,'follows from the proposed table; 43.3 is the width on the slab'),
 ('head width over the eyes','mm',43.1,42.0,[40,43.3],'estimated',FIT,False,'keep the eyes where they are when the head gets narrower: they then stand out as low domes, which is right'),
 ('head height at the eyes','mm',30.8,31.4,[28,37],'estimated',FIT,False,'nothing'),
 ('narrowest / widest width of the outline','ratio',0.68,0.70,[0.66,0.74],'measured',FIT,False,'nothing: no neck, no collar. This is right in the model')]),
('Eyes and funnel',[
 ('eyes in front of or behind the start of the forward arm (x)','mm',-16.5,-15.6,[-17,-14],'measured',FIT,False,'nothing'),
 ('distance between the middles of the two irises','mm',39.3,40.6,[38,43],'estimated',FIT,False,'nothing (ball centres 26 mm apart, balls 15 mm)'),
 ('iris above the middle line of the body','mm',11.0,9.3,[6.3,10.3],'chosen',OFF,True,'not worth changing: 0.7 mm above a range that is itself only chosen'),
 ('eye opening, height','mm',5.4,8.0,[6,10],'estimated',OFF,True,'cheap: 10.5 x 8 mm instead of 10 x 5.4 (surface.py, eyes)'),
 ('pupil, width','mm',8.2,7.2,[6,9],'estimated',FIT,False,'nothing: a level bar 1.6 mm high is right for daylight'),
 ('funnel, free length','mm',23.7,20.8,[13,34],'chosen',FIT,False,'nothing'),
 ('funnel, distance from the middle line','mm',17.4,0.0,None,'chosen',OFF,None,'for the swimmer put it on the middle line under the head. A living funnel can swing to the side, so on the deck it is allowed. The comment in surface.py line 184 says "leftward"; -y is the animal\'s RIGHT')]),
('Arms',[
 ('number of arms','count',8,8,None,'measured',FIT,False,'nothing'),
 ('arrangement of the arm bases','','all in one level plane; one on the middle line, four to the left, three to the right','four mirrored pairs round the mouth',None,'measured (pairs), chosen (angles 22.5, 67.5, 112.5, 157.5 deg from the back)',BAD,None,'the project calls it a display pose. In the swimmer (swim.py) the arms should start on a ring of 11.5 mm round the mouth, in four mirrored pairs. On the deck four left and four right would do. This changes the task, not a length: the owner should decide'),
 ('longest minus shortest arm','mm',0.0,13.4,[0,16],'measured',FIT,False,'not worth changing (+-4 %)'),
 ('arm thickness at the base','mm',10.0,9.4,[8.6,10.0],'estimated',FIT,False,'nothing'),
 ('arm thickness at a quarter of the length','mm',7.8,8.5,[7.2,9.4],'estimated',FIT,False,'nothing. The straight cone differs from the fossil by less than 1 mm'),
 ('arm thickness at half the length','mm',5.5,5.4,[4.6,6.2],'estimated',FIT,False,'nothing'),
 ('arm thickness at three quarters of the length','mm',3.3,3.6,[3.0,4.1],'estimated',FIT,False,'nothing'),
 ('volume of one arm','cm3',5.84,5.53,[4.2,6.6],'estimated',FIT,False,'nothing; 5.4 with arms of 188 mm'),
 ('joint range','deg',46,60,[35,90],'chosen',FIT,False,'nothing: 10 pieces of 20 mm at 46 deg each are enough')]),
('Suckers (surface only)',[
 ('rows on each arm','count',2,2,None,'measured',FIT,False,'nothing'),
 ('largest sucker','mm',4.9,4.94,[3.5,6.4],'estimated',FIT,False,'nothing; it should stand 19 mm from the mouth, not at the very base'),
 ('diameter 48 mm from the mouth','mm',3.9,3.6,[2.5,4.7],'estimated',FIT,False,'nothing'),
 ('diameter 90 mm from the mouth','mm',3.0,2.05,[1.4,2.7],'estimated',OFF,True,'use the table (surface.py line 259): suckers shrink faster than the arm'),
 ('spacing in a row, 50 mm from the mouth','mm',6.4,4.2,[2.5,5.4],'estimated',OFF,True,'spacing = 1.2 x diameter (surface.py line 272)'),
 ('spacing in a row, 90 mm from the mouth','mm',5.1,2.45,[1.5,3.6],'estimated',OFF,True,'same'),
 ('suckers in one row','count',51,98,[66,141],'estimated',OFF,True,'follows (94 with the first and last left out). The file model.xml grows from 8.2 to 12.6 MB'),
 ('shift between the two rows','share of the spacing',0.0,0.33,[0.08,0.5],'estimated',OFF,None,'low certainty: a second specimen (LI2011) shows a zigzag of 0.34, the drawing of the holotype 0.08 to 0.21, and the original text is said to call the rows parallel. Not worth changing alone')]),
('Parts that the model leaves out',[
 ('fins','','none','small pair at the rear end, inferred, about 6 to 4 for them',None,'chosen',FIT,None,'nothing. No fin outline is preserved in any Keuppia; leaving them out is as defensible as showing them'),
 ('web between the arm bases','mm','none',28,[15,40],'chosen',FIT,None,'not worth changing: no web tissue is preserved'),
 ('shell blades','','none','two, 16 to 17 mm long, under the skin',None,'measured',FIT,None,'nothing: not visible from outside')]),
('Weight, water and movement (no proportions; for information)',[
 ('moving mass in open water','g',238.6,204.0,[130,290],'estimated',FIT,False,'becomes 190 g with the proposed numbers; numbers in OPEN_WATER.md, the test limit 0.23 to 0.25 kg (test_keuppia_swim.py line 30) and saved policies depend on it'),
 ('weight in water','% of the weight in air',0.05,1.0,[0.9,5.4],'estimated',BAD,True,'the project already calls it "an unsourced enabling assumption". 15 mN of jet carry 0.8 % of 190 g at most. Leave it unless the jet is changed too'),
 ('greatest jet force','mN',15,15,[8,54],'estimated',FIT,False,'equal to the MEAN force of a jetting animal; the peaks reach 41 to 54 mN'),
 ('mean speed','m/s',0.039,0.124,[0.08,0.19],'estimated',OFF,True,'slow, but it is the result of a test command, not a claim'),
 ('direction of fast swimming','','arms first is the positive command','rear end first',None,'measured (living octopuses)',OFF,None,'worth a sentence in OPEN_WATER.md: octopuses jet rear end first and trail the arms')])]
def pct(a,b): return None if not all(isinstance(v,(int,float)) for v in (a,b)) or b==0 else round((a/b-1)*100)
rows_json=[dict(group=g,quantity=q,unit=u,model=m,evidence=e,evidence_range=r,label=l,difference_percent=pct(m,e),beyond_the_uncertainty=b,verdict=v,what_to_change=c,check='confirmed',check_note='model measured by the checker with mujoco (work_check/model.json); evidence from this file') for g,R_ in ROWS for q,u,m,e,r,l,v,b,c in R_]
if __name__=='__main__':
    n=lambda v:'-' if v is None else (f'{v[0]:g} to {v[1]:g}' if isinstance(v,list) else (f'{v:g}' if isinstance(v,(int,float)) else v))
    T=[]; w=T.append
    w('# Main project model of Keuppia levante against the evidence\n')
    w('Model: `/home/user/mesozoic-labs/proportions/examples/keuppia_levante` (state of 2026-12-24, nothing was changed there). Measured with mujoco from the compiled model and its skins (`scripts/check/model_measure.py`, `work_check/model.json`). Evidence: `evidence.json`, tables `recommendation.stations`, `recommendation.joints`, `recommendation.suckers`.\n')
    w('Words: **fits** = inside the evidence. **off** = differs, but the evidence is only an estimate or the difference is under 10 percent. **clearly wrong** = more than 10 percent off and outside the range of something that was measured, or many times outside an estimate. "Beyond" says whether the model lies outside the range of the evidence.\n')
    w('## In short\n')
    w('1. **The body is too short and the arms are too long.** Rear end to eyes 97.5 mm instead of 112.3 (-13 %), rear end to mouth 114 instead of 128 (-11 %), arms 202 instead of 188 (+7 %). The two mistakes cancel: the whole animal is 316 mm in both. The widest place also sits too far forward, 47 mm from the rear end instead of 40. Cause: 112 mm was used as the length of an ellipsoid. In octopuses "mantle length" runs from the rear end to the middle between the EYES, and the published arm length of 202 mm is counted from about there too; the mouth lies 15.7 mm farther forward.\n2. **The body is as wide as the squashed fossil.** 63 mm is the width on the slab. The living body was about 50 mm wide (43 to 63) and 42 mm high. This is an estimate, and 63 mm is its very edge.\n3. **The suckers are half as many as they should be** (51 instead of about 98 in a row) and too large on the outer half of the arm. Surface only.\n4. **The arms do not form four pairs round the mouth**: they lie in one plane, one on the middle line, four left, three right. The project calls this a display pose. It is wrong for a swimming animal.\n5. Arm thickness, arm volume, the place of the eyes, the pupils, head height, the smooth outline without a neck, and the total length are right. The eye opening is a little low (5.4 mm instead of 8).\n')
    w('## Proposed numbers (tried on a private copy, measured with mujoco)\n')
    w('| what | now | proposed | measured on the copy |\n|---|---|---|---|')
    w('| `build.py` line 10 `ARM_LENGTH` | 0.202 | **0.188** | rear end to tip %.1f mm |'%NEWM['rear_to_tip_mm'])
    w('| `build.py` lines 162-163 ellipsoid "mantle" | pos -.058 0 .019, size .056 .0315 .025 | **pos -.064 0 .015, size .064 .025 .021** | mass in open water %.1f g (now %.1f) |'%(NEWM['mass_open_water_g'],OLD['mass_open_water_g']))
    w('| `build.py` line 166 site `mantle_rear` | -.114 0 .019 | **-.128 0 .015** | body from x %.0f to %.0f mm |'%tuple(NEWM['body_x']))
    w('| `surface.py` line 20 `BODY_SECTIONS` | see file | **table below** | width %.1f, volume %.1f cm3 (evidence 50 and 141.8) |'%(NEWM['width'],NEWM['body_volume_cm3']))
    w('| `surface.py` line 85 range of the colour patches | -113 to 10 | **-127 to 10** | |')
    w('| `surface.py` lines 247-272 suckers | diameter 1.0 x arm radius, step 1.5 x radius + 0.6 | **diameter from the table below, step 1.2 x diameter, from 8 to %.0f mm** | %d in a row; model.xml %.1f MB (now %.1f) |'%(184,NEWM['cups_per_row_arm0'],NEWM['xml_MB'],OLD['xml_MB']))
    w('| `swim.py` lines 63-65 jet lines | through the old centre of mass (-46.3, 1.8 mm) | **through the new one (%.1f, %.1f mm; %.1f mm above the crown)**; the drag centre must be found again | |'%tuple(NEWM['centre_of_mass_from_the_crown_mm']))
    w('\n```python\n# x, half width, lower z, upper z relative to the 10 mm high arm crown (mm). Living body after the fossil.\nBODY_SECTIONS = (\n    (-128, 0.1, 14.8, 15.2), (-125, 11.1, 5.7, 24.3), (-118, 17.7, 0.1, 29.9), (-106, 22.0, -3.5, 33.5),\n    (-88, 25.0, -6.0, 36.0), (-68, 22.7, -6.3, 31.9), (-48, 19.6, -6.7, 26.3), (-32, 18.2, -7.2, 24.0),\n    (-24, 17.7, -7.5, 23.1), (-16, 18.2, -7.7, 23.7), (-8, 17.1, -7.5, 19.5), (0, 16.4, -6.3, 12),\n    (7, 9.0, -4.8, 6.1), (11, 0.3, -0.2, 0.4),\n)\n# mm from the mouth, diameter of the sucker (mm); step to the next one = 1.2 x diameter\nCUPS = ((8, 3.75), (18.6, 4.94), (27.8, 4.56), (37, 4.1), (46, 3.7), (55, 3.3), (65, 2.8), (74, 2.45),\n        (83, 2.2), (92, 2.0), (101, 1.8), (120, 1.55), (147, 1.15), (166, 0.85), (184, 0.35))\n```\n')
    w('The front of the head (x -8 to 11) keeps the shape of the present model, because it closes over the flat arm fan. If the arms get their proper ring, use `recommendation.stations.body` up to x 0.\n')
    w('## All rows\n')
    for g,R_ in ROWS:
        w(f'### {g}\n\n| quantity | unit | model | evidence | range | label | difference | beyond | verdict | what to change |\n|---|---|---|---|---|---|---|---|---|---|')
        for q,u,m,e,r,l,v,b,c in R_:
            p=pct(m,e); w(f"| {q} | {u or '-'} | {n(m)} | {n(e)} | {n(r)} | {l} | {'-' if p is None else ('%+d %%'%p if p else '0 %')} | {'-' if b is None else ('yes' if b else 'no')} | **{v}** | {c} |")
        w('')
    w('## Texts and tests that repeat the old numbers\n')
    for s in ('`examples/keuppia_levante/README.md` line 58: "measured a 112 x 63 mm mantle, approximately 202 mm arms". Say: the FLATTENED mantle; 112 mm from the rear end to the eyes; 202 mm counted from about the eyes, 188 mm from the mouth. Line 60 (316 mm) stays. Lines 67-68: "roughly 16 cm along the arm, the terminal 4 cm" becomes 15 cm and 4 cm.',
      '`examples/keuppia_levante/README.md` line 75: "Figure 3B shows the two rows aligned". That text could not be opened here. A second specimen (LI2011, Linz) shows a zigzag; one sentence would be fair.',
      '`environments/shared/tests/test_keuppia_reference.py` line 17 locks the ellipsoid to [0.112, 0.063]: becomes [0.128, 0.050]. Line 18 (0.316) stays right.',
      '`environments/shared/tests/test_keuppia_swim.py` line 30 locks the mass between 0.23 and 0.25 kg: 0.190 kg with the proposed numbers.',
      '`examples/keuppia_levante/OPEN_WATER.md`: 0.23856 kg, 1.17 mN, 0.64 %, and the trim results; `docs/KNOWN_ISSUES.md` lines 3506-3511 repeat them. `validation.json`, `arm.gif` and the recorded policies belong to the old body.',
      '`/home/user/website/docs/fossil-record/keuppia_levante.md` line 6: "a flattened mantle 112 mm long and 63 mm wide" is right; "Seven arms preserve about 202 mm of length each" does not agree with the photograph and the authors\' own drawing: from the mouth four arms reach a tip at 180 to 194 mm, two are curled (159 and 168 mm), two are cut off (110 and 151 mm). Line 10 (31.6 cm) stays.',
      '`/home/user/website/docs/aquatic-models.md` line 52: "a 112 mm mantle and eight arms roughly 202 mm long", "about 16 cm along it". Line 15 (31.6 cm) stays.',
      '`/home/user/website/src/pages/animals/keuppia_levante.tsx` lines 52-53: "an 11.2 cm mantle and arms about 20.2 cm long", "roughly 16 cm". `src/data/modelDimensions.generated.json` must be made again.'): w('- '+s)
    w('\n## Not worth changing\n')
    for s in ('the straight taper of the arms: within 1 mm of the fossil everywhere','equal length of all arms: the real ones differ by 4 %','the place, distance and pupil of the eyes','the missing web, shell and fins: nothing in the fossils settles web and fins, and the shell is inside','ten arm pieces instead of fourteen, 46 deg per joint','skin colour: nothing is known, the README says so','the exact pairing of the suckers, as long as nothing else about them is changed'): w('- '+s)
    w('\n## Limits of this comparison\n')
    w('The scale of the holotype is known to 3 % (photograph with a ruler: 110.3 mm; published: 112 mm). The original description of 2009 could not be opened, only its figure 2; its numbers are second-hand here. The living width rests on one assumption, how far the body spread when it was squashed: no spreading gives 63 mm, a flat tube 43 mm. Living octopuses of this length are 51 to 76 mm wide, so 50 mm is the slender end; everything from 50 to 58 mm is equally defensible.\n\nPicture: `figures/main_model_against_the_evidence.png`.')
    open(P+'MODEL_COMPARISON.md','w').write('\n'.join(T)+'\n'); print(len('\n'.join(T).split('\n')),'lines')
    # picture
    from PIL import Image, ImageDraw, ImageFont
    f=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s); Z=5.5; Wd,Hd=1980,1130; im=Image.new('RGB',(Wd,Hd),(250,250,248)); d=ImageDraw.Draw(im)
    E=json.load(open(P+'evidence.json')); B=np.array(E['recommendation']['stations']['body']['rows'],float); A=np.array(E['recommendation']['stations']['arm']['rows'],float); O=np.array(M_['profile'],float)
    ox=150*Z; top=330; side=850; L=lambda q,c,w=4: d.line([(float(ox+Z*a),float(b)) for a,b in q],fill=c,width=w,joint='curve')
    from scipy.interpolate import PchipInterpolator as PC
    xs=np.linspace(-128,0,300); hw,hh,fl=(PC(B[:,0],B[:,k])(xs) for k in (2,3,5))
    ax=O[:,2]+(O[:,3]-O[:,2])/2; ang=17.99-0
    for s in (1,-1):
        L(np.c_[O[:,0],top+s*Z*O[:,1]],(90,120,230)); L(np.c_[xs,top+s*Z*hw],(215,40,40)); L(np.c_[xs[::1],top+s*Z*fl],(150,150,150),2)
        L(np.c_[O[:,0],side-Z*(O[:,2]+O[:,3])/2+s*Z*(O[:,3]-O[:,2])/2+Z*8],(90,120,230)); L(np.c_[xs,side+s*Z*hh],(215,40,40))
        t=np.linspace(0,1,50); L(np.c_[t*202,top+s*Z*5*(1-.9*t)],(90,120,230)); w_=PC(A[:,0],A[:,2])(t*188)/2; L(np.c_[t*188,top+s*Z*w_],(215,40,40))
    for x,c,t_,y in ((-128,(215,40,40),'evidence: rear end 128 mm behind the mouth',top+245),(-114,(90,120,230),'main model: 114 mm',top+275)): d.line([(ox+Z*x,top-190),(ox+Z*x,y-4)],fill=c,width=1); d.text((ox+Z*x+4,y-22),t_,fill=c,font=f(18))
    for x,c,m in ((-15.6,(215,40,40),0),(-16.5,(90,120,230),1)): d.ellipse([ox+Z*x-6,side-Z*8-6-m*Z*2,ox+Z*x+6,side-Z*8+6-m*Z*2],outline=c,width=3)
    d.text((20,12),'Keuppia levante: body of the main project (blue) against the evidence (red = living, grey = width on the slab)',fill=(0,0,0),font=f(24)); d.text((20,64),'from above, with one straight arm (202 mm blue, 188 mm red)',fill=(0,0,0),font=f(18)); d.text((20,side-215),'from the side (body only; the front of the blue body closes over its flat arm fan); rings = eyes',fill=(0,0,0),font=f(18))
    d.line([(Wd-60-50*Z,Hd-40),(Wd-60,Hd-40)],fill=(0,0,0),width=5); d.text((Wd-60-32*Z,Hd-70),'50 mm',fill=(0,0,0),font=f(18)); im.resize((Wd*3//4,Hd*3//4),Image.LANCZOS).save(P+'figures/main_model_against_the_evidence.png')

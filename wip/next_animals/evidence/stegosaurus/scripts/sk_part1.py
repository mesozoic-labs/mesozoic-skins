import sys,re; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_lib import *
p=Part('01_tables'); S='NHMUK PV R36730 (Sophie)'; L=open(E+'papers/maidment2015/fulltext.txt').read().split('\n')
def table(n):
    i=next(k for k,l in enumerate(L) if l.startswith('[TABLE] Table %d '%n)); rows=[]
    for l in L[i+1:]:
        if '|' not in l: break
        rows.append([c.strip() for c in l.split('|')])
    return rows
num=lambda v:(float(v) if '.' in v else int(v)) if re.fullmatch(r'\d+(\.\d+)?',v) else None
slug=lambda t:re.sub(r'[^a-z0-9]+','_',t.lower()).strip('_')
T=table(1); h=T[0]
for r in T[1:]:
    for c,v in zip(h[1:],r[1:]):
        if v!='' : p.m('T1_%s_%s'%(r[0],slug(c)),'%s, %s'%(r[0],c.lower()),num(v) if num(v) is not None else v,'mm',S,'M15','Table 1','measured','printed table, maximum measurement')
side=''; el=''
for r in table(2)[1:]:
    el=r[0] or el
    for c,v in zip(('total length','length of capitulum','length of tuberculum'),r[2:]):
        if v!='': p.m('T2_%s_%s_%s'%(slug(el),r[1].lower(),slug(c)),'%s, %s, %s'%(el,r[1].lower(),c),num(v) if num(v) is not None else v,'mm',S,'M15','Table 2','measured','printed table')
for r in table(3)[1:]: p.m('T3_%s_%s'%(slug(r[0]),slug(r[1])),'%s: %s'%(r[0],r[1].replace('with,','width,').replace('Pracet','Preacet')),num(r[2]) if num(r[2]) is not None else r[2],'mm',S,'M15','Table 3','measured','printed table, maxima')
for r in table(4)[1:]:
    for c,v in zip(('height','length front to back'),r[1:]): p.m('T4_%s_%s'%(slug(r[0]),slug(c)),'%s, greatest %s as printed'%(r[0],c),num(v) if num(v) is not None else v,'mm',S,'M15','Table 4','measured','printed table; compare with my own measurement of the photographs (armour_table)')
for r in table(5)[1:]:
    for c,v in zip(('length','base front to back','base side to side'),r[1:]): p.m('T5_spike_%s_%s'%(slug(r[0]),slug(c)),'tail spike %s, %s'%(r[0],c),num(v) if num(v) is not None else v,'mm',S,'M15','Table 5','measured','printed table; the tips are missing, so the full length was more')
# sums
cv=dict((r[0],num(r[1])) for r in T[1:] if r[1]); neck=sum(v for k,v in cv.items() if k in('Atlas','Axis') or k.startswith('CV')); back=sum(v for k,v in cv.items() if k.startswith('D'))
p.m('sum_neck_bodies','sum of the 13 neck vertebra bodies, no cartilage',neck,'mm',S,'M15','Table 1','estimated','my addition of the printed lengths')
p.m('sum_back_bodies_D1_D13','sum of the 13 free back vertebra bodies, no cartilage',back,'mm',S,'M15','Table 1','estimated','my addition of the printed lengths')
c2=sum(v for k,v in cv.items() if k.startswith('CD')); p.m('sum_tail_bodies_measured','sum of the tail bodies with a printed length (CD21 to CD37, CD39 to CD45)',c2,'mm',S,'M15','Table 1','estimated','my addition; CD1 to CD20, CD38 and CD46 have no printed length (missing or replaced bones)')
print(neck,back,c2)
# Brassey
B='B15'
for k,v,u,n in (('convex_hull_mass',1560,'kg','preferred pose; 95 percent interval 1082 to 2256 kg; includes 34 kg of plates and spikes'),('convex_hull_mass_min_pose',1311,'kg','narrowest pose; interval 916 to 1884'),('convex_hull_mass_max_pose',1894,'kg','widest pose; interval 1303 to 2760'),('limb_girth_mass_low',2355,'kg','lowest of the limb-girth equations'),('limb_girth_mass_high',3751,'kg','highest of the limb-girth equations'),('growth_corrected_mass_YPM1853',1823,'kg','limb-girth mass corrected for growth with YPM 1853'),('growth_corrected_mass_YPM1856',2158,'kg','limb-girth mass corrected for growth with YPM 1856')):
    p.m('B15_'+k,'body mass of the individual',v,u,S,B,'text and tables','measured','number given by the paper (the paper itself estimates the animal\'s mass)',n)
vol=dict(head=.0056,neck=.0177,trunk=1.0786,upper_arm_left=.0098,upper_arm_right=.0084,forearm_left=.0046,forearm_right=.0042,hand_left=.0021,hand_right=.0020,thigh_left=.0159,thigh_right=.0166,shank_left=.0084,shank_right=.0091,foot_left=.0018,foot_right=.0014,tail=.0936,total=1.2800)
for k,v in vol.items(): p.m('B15_hull_volume_'+k,'smallest convex volume around the bones, '+k.replace('_',' '),v,'m3',S,'B15-S','supplement, volume table, preferred pose','measured','printed; skin and muscle not included: the paper multiplies the total by 1.21 (from mammals) for the mass')
pv=[.000023,.000031,.000035,.000036,.000209,.000168,.000291,.000623,.001120,.001914,.001374,.001801,.003087,.002467,.001515,.001428,.000441,.000287,.000057]
for i,v in enumerate(pv): p.m('B15_plate_volume_%d'%(i+1),'bone volume of plate %d'%(i+1),v,'m3',S,'B15-S','Table S1','measured','from a laser-arm scan of the plate'+(' (plate 14 is a replica)' if i==13 else ''))
# Dempsey
D='D25'
for k,v in dict(head=.345,neck=1.127,trunk=1.770,tail=2.729,upper_arm=.468,forearm=.412,hand=.235,thigh=.893,shank=.531,foot=.199).items(): p.m('D25_length_'+k,'segment length, '+k,v,'m',S,D,'supplement s006, sheet Segment lengths','measured','printed; taken from the same 3D scan, bones laid out straight; thigh, shank and arm values are whole bone lengths, not joint spacing')
p.m('D25_hip_to_shoulder_forward','hip joint to shoulder joint, forward distance',1.27965,'m',S,D,'supplement s006, glenoacetabular distance','measured','printed; shoulder blade placed by those authors')
p.m('D25_hip_to_shoulder_down','shoulder joint below hip joint',0.522331,'m',S,D,'supplement s006, glenoacetabular distance','measured','printed; shoulder blade placed by those authors')
hv=dict(head=0.00510356,neck=0.0160701,trunk=0.975298,tail=0.0582525,upper_arm=0.00804108,forearm=0.00378196,hand=0.00188516,thigh=0.0175744,shank=0.00888521,metatarsals=0.00103324,toes=0.000258549,neck_armour=0.000755564,trunk_armour=0.0213353,tail_armour=0.0264406)
bi=dict(head=0.00514551,neck=0.0614602,trunk=1.40061,tail=0.19624,upper_arm=0.0158407,forearm=0.00656487,hand=0.00245587,thigh=0.0797512,shank=0.0153589,metatarsals=0.00081856,toes=0.000443688)
ni=dict(head=0.00646101,neck=0.138943,trunk=1.18906,tail=0.19624,upper_arm=0.022933,forearm=0.0108374,hand=0.00671957,thigh=0.0896632,shank=0.0235942,metatarsals=0.00360996,toes=0.000660175)
ba=dict(head=0.00461458,neck=0.0255723,trunk=1.592,tail=0.148617,upper_arm=0.0102577,forearm=0.00483438,hand=0.00232622,thigh=0.0596702,shank=0.0168884,metatarsals=0.000593518,toes=0.000412447)
na=dict(head=0.00575838,neck=0.101388,trunk=1.54424,tail=0.148617,upper_arm=0.0402525,forearm=0.0139866,hand=0.0129878,thigh=0.127752,shank=0.0382664,metatarsals=0.00502634,toes=0.000826387)
for nm,dd,t in (('hull',hv,'smallest convex volume around the bones'),('flesh_bird_iso',bi,'flesh volume, factors of living birds, same factor at all sizes'),('flesh_reptile_iso',ni,'flesh volume, factors of living crocodiles and lizards, same factor at all sizes'),('flesh_bird_allo',ba,'flesh volume, bird factors that change with size'),('flesh_reptile_allo',na,'flesh volume, reptile factors that change with size')):
    for k,v in dd.items(): p.m('D25_%s_%s'%(nm,k),t+', '+k.replace('_',' ')+(' (one side)' if k in('upper_arm','forearm','hand','thigh','shank','metatarsals','toes') else ''),v,'m3',S,D,'supplement s006, sheets Hull volumes & expansions iso / allo','measured','printed')
p.m('D25_mass_preferred_iso',"body mass, 'preferred' model with constant factors",1676,'kg',S,D,'supplement s004 and s006','measured','printed; density 1000 kg/m3 for head, tail and limbs, 800 neck, 850 trunk, 2000 armour')
p.m('D25_mass_preferred_allo',"body mass, 'preferred' model with factors that change with size",2063,'kg',S,D,'supplement s002 table and s004','measured','printed; range 1738 to 2388 kg')
p.m('D25_centre_of_mass_forward','centre of mass in front of the hip joint',[0.381,0.428],'m',S,D,'supplement s006','measured','printed: constant and size-changing factors; that is 0.30 and 0.33 of the hip to shoulder distance')
p.save()

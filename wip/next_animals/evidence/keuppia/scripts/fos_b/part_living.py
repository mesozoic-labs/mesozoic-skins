"""Living octopuses: single animals and group ranges."""
import json,statistics as st
N='/tmp/claude-0/s/175075497205/scratchpad/evidence/nanaimoteuthis/papers/living_rows.json'
R=[]
def r(species,specimen,kind,ML,MW=None,HW=None,eye=None,arms=None,arm_width=None,sucker=None,web=None,funnel=None,fin_length=None,weight_g=None,suckers=None,source='',where='',note='',status='measured'):
    d=dict(species=species,specimen=specimen,kind=kind,ML=ML,MW=MW,HW=HW,eye=eye,arms_I_II_III_IV=arms,arm_width=arm_width,sucker=sucker,web_A_to_E=web,funnel=funnel,fin_length=fin_length,weight_g=weight_g,suckers_per_arm=suckers,source=source,where=where,status=status)
    flat=[]
    for a in [x for x in (arms or []) if x is not None]: flat+= [a] if isinstance(a,(int,float)) else [x for x in a if isinstance(x,(int,float))]
    wb=[x for a in [w for w in (web or []) if w is not None] for x in ([a] if isinstance(a,(int,float)) else a) if isinstance(x,(int,float))]
    q=lambda v:None if v is None else round(v/ML,3)
    d['over_ML']=dict(MW=q(MW),HW=q(HW),eye=q(eye),longest_arm=q(max(flat)) if flat else None,arm_width=q(arm_width),sucker=q(sucker),deepest_web=q(max(wb)) if wb else None,funnel=q(funnel),fin_length=q(fin_length))
    if flat and wb: d['deepest_web_over_longest_arm']=round(max(wb)/max(flat),3)
    if flat and arm_width: d['arm_width_over_longest_arm']=round(arm_width/max(flat),3)
    if sucker and arm_width: d['sucker_over_arm_width']=round(sucker/arm_width,2)
    d['over_ML']={k:v for k,v in d['over_ML'].items() if v is not None}
    d={k:v for k,v in d.items() if v is not None}
    if note: d['note']=note
    R.append(d)
bot='muscular bottom octopus'
a='Amor et al. 2014, Tables 2 and 4'
for sp,ML,MW,HW,aw,su,wb,LL,LR,n in (('F77274',86.1,59.6,31.4,15.9,10,86,340,284,197),('F80440',110,66.6,40.9,21.3,12.1,101,435,370,190),('F180706',113.2,82.7,58.7,22.9,14,82,470,365,195),('F80442a',96,64.9,34.7,16.8,9.5,69,358,356,247),('F200318a',104.8,70.1,43.1,21,14.1,86,311,356,214),('F180704',102.2,64.9,42.8,20,12.5,74,323,369,235),('F200327',111.7,66.6,52.2,22.9,12.6,98,458,426,283)):
    r('Octopus tetricus group (closest relatives of O. vulgaris)','Museum Victoria '+sp,bot,ML,MW,HW,arms=[None,None,[LL,LR],None],arm_width=aw,sucker=su,web=[wb],suckers=n,source='amor2014',where=a,note='arms: only pair III given; web: the deepest sector')
r('Octopus insularis','mean of 14 males, ML 101 to 189',bot,130.4,75.9,46.1,arms=[[345,361.5],[385,355],[342,352],[388,378]],arm_width=21.2,sucker=10.9,web=[53.7,69.6,85.7,86.7,69.9],funnel=41.0,weight_g=850,suckers='190 to 214',source='gonzalez2018',where='Tables 1, 2 and 5')
for sp,sex,ML,W,mw,hw,fl,wd,arms_,aw,sd,sc in (('OUC-201812050306','female, mature',83.3,39.2,46.2,23.0,51.0,16.2,(294.5,154.9,293.0,237.1),8.7,5.4,177),('OUC-201812050304','male, mature',63.2,23.4,65.0,27.2,53.2,18.3,(196.7,304.1,220.4,229.9),11.6,6.5,195)):
    q=lambda p:round(p*ML/100,1)
    r('Callistoctopus xiaohongxu',sp+' ('+sex+')','smooth-skinned muscular bottom octopus',ML,q(mw),q(hw),arms=[[q(x)] for x in arms_],arm_width=q(aw),sucker=q(sd),web=[round(max(arms_)*ML/100*wd/100,1)],funnel=q(fl),weight_g=W,suckers=sc,source='zheng2022',where='Table 2 (printed as per cent of mantle length; web as per cent of the longest arm)',note='the nearest living match for the body and arm thickness of Keuppia' if ML>80 else '')
r('Bathypolypus faeroensis','neotype (female)','deep-water bottom octopus',73,49,30,arms=[[163],[156,151],[142,132],[133,124]],arm_width=10.2,sucker=4.1,web=[55,[60,61],[51,51],[48,50]],funnel=26.7,source='toll1985',where='Table 1')
r('Benthoctopus robustus','SBMNH paratype','deep-water bottom octopus',115,96,63,eye=6.5,arms=[[186,180],[184,177],[185,172],[180,167]],sucker=6.5,web=[55,[67,63],[72,62],[64,63],42],funnel=31.5,suckers=80,source='voss_pearcy1990',where='table of measurements',note='eye = opening only')
r('Benthoctopus tegginmathae','P-1119','deep-water bottom octopus',96.5,81,52,eye=10.1,arms=[[220,219]],sucker=6.0,web=[57,[62,60],[56,61],[42,53],43],funnel=32,source='voss_pearcy1990',where='table of measurements',note='eye = opening only')
r('Graneledone challengeri','M.118249','deep-water bottom octopus',99.5,122,107,eye=13.8,arms=[[345]],sucker=8,web=[90,None,None,None,75],funnel=53,source='oshea1999',where='table of measurements',note='eye = opening; soft wide body')
r('Graneledone challengeri','M.118288','deep-water bottom octopus',83.5,85,76,eye=12.5,arms=[[286,256],[297,232],[231,264],[270,242]],sucker=6.1,web=[91,[101,96],[108,88],[96,90],67],funnel=31.5,source='oshea1999',where='table of measurements',note='eye = opening')
r('Ocythoe tuberculata','BM 1889.2.11.10 (female)','open-water octopus without fins',116,97,52.1,eye=28,arms=[[276],[215,217],[188,198],[261,264]],sucker=5.8,funnel=60,source='oshea1999',where='table of measurements',note='no web')
r('Ocythoe tuberculata','M.67233','open-water octopus without fins',82,74,43,eye=27.6,funnel=50,source='oshea1999',where='table of measurements')
r('Tremoctopus robsonianus','M.93065','open-water octopus without fins',78.7,61,42,arms=[[135,125],[174,155]],sucker=4.1,web=[25,[43,26],[46,38],[45,34]],funnel=33.2,source='oshea1999',where='table of measurements')
r('Tremoctopus robsonianus','M.95269','open-water octopus without fins',61,45,38.9,eye=16.5,funnel=24,source='oshea1999',where='table of measurements')
num=lambda v: float(v) if isinstance(v,(int,float)) else None
rows=[x for x in json.load(open(N)) if num(x.get('ML')) and 60<=x['ML']<=150]
want={'Opisthoteuthis':3,'Grimpoteuthis':3,'Stauroteuthis':3,'Cirroteuthis':2,'Cirroctopus':2,'Luteuthis':1}
FIN=[]
for g,n in want.items():
    v=[x for x in rows if x['species'].startswith(g)]; v.sort(key=lambda x:-sum(num(x.get(k)) is not None for k in ('MW','HW','FL','FW','ED','A1','WA','sucker_max','funnel','weight_g')))
    for x in v[:n]:
        arms=[num(x.get(k)) for k in ('A1','A2','A3','A4')]
        r(x['species'],str(x.get('specimen') or 'row %s'%x.get('row')),'finned deep-sea octopus (soft body, web almost to the arm tips)',x['ML'],num(x.get('MW')),num(x.get('HW')),eye=num(x.get('ED')),arms=arms if any(arms) else None,sucker=num(x.get('sucker_max')),web=[num(x.get(k)) for k in ('WA','WB','WC','WD','WE')] if any(num(x.get(k)) for k in ('WA','WB','WC','WD','WE')) else None,funnel=num(x.get('funnel')),fin_length=num(x.get('FL')),weight_g=num(x.get('weight_g')),source='cirrate_rows',where=str(x.get('read_in'))+' ('+str(x.get('reported_by'))+')')
        FIN.append(x['species'])
def med(v,key):
    q=[num(x.get(key))/x['ML'] for x in v if num(x.get(key))]
    return dict(median=round(st.median(q),2 if key!='sucker_max' else 3),min=round(min(q),2 if key!='sucker_max' else 3),max=round(max(q),2 if key!='sucker_max' else 3),animals=len(q)) if q else None
name=dict(MW='mantle width',HW='head width',FL='fin length, root to tip',FW='fin breadth',FS='span over both fins',ED='eye',WA='web, sector A',WE='web, sector E',sucker_max='largest sucker',funnel='funnel length')
G={}
for g in ('all finned octopods','Opisthoteuthis','Grimpoteuthis','Stauroteuthis','Cirroteuthis','Cirroctopus'):
    v=rows if g.startswith('all') else [x for x in rows if x['species'].startswith(g)]
    d={name[k]:med(v,k) for k in name if med(v,k)}
    q=[max(a)/x['ML'] for x in v if (a:=[num(x.get(k)) for k in ('A1','A2','A3','A4') if num(x.get(k))])]
    if q: d['longest arm']=dict(median=round(st.median(q),2),min=round(min(q),2),max=round(max(q),2),animals=len(q))
    G[g]=dict(animals=len(v),share_of_mantle_length=d)
groups=dict(
 finned_octopods_mantle_60_to_150_mm=G,
 bottom_octopuses=dict(source='amor2014, gonzalez2018, zheng2022, toll1985, muus2002, oshea1999, voss_pearcy1990',share_of_mantle_length={'mantle width':[0.46,0.90],'head width':[0.23,0.90],'longest arm':[1.6,4.5],'arm width at its thickest':[0.087,0.21],'largest sucker (females and unmodified males)':[0.029,0.145],'web, deepest sector':[0.47,1.3],'funnel':[0.19,0.69],'eye':[0.20,0.45]},status='measured',note='ranges over the animals and species tables that I opened; eye from Bathypolypus arcticus and bairdii only'),
 bathypolypus=dict(source='muus2002',B_arcticus={'MW %ML':[65,90],'HW %ML':[40,70],'eye %ML':[20,33],'arms I to IV %ML':[231,218,202,189],'web A to D %ML':[33,34],'web E %ML':30,'sucker %ML':[6.5,8.4],'suckers':[80,90]},B_bairdii={'HW %ML':[60,90],'eye %ML':[30,45],'arms I to IV %ML':[201,184,174,168],'web A to E %ML':[32,35,36,35,27],'sucker %ML':[2.9,4.8],'mantle opening, share of girth':[0.36,0.50]},status='measured'),
 weight_from_length=dict(source='onsoy_salman2022',formula='grams = a x (mantle length in cm) ^ b, males',a_b={'Octopus vulgaris':[0.467,2.986],'Eledone cirrhosa (3.0 to 9.8 cm)':[0.611,2.554],'Eledone moschata':[1.570,2.142],'Octopus salutii':[2.844,2.019],'Pteroctopus tetracirrhus':[3.966,2.258],'Scaeurgus unicirrhus':[1.817,2.298]},grams_at_112_mm={'Octopus vulgaris':634,'Eledone cirrhosa':292,'Eledone moschata':277,'Octopus salutii':373,'Pteroctopus tetracirrhus':927,'Scaeurgus unicirrhus':468,'Callistoctopus xiaohongxu, scaled by the cube of the length':95},status='estimated',note='the living species of the same mantle length weigh 95 to 930 g because their arms are longer and thicker; Keuppia with its thin arms belongs near the lower end'),
 beak=dict(source='gonzalez2018',where='Fig. 3 (bar 5 mm)',O_insularis_male_ML_124={'upper beak, tip to rear end':[17.8,19.5],'upper hood':7.8},buccal_mass_of_a_male_ML_164=[21,17],status='measured',note='upper beak 0.15 of ML; buccal mass 0.13 of ML, as in the holotype of Keuppia (0.142)'))
if __name__=='__main__':
    print(len(R)); [print(x['species'],x['specimen'],x['over_ML'],x.get('deepest_web_over_longest_arm')) for x in R]
    print(json.dumps(G)[:1500])

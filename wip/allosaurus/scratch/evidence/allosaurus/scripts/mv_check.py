"""Does each key number stand in the text of its source? prints the line, or MISSING."""
import re,sys,os
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/'; V='/tmp/claude-0/s/175075497205/scratchpad/evidence/'
C={
'bates2009_mv/paper.txt':['1500.91','68.3','114.5','386.6','187.5','317.5','146.2','41.35','0.184','0.141','1095','1816','1923','0.345'],
'bishop2018_part3/a.txt':['Daspletosaurus','2,?757','70°','7.4','14°','5[^0-9]{0,3}16','intermediate'],
'bishop2018_part1/a.txt':['intermediate between'],
'snively2019/a.txt':['1,?512','1,?683','1,?356','1,?456','2\\.42','2\\.78','1,?662','1,?982','2\\.72','3\\.26'],
'snively2013/paper.txt':['27\\.69','42\\.7','25\\.16','30\\.64','[Vv]entroflex at a steeper','greater lateral','shake'],
'ljmu24278/paper.txt':['81','78°','146','72','HS0387','supination','136','63','74','53','Carpenter'],
'lautenschlager2015/a.txt':['79\\.0','92\\.0','28\\.0','32\\.5','70\\.5','63\\.5','43\\.5'],
'bates_falkingham2012/a.txt':['4179','6809','24[ ,]?575','44[ ,]?940'],
'witmer_ridgely2009/paper.txt':['essentially horizontal','18050'],
'razzolini2017_megalosauripus/PMC5513421.1.txt':['4\\.9','WAP','pace angulation','km/h'],
'nmgs48_copper_ridge/paper.txt':['190','100 cm','42','28 cm','Salt Wash','trackway is'],
'mccrea2014_tyrannosaur_tracks/PMC4108409.1.txt':['3\\.46','117','6\\.40|6\\.4','8\\.50|8\\.5','inward'],
'vanbijlert2021/PMC8059583.1.txt':['1\\.28','0\\.66'],
'bishop2021_tail/PMC8457660.1.txt':['angular momentum','lateroflexion'],
'milner2009/PMC2645690.1.txt':['ischial callosity','134','31 cm','25 cm|shuffl'],
'grossi2014_chicken_tails/PMC3915051.1.txt':['femur','15\\.4','43\\.7','138\\.7','152\\.4'],
'manafzadeh2021/PMC7896293.1.txt':['75','middle|central'],
'cobley2013_ostrich_neck/PMC3743800.1.txt':['25\\.6','15\\.6','19\\.6'],
'bishop2017_stepwidth/a.txt':['step width','hip height','0\\.05|5%|10%'],
'sellers2007/page.txt':['Allosaurus','9\\.4'],
'kambic2017_mv/a.txt':['162','176','116'],
'foster_lockley2006_morrison_tracks/paper.txt':['Howe','may represent Allosaurus|Allosaurus'],
}
for f,L in C.items():
    t=open(P+f,errors='replace').read().replace('\u00a0',' ').replace('\u2009',' ')
    lines=t.split('\n'); print('##',f)
    for s in L:
        m=re.search(s,t)
        if not m: print('   MISSING',s); continue
        a=max(0,m.start()-70); print('   ',s,'->',re.sub(r'\s+',' ',t[a:m.end()+70]))

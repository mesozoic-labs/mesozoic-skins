# helpers for the merged pack: one set of source keys, one set of vertebra names, check labels
import json, re, copy, math
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
KEY={'mallison2010':'ML10','mallison2011':'ML11','Mallison2011':'ML11','mallison2014':'ML14','brassey2015':'B15','dempsey2025':'D25','senter2010':'S10','maidment2015':'M15','Maidment2015':'M15','gilmore1914':'G14','Gilmore1914':'G14','lautenschlager2016':'L16','Lautenschlager2016':'L16','project_model':'MODEL','castanera2024':'Castanera2024','depolo2020':'dePolo2020','reichel2010':'Reichel2010','guillaume2022':'Guillaume2022','mateus2011':'Mateus2011'}
RK=re.compile(r'(?<![\w/.\-])('+'|'.join(sorted(KEY,key=len,reverse=True))+r')(?![\w/\-]|\.\w)')
def text(s, vert=True):
    """source keys and vertebra names brought to one form (never inside file paths)"""
    if '/papers/' in s and ' ' not in s: return s
    s=RK.sub(lambda m: KEY[m.group(1)],s)
    if vert:
        s=re.sub(r'(?<![\w/\-])CV(\d)',r'C\1',s); s=re.sub(r'(?<![\w/\-])CD(\d)',r'Cd\1',s)
    s=s.replace('CV neck, D back, CD tail','C neck, D back, Cd tail')
    return s
def walk(o, skip=('id','path','local_path','url_opened','doi')):
    if isinstance(o,str): return text(o)
    if isinstance(o,list): return [walk(x,skip) for x in o]
    if isinstance(o,dict): return {k:(v if k in skip else walk(v,skip)) for k,v in o.items()}
    return o
def r3(x): 
    if isinstance(x,float): return round(x,4)
    if isinstance(x,(list,tuple)): return [r3(v) for v in x]
    if isinstance(x,dict): return {k:r3(v) for k,v in x.items()}
    return x
HEADFIX={2.50:dict(top=1.312),2.56:dict(top=1.277),2.62:dict(top=1.248)}   # second check: a neck spine stood 8 mm out behind the skull, the brow lay bare
def load(n):
    d=json.load(open(B+n))
    if n=='work_check/fixed.json':
        for q in d['rec']['head_stations']: q.update(HEADFIX.get(round(q['x'],2),{}))
    return d
def meas(id,what,value,unit,specimen,source,where,status,how,note='',check='confirmed',check_note='added by the checker, who read or measured it himself'):
    return dict(id=id,what=what,value=value,unit=unit,specimen=specimen,source=source,where=where,status=status,how=how,note=note,check=check,check_note=check_note)

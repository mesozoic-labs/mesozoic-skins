"""Every text in double quotes in movement.json is searched in the texts of the downloaded papers (own code; the papers are only read)."""
import json,re,os,html,sys
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
norm=lambda t: re.sub(r'[^a-z0-9]+','',html.unescape(t).lower().replace('ﬁ','fi').replace('ﬂ','fl'))
T={}
for d,_,fs in os.walk(R+'papers'):
    for f in fs:
        p=os.path.join(d,f)
        if f.lower().endswith(('.txt','.xml','.html','.htm','.md','.json')) and os.path.getsize(p)<3e7:
            t=open(p,errors='ignore').read(); t=re.sub(r'(?s)<(script|style).*?</\1>',' ',t); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'-\s*\n\s*','',t); T[os.path.relpath(p,R+'papers')]=norm(t)
print(len(T),'texts')
d=json.load(open(R+'movement.json')); seen=set(); miss=[]
def walk(o,where):
    if isinstance(o,dict):
        for k,v in o.items(): walk(v,where+'/'+(o.get('id') or o.get('topic') or k if k in('statement','note','value','how','evidence','why','a','b','use','published','reason') else k))
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,where)
    elif isinstance(o,str):
        for q in re.findall(r'"([^"]{12,})"',o):
            n=norm(q)
            if n in seen: continue
            seen.add(n); hit=[k for k,t in T.items() if n in t]; 
            print(('OK   ' if hit else 'MISS ')+q[:150],'|',where[-70:],'|',hit[:2])
walk({k:v for k,v in d.items() if k!='recommendation'},''); walk(d['recommendation'],'rec')

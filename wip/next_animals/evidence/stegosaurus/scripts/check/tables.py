"""Independent reading of Tables 1-5 of Maidment et al. 2015 against skeleton.json."""
import re, json, sys
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
L=open(B+'papers/maidment2015/paper.txt').read().split('\n')
d=json.load(open(B+'skeleton.json'))
M={m['id']:m for m in d['measurements'] if m['source']=='M15'}
got={}
# Table 1 by column position; headers differ slightly between the two halves
def t1(start,end,cols):
    for l in L[start:end]:
        m=re.match(r'\s*(Atlas|Axis|CV\d+|D\d+|CD\d+)\b',l)
        if not m: continue
        name=m.group(1)
        for n in re.finditer(r'\S+',l[m.end():]):
            c=n.start()+m.end()
            k=min(range(len(cols)),key=lambda i:abs(cols[i]-c))
            got[(name,k)]=float(n.group())
K=['centrum length','anterior facet width','anterior facet height','posterior facet width','posterior facet height','neural canal width (measured posteriorly)','neural canal height (measured posteriorly)','neural arch height']
s=[i for i,l in enumerate(L) if l.startswith('Table 1')]
t1(s[0],s[0]+62,[12,27,43,59,75,97,122,147])
t1(s[1],s[1]+20,[15,32,46,62,80,103,130,151])
bad=0;n=0
seen=set()
for (name,k),v in got.items():
    w=f'{name}, {K[k]}'
    hit=[m for m in M.values() if m['where']=='Table 1' and m['what']==w]
    if len(hit)!=1: print('MISSING',w,v,len(hit)); bad+=1; continue
    seen.add(hit[0]['id'])
    n+=1
    if float(hit[0]['value'])!=v: print('DIFF',w,v,hit[0]['value']); bad+=1
extra=[m['what'] for m in M.values() if m['where']=='Table 1' and m['id'] not in seen]
print('Table 1 cells in the paper',len(got),'matched',n,'bad',bad,'extra in json',extra)

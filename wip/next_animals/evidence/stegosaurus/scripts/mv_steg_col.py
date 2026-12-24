import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import re; from mv_xlsx_steg import sheets
f=sys.argv[1]; want=sys.argv[2:] 
def s(x):
    try: return '%.5g'%float(x)
    except: return x
for n,rows in sheets(f):
    if want and not any(w.lower() in n.lower() for w in want): continue
    # header row column for Stegosaurus
    head=[(k,c) for k,r in enumerate(rows) for c,v in r.items() if re.search('stegosaur',v or '',re.I)]
    if not head: continue
    print('=====',n)
    if len({c for k,c in head})==1 and head[0][1]=='A' and all(k>0 for k,c in head):
        for k,c in head: print({a:s(b) for a,b in rows[0].items()}); print({a:s(b) for a,b in rows[k].items()})
        continue
    k0,c0=head[0]
    for r in rows:
        lab=' '.join(s(r.get(c,'')) for c in ('A','B') if c!=c0)
        if r.get(c0,'')!='' or lab.strip(): print('   ',lab[:90].ljust(60),'|',s(r.get(c0,'')))

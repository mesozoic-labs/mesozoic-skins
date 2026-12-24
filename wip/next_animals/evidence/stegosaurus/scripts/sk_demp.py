import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_xlsx import read
for fn in sys.argv[1:]:
    b=read(fn); print('#####',fn.split('/')[-1],list(b))
    for n,rows in b.items():
        cols=set(); 
        for i,r in rows:
            for c,v in r.items():
                if c!='A' and str(v).strip().lower().startswith('stegosaurus'): cols.add(c)
        out=[]
        for i,r in rows:
            for c in sorted(cols):
                if c in r and 'A' in r: out.append('   %s | %s'%(r['A'][:110],r[c][:12]))
            if 'A' in r and 'stegosaurus' in r['A'].lower(): out.append('   ROW '+' | '.join(str(v)[:60] for v in r.values())[:700])
        if out: print('--',n); print('\n'.join(out))

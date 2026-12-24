# usage: find.py folder regex [regex ...] ; prints context from every text-like file in the paper's folder
import sys,re,os,glob
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/'
d=sys.argv[1]; ks=sys.argv[2:]
fs=[f for f in glob.glob(P+d+'/**/*',recursive=True) if os.path.isfile(f) and f.rsplit('.',1)[-1] in('txt','xml','html','nxml','htm')]
for f in sorted(fs):
    t=open(f,errors='replace').read()
    if not f.endswith('.txt'): t=re.sub(r'<(script|style).*?</\1>',' ',t,flags=re.S); t=re.sub(r'<[^>]+>',' ',t)
    t=' '.join(t.split())
    print('##',f[len(P):],len(t))
    for k in ks:
        ms=list(re.finditer(k,t))
        print('  [%s] %d hits'%(k,len(ms)))
        for m in ms[:3]:
            print('     ...',t[max(0,m.start()-140):m.end()+160])

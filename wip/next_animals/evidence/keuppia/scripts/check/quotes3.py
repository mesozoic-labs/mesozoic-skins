import glob,re
C='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/textcache/'
T={f.split('/')[-1]:open(f).read() for f in glob.glob(C+'*.n')}
def s(p,only='',w=150,b=110):
    k=0
    for f,t in T.items():
        if only and only not in f: continue
        for m in re.finditer(p,t):
            print('  ',f[:60],'|',t[max(0,m.start()-b):m.end()+w]); k+=1
            if k>3: return
    if not k: print('   none for',p)
for p,o in (('opaque','kear1995'),('severalhundredm',''),('hundredsofm','preprint'),('notdeeper','preprint'),('behind','woodward1896_biostor'),('fins','woodward1896_biostor'),('thickest','kier'),('unitedbehind',''),('triangularfin','')):
    print(p,o); s(p,o)

import glob,re
C='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/textcache/'
T={f.split('/')[-1]:open(f).read() for f in glob.glob(C+'*.n')}
def s(p,only='',w=170):
    k=0
    for f,t in T.items():
        if only and only not in f: continue
        for m in re.finditer(p,t):
            print('  ',f[:70],'|',t[max(0,m.start()-60):m.end()+w]); k+=1
            if k>4: return
    if not k: print('   none for',p)
for p,o in (('unitedbeh',''),('notunited','woodward'),('roundwrinkled',''),('wrinkled','woodward'),('biserialoral',''),('finssubterminal',''),('basalfincart',''),('fincartilagepresent',''),('fleshofallo',''),('alloteuthissepiola',''),('thickestat','kier1989'),('taper','kier1989'),('severalhundred','maksoud'),('hundredmet','maksoud'),('presumedfin','')):
    print(p); s(p,o)

"""Searches the finished files for values that the check has replaced. Prints every place with its context; a mention as "was ..." is fine."""
import sys, re, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
PAT=[r'1,?600 kg',r'1,?500 (to|-) 2,?060',r'2,?060',r'1\.805\b',r'\b0?\.384\b',r'5\.56 m',r'\b(490|487|470|466)\b',r'\b90 mm\b',r'380 x 285',r'330 x 285',r'\b(177|180) x 270',r'205 x 300',r'187(\.5)?\b',r'\b131 deg',r'\b40 up\b',r'1\.507\b',r'0\.436\b',r'too short',r'21[05] mm',r'210 to 215',r'plate shifted',r'standing_bones_sophie',r'Cd36\b',r'25 deg.*Chasmo|Chasmo.*25 deg',r'none anywhere else',r'not opened',r'could not be opened',r'2\.4 to 2\.9',r'1\.56 t',r'\b166\b',r'\b136\b',r'0\.383\b',r'\b1\.25\b',r'one down',r'7\.5 per cent|0\.075']
def strings(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from strings(v,p+'/'+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from strings(v,p+'/%d'%i)
    else: yield p,o
if __name__=='__main__':
    f=sys.argv[1] if len(sys.argv)>1 else B+'evidence.json'; keep=re.compile(sys.argv[2]) if len(sys.argv)>2 else None
    if f.endswith('.json'): L=[(p,s if isinstance(s,str) else repr(s)) for p,s in strings(json.load(open(f))) if '/outlines/' not in p or not re.search(r'/points/',p)]
    else: L=[('line %d'%i,s.rstrip()) for i,s in enumerate(open(f),1)]
    for q in PAT:
        r=re.compile(q); hits=[]
        for p,s in L:
            if re.search(r'^/recommendation/(limb|body|head|spine|training|project)',p) and not isinstance(s,str): continue
            m=r.search(s)
            if m and (keep is None or keep.search(p)): hits.append((p,s[max(0,m.start()-70):m.end()+60].replace('\n',' ')))
        print('==',q,len(hits)); 
        for h in hits[:14]: print('   ',h[0][:90],'|',h[1])

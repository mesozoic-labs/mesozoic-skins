"""Search every quoted phrase of the three files in the text of the local copies of the papers. Data only, no code from the downloads is run."""
import json, re, os, glob, subprocess, unicodedata, sys
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/'
def norm(t):
    t=unicodedata.normalize('NFKD',t); t=''.join(c for c in t if not unicodedata.combining(c)); t=re.sub(r'-\s*\n\s*','',t); t=re.sub(r'<[^>]+>',' ',t)
    return re.sub(r'[^a-z0-9]+','',t.lower())
cache=K+'keuppia/work_check/textcache'; os.makedirs(cache,exist_ok=True); T={}
fs=[f for d in ('keuppia/papers','nanaimoteuthis/papers') for f in glob.glob(K+d+'/**/*',recursive=True) if f.lower().endswith(('.pdf','.txt','.xml','.html','.htm','.nxml')) and os.path.getsize(f)<60e6]
for f in fs:
    c=cache+'/'+re.sub(r'[^A-Za-z0-9]+','_',f[len(K):])+'.n'
    if not os.path.exists(c):
        if f.lower().endswith('.pdf'):
            try: t=subprocess.run(['pdftotext','-q',f,'-'],capture_output=True,timeout=50).stdout.decode('utf8','replace')
            except Exception: t=''
        else: t=open(f,errors='replace').read()
        open(c,'w').write(norm(t))
    T[f]=open(c).read()
print(len(fs),'files',sum(len(v) for v in T.values())//1000,'k letters')
miss=[]; n=0
for name in ('fossils','surface','movement'):
    d=json.load(open(K+'keuppia/'+name+'.json'))
    for sec in ('measurements','statements','conflicts'):
        for i,s in enumerate(d[sec]):
            txt=' '.join(str(s.get(k,'')) for k in ('statement','evidence','one','other','why','note','how','what'))
            for q in re.findall(r'"([^"]{6,400})"',txt):
                for part in re.split(r'\.\.\.|…|\[[^\]]*\]',q):
                    p=norm(part)
                    if len(p)<8: continue
                    n+=1
                    hit=[f for f,t in T.items() if p in t]
                    if not hit: miss.append((name,sec,s.get('id',i),part.strip()))
print(n,'phrases,',len(miss),'not found literally')
for m in miss: print(m)

"""For every record called "measured": do its numbers stand in the text of its source?"""
import json, os, re, glob, subprocess
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=json.load(open(K+'surface.json')); src={s['id']:s for s in d['sources']}
cache={}
def text(sid):
    if sid in cache: return cache[sid]
    p=src[sid]['local_path'] or ''; t=''
    fs=[]
    if os.path.isdir(p): fs=glob.glob(p+'/**/*',recursive=True)
    elif p: fs=glob.glob(os.path.dirname(p)+'/*')
    for f in fs:
        if f.endswith(('.txt','.xml','.html','.htm')) and os.path.getsize(f)<8e6: t+=open(f,errors='ignore').read()+'\n'
        elif f.endswith('.pdf'):
            try: t+=subprocess.run(['pdftotext',f,'-'],capture_output=True,timeout=40).stdout.decode(errors='ignore')
            except Exception: pass
    t=re.sub(r'<[^>]+>',' ',t); t=t.replace('\u2009',' ').replace('\u00a0',' ').replace('·','.'); cache[sid]=t; return t
def nums(x):
    if isinstance(x,bool): return []
    if isinstance(x,(int,float)): return [x]
    if isinstance(x,str): return [float(a) for a in re.findall(r'\d+(?:\.\d+)?',x)]
    if isinstance(x,list): return [b for a in x for b in nums(a)]
    if isinstance(x,dict): return [b for a in x.values() for b in nums(a)]
    return []
for m in d['measurements']:
    if m['status']!='measured': continue
    miss=[]
    T=' '.join(text(q) for q in m['source'].split('; '))
    for n in nums(m['value']):
        forms={('%g'%n),('%.1f'%n),('%.2f'%n),('%g'%(n*1000)),('%g'%(n*100)),('%g'%(n*10)),('%g'%(n/1000)),('%.3f'%n)}
        if not any(re.search(r'(?<![\d.])'+re.escape(f)+r'(?![\d])',T) for f in forms): miss.append(n)
    print(('MISS %s'%miss if miss else 'ok'),'|',m['id'],'|',m['source'],'|',len(T),'|',str(m['value'])[:110],'|',m['how'][:110])

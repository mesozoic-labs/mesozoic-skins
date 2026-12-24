import json,re,os,collections
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; E=json.load(open(P+'evidence.json'))
print('--- "measured" inside the recommendation')
def walk(o,p=''):
    if isinstance(o,dict):
        if o.get('label')=='measured' or o.get('status')=='measured': print('  ',p,'|',json.dumps({k:v for k,v in o.items() if k in('value','why','source')},ensure_ascii=False)[:170])
        for k,v in o.items(): walk(v,p+'/'+str(k))
    elif isinstance(o,list):
        if 'measured' in [x for x in o if isinstance(x,str)]: print('  ',p,'|',json.dumps(o,ensure_ascii=False)[:170])
        for i,v in enumerate(o): walk(v,p+f'[{i}]')
walk(E['recommendation'])
print('--- old numbers')
pat=re.compile(r'(36\.9|\b118\b|\b236\b|117 suckers|19 mm long|37 mm wide|span 37|18\.8 x|19 x 10|14 x 11|9 to 11 mm|x0\.8\b|swapped|17\.5 %|\b173\b|0\.173|0\.16 kg|160 g|0\.239|surface\.json|fossils\.json|movement\.json|41\.2|113\.6|76\.5|176\.8|status_of|basis)')
def w2(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in('before_check',): continue
            w2(v,p+'/'+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): w2(v,p+f'[{i}]')
    elif isinstance(o,str):
        for m in pat.finditer(o): print('  ',p[:90],'|',o[max(0,m.start()-70):m.end()+70].replace('\n',' '))
w2({k:v for k,v in E.items()})
print('--- missing files')
for f in E['figures']:
    if not os.path.exists(f['path']): print('  figure',f['path'])
for s in E['sources']:
    lp=s.get('local_path')
    if lp and not os.path.exists(lp if lp.startswith('/') else P+lp): print('  source',s['id'],lp)
    if s.get('opened')=='full text' and not lp: print('  no local path:',s['id'])
ids={s['id'] for s in E['sources']}; miss=collections.Counter()
for m in E['measurements']:
    for t in re.split(r'[;,]| and ',str(m['source'])):
        t=t.strip().split(' ')[0]
        if t and t not in ids: miss[t]+=1
print('--- source ids without entry',dict(miss))
d=collections.Counter(m['id'] for m in E['measurements']); print('double ids',[k for k,v in d.items() if v>1])

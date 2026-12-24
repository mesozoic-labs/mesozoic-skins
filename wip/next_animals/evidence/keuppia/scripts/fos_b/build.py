"""Puts fossils.json together and checks it."""
import sys,json,os,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/fos_b')
import part_meas,part_sources,part_statements,part_living,part_recommend,part_outlines,part_specimens
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    if hasattr(x,'item'): x=x.item()
    if isinstance(x,float): assert math.isfinite(x); return round(x,4)
    return x
D=dict(about=part_sources.about,specimens=part_specimens.SP,measurements=part_meas.M,outlines=part_outlines.OUT,statements=part_statements.S,
 living_octopuses=dict(single_animals=part_living.R,groups=part_living.groups,how_to_read='mm and g; over_ML = share of the mantle length; preserved museum animals unless said otherwise'),
 model_comparison=dict(difference='model minus evidence; percent of the evidence',evidence='recommended living value where the row says estimated or chosen, the fossil where it says measured',rows=part_recommend.C),
 recommendation=part_recommend.R,conflicts=part_statements.C,not_found=part_statements.N,sources=part_sources.sources,figures=part_sources.figures)
D=clean(D); out=K+'fossils.json'; tmp=out+'.part'
json.dump(D,open(tmp,'w'),indent=1,ensure_ascii=False); os.replace(tmp,out)
# ---- checks
D=json.load(open(out)); ids={s['id'] for s in D['sources']}; bad=[]
for m in D['measurements']:
    if m['status'] not in ('measured','estimated','chosen'): bad.append(('status',m['id']))
    for s in m['source'].split(' + '):
        if s not in ids: bad.append(('source',m['id'],s))
if len({m['id'] for m in D['measurements']})!=len(D['measurements']): bad.append('double ids')
for n,o in D['outlines'].items():
    if o['status'] not in ('measured','estimated','chosen'): bad.append(n)
    for s in o['source'].split(' + '):
        if s not in ids: bad.append(('outline source',n,s))
for s in D['statements']:
    if s['status'] not in ('measured','estimated','chosen'): bad.append(s['topic'])
    for q in s['source'].replace('second-hand ','').replace(';',',').split(','):
        if q.strip() not in ids: bad.append(('statement source',s['topic'],q))
for f in D['figures']:
    if not os.path.exists(f['path']): bad.append(('figure missing',f['path']))
for a in D['living_octopuses']['single_animals']:
    if a['source'] not in ids: bad.append(('living source',a['species'],a['source']))
for s in D['sources']:
    if s['local_path'] and not os.path.exists(s['local_path']): bad.append(('path missing',s['id'],s['local_path']))
def walk(x,p=''):
    if isinstance(x,dict):
        if 'status' in x and x['status'] not in ('measured','estimated','chosen'): bad.append(('status at',p,x['status']))
        for k,v in x.items(): walk(v,p+'/'+k)
    elif isinstance(x,list): [walk(v,p+f'[{i}]') for i,v in enumerate(x)]
walk(D['recommendation'],'recommendation')
print(os.path.getsize(out)//1024,'kB',{k:len(v) for k,v in D.items()}); print('problems:',bad)

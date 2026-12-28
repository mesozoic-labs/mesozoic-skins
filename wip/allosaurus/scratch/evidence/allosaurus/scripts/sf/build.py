import sys,glob,importlib,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'part_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
d=dict(about=dict(part='surface',animal='Allosaurus fragilis (default individual USNM 4734)',units='mm, degrees and sRGB 0 to 1 unless stated',words='measured = read in an opened source or measured on a scaled figure or scan; estimated = scaled or computed; chosen = no evidence settles it'),measurements=base.M,outlines=base.OUT,statements=base.S,sources=base.SRC,figures=base.FIG,not_found=base.NF,conflicts=base.CON,recommendation=base.REC)
ids=[x['id'] for x in base.M]; assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
known={x['id'] for x in base.SRC}
for x in base.M:
    assert x['status'] in ('measured','estimated','chosen'),x
    for k in str(x['source']).split(','): 
        if k.strip() and k.strip() not in known: print('unknown source',k,'in',x['id'])
for x in base.S:
    assert x['status'] in ('measured','estimated','chosen'),x
    for k in str(x['source']).split(','):
        if k.strip() and k.strip() not in known: print('unknown source',k,'in statement',x['topic'])
for x in base.FIG:
    if not os.path.exists(x['path']): print('missing figure',x['path'])
json.dump(d,open(base.B+'surface.json.tmp','w'),ensure_ascii=False,indent=1); json.load(open(base.B+'surface.json.tmp')); os.replace(base.B+'surface.json.tmp',base.B+'surface.json')
print('written',os.path.getsize(base.B+'surface.json'),{k:len(v) for k,v in d.items() if hasattr(v,'__len__')})

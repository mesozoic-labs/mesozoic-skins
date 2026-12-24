import sys,zipfile,re
from xml.etree import ElementTree as T
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def dump(f,maxr=400):
    z=zipfile.ZipFile(f); ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in T.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si'): ss.append(''.join(t.text or '' for t in si.iter(ns+'t')))
    wb=T.fromstring(z.read('xl/workbook.xml')); names=[s.get('name') for s in wb.iter(ns+'sheet')]
    for i,n in enumerate(sorted([x for x in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml',x)],key=lambda x:int(re.findall(r'\d+',x)[0]))):
        print('=== sheet',names[i] if i<len(names) else n); k=0
        for r in T.fromstring(z.read(n)).iter(ns+'row'):
            c=[]
            for x in r.iter(ns+'c'):
                v=x.find(ns+'v'); t=x.get('t'); a=re.sub(r'\d','',x.get('r') or '')
                if t=='s' and v is not None: v=ss[int(v.text)]
                elif t=='inlineStr': v=''.join(q.text or '' for q in x.iter(ns+'t'))
                else: v=v.text if v is not None else ''
                if v and re.match(r'^-?\d+\.\d{4,}$',v): v='%.3f'%float(v)
                if v: c.append(a+':'+v.replace('\n',' '))
            if c: print(r.get('r'),' | '.join(c)); k+=1
            if k>=maxr: print('...'); break
for f in sys.argv[1:]: print('#####',f); dump(f)

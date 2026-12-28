# print columns A (label) and given columns of chosen sheets
import sys,re,zipfile
import xml.etree.ElementTree as ET
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
f,pat,cols=sys.argv[1:4]; cols=cols.split(',')
z=zipfile.ZipFile(f); ss=[]
for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(N+'si'): ss.append(''.join(t.text or '' for t in si.iter(N+'t')))
names=[s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).iter(N+'sheet')]
for k,nm in enumerate(names,1):
    if not re.search(pat,nm): continue
    rows={}
    for c in ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%k)).iter(N+'c'):
        v=c.find(N+'v')
        if v is None: continue
        t=ss[int(v.text)] if c.get('t')=='s' else v.text
        m=re.match(r'([A-Z]+)(\d+)',c.get('r')); rows.setdefault(int(m.group(2)),{})[m.group(1)]=t
    print('##',nm)
    for r in sorted(rows):
        print('%3d'%r,' | '.join((rows[r].get(c,'') or '')[:60] for c in cols))

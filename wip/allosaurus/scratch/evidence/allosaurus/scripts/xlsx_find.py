# print, for every sheet of an xlsx, header rows and the rows whose first cells match a pattern, or the column under a matching header
import sys,re,zipfile
import xml.etree.ElementTree as ET
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
f,pat=sys.argv[1:3]
z=zipfile.ZipFile(f); ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(N+'si'): ss.append(''.join(t.text or '' for t in si.iter(N+'t')))
names=[s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).iter(N+'sheet')]
for k,nm in enumerate(names,1):
    p='xl/worksheets/sheet%d.xml'%k
    if p not in z.namelist(): continue
    rows={}
    for c in ET.fromstring(z.read(p)).iter(N+'c'):
        v=c.find(N+'v'); 
        if v is None: continue
        t=ss[int(v.text)] if c.get('t')=='s' else v.text
        m=re.match(r'([A-Z]+)(\d+)',c.get('r')); rows.setdefault(int(m.group(2)),{})[m.group(1)]=t
    hits=[(r,c) for r,d in rows.items() for c,t in d.items() if re.search(pat,t)]
    print('##',nm,'rows',len(rows),'hits',len(hits),hits[:12])
    if '-v' in sys.argv:
        for r,c in hits[:int(sys.argv[sys.argv.index('-v')+1])]:
            print('   row',r,'|'.join('%s=%s'%(a,b[:40]) for a,b in list(rows[r].items())[:40]))
            print('   above', '|'.join('%s=%s'%(a,b[:30]) for a,b in list(rows.get(r-1,{}).items())[:6]))

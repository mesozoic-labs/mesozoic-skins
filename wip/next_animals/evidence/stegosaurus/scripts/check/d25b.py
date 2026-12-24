# checker: find the Stegosaurus column in every sheet of Dempsey et al. 2025, s006, and compare every number of skeleton.json that cites it
import sys, zipfile, re, json
import xml.etree.ElementTree as ET
p=sys.argv[1]; z=zipfile.ZipFile(p); N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
ss=[''.join(t.text or '' for t in si.iter(N+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall(N+'si')]
names=[s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).find(N+'sheets')]
def col(r): 
    n=0
    for ch in re.match('[A-Z]+',r)[0]: n=n*26+ord(ch)-64
    return n
out={}
for i,n in enumerate(names,1):
    f='xl/worksheets/sheet%d.xml'%i
    if f not in z.namelist(): continue
    cells={}
    for c in ET.fromstring(z.read(f)).iter(N+'c'):
        v=c.find(N+'v')
        if v is None: continue
        s=ss[int(v.text)] if c.get('t')=='s' else v.text; m=re.match(r'([A-Z]+)(\d+)',c.get('r')); cells[(int(m[2]),col(c.get('r')))]=s
    st=[k for k,s in cells.items() if 'stegosaurus' in s.lower()]
    out[n]=(cells,st)
    print('##',n,'cells',len(cells),'stego at',[(k,cells[k][:40]) for k in st][:6])
json.dump({n:[{'%d,%d'%k:s for k,s in c.items()},st] for n,(c,st) in out.items()},open(sys.argv[2],'w'))

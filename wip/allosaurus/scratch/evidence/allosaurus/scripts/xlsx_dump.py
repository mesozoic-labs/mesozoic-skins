# minimal xlsx reader (no external module): prints rows matching a pattern
import zipfile,re,sys,html
import xml.etree.ElementTree as ET
fn=sys.argv[1]; pat=re.compile(sys.argv[2],re.I) if len(sys.argv)>2 else None
z=zipfile.ZipFile(fn)
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    r=ET.fromstring(z.read('xl/sharedStrings.xml'))
    for si in r.findall('m:si',ns): ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])))
names=[s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).iter('{%s}sheet'%ns['m'])]
k=0
for n in sorted([x for x in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml',x)],key=lambda s:int(re.findall(r'\d+',s)[0])):
    r=ET.fromstring(z.read(n)); print('###',n,names[k] if k<len(names) else ''); k+=1
    for i,row in enumerate(r.iter('{%s}row'%ns['m'])):
        vals=[]
        for c in row.findall('m:c',ns):
            v=c.find('m:v',ns); t=c.get('t')
            if t=='inlineStr':
                s=''.join(x.text or '' for x in c.iter('{%s}t'%ns['m']))
            else:
                s=v.text if v is not None else ''
                if t=='s' and s!='': s=ss[int(s)]
            vals.append(re.sub(r'\D','',c.get('r')) and c.get('r')+'='+str(s) if s!='' and s is not None else '')
        line=' | '.join(x for x in vals if x)
        if pat is None or i<int(sys.argv[3] if len(sys.argv)>3 else 3) or pat.search(line): print(line[:1500])

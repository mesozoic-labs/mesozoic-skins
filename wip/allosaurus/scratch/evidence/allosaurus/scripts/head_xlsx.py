import sys,re,zipfile
import xml.etree.ElementTree as ET
z=zipfile.ZipFile(sys.argv[1]); pat=sys.argv[2] if len(sys.argv)>2 else None
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns): ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])))
wb=ET.fromstring(z.read('xl/workbook.xml')); names=[s.get('name') for s in wb.find('m:sheets',ns)]
fs=sorted([n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml',n)],key=lambda n:int(re.findall(r'\d+',n)[0]))
for nm,f in zip(names,fs):
    print('=== sheet',nm,f)
    for k,row in enumerate(ET.fromstring(z.read(f)).iter('{%s}row'%ns['m'])):
        c=[]
        for x in row.findall('m:c',ns):
            v=x.find('m:v',ns); t=v.text if v is not None else (''.join(q.text or '' for q in x.iter('{%s}t'%ns['m'])))
            if x.get('t')=='s' and v is not None: t=ss[int(v.text)]
            c.append((t or '')[:60])
        line=' | '.join(c)
        if pat is None or k<3 or re.search(pat,line,re.I): print(k+1,line[:400])

import sys, zipfile, re, json
import xml.etree.ElementTree as ET
p=sys.argv[1]; z=zipfile.ZipFile(p); ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns): ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])))
wb=ET.fromstring(z.read('xl/workbook.xml')); names=[s.get('name') for s in wb.find('m:sheets',ns)]
print(names)
key=sys.argv[2].lower() if len(sys.argv)>2 else 'stego'
for i,n in enumerate(names,1):
    f='xl/worksheets/sheet%d.xml'%i
    if f not in z.namelist(): continue
    rows=[]
    for r in ET.fromstring(z.read(f)).iter('{%s}row'%ns['m']):
        row=[]
        for c in r.findall('m:c',ns):
            v=c.find('m:v',ns); t=c.get('t'); s='' if v is None else (ss[int(v.text)] if t=='s' else v.text); row.append((c.get('r'),s))
        rows.append(row)
    print('=====',n,len(rows))
    for r in rows[:3]: print('   H',[x[1][:28] for x in r][:40])
    for r in rows:
        if any(key in x[1].lower() for x in r): print('   >',r[0][0] if r else '',[x[1][:22] for x in r])

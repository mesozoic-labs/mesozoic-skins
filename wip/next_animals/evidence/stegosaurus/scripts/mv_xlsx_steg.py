import sys,re; sys.argv=[sys.argv[0]]+sys.argv[1:]
import zipfile
import xml.etree.ElementTree as ET
ns={'a':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}; A='{%s}'%ns['a']
def sheets(f):
    z=zipfile.ZipFile(f); ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        r=ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in r.findall('a:si',ns): ss.append(''.join(t.text or '' for t in si.iter(A+'t')))
    wb=ET.fromstring(z.read('xl/workbook.xml')); rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels')); rm={r.get('Id'):r.get('Target') for r in rel}
    for sh in wb.find('a:sheets',ns):
        t=rm[sh.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')].lstrip('/'); t=t if t.startswith('xl/') else 'xl/'+t
        d=ET.fromstring(z.read(t)); rows=[]
        for r in d.iter(A+'row'):
            row={}
            for c in r.findall('a:c',ns):
                v=c.find('a:v',ns); x='' if v is None else (v.text or '')
                if c.get('t')=='s' and x!='': x=ss[int(x)]
                row[re.match(r'[A-Z]+',c.get('r')).group()]=x
            rows.append(row)
        yield sh.get('name'),rows
if __name__=='__main__':
    for f in sys.argv[1:]:
        for n,rows in sheets(f):
            hit=[k for k,r in enumerate(rows) if any(re.search('stegosaur',v or '',re.I) for v in r.values())]
            if hit: print(f[-9:],'|',n,'| rows',len(rows),'| hits',hit[:12])

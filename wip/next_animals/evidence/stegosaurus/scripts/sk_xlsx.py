"""Small xlsx reader (zip + xml, no formulas run). args: file pattern"""
import zipfile,re,sys,html
from xml.etree import ElementTree as ET
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def read(fn):
    z=zipfile.ZipFile(fn); ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns): ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])))
    wb=ET.fromstring(z.read('xl/workbook.xml')); names=[s.get('name') for s in wb.find('m:sheets',ns)]
    rel={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    ids=[s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id') for s in wb.find('m:sheets',ns)]
    out={}
    for n,i in zip(names,ids):
        t=rel[i]; t=t if t.startswith('xl/') else 'xl/'+t.lstrip('/')
        rows=[]
        for r in ET.fromstring(z.read(t)).iter('{%s}row'%ns['m']):
            d={}
            for c in r.findall('m:c',ns):
                col=re.match(r'[A-Z]+',c.get('r')).group(); v=c.find('m:v',ns); 
                if c.get('t')=='s' and v is not None: d[col]=ss[int(v.text)]
                elif c.get('t')=='inlineStr': d[col]=''.join(x.text or '' for x in c.iter('{%s}t'%ns['m']))
                elif v is not None: d[col]=v.text
            rows.append((int(r.get('r')),d))
        out[n]=rows
    return out
if __name__=='__main__':
    for fn in sys.argv[2:]:
        for n,rows in read(fn).items():
            hit=[r for r in rows if any(sys.argv[1].lower() in str(v).lower() for v in r[1].values())]
            if hit:
                print('==',fn.split('/')[-1],'|',n,'|',len(rows),'rows'); 
                for r in rows[:3]: print('  H',r[0],list(r[1].items())[:40])
                for r in hit[:12]: print('   ',r[0],list(r[1].items())[:60])

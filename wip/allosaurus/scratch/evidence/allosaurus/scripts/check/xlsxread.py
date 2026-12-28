"""read an xlsx without other libraries: python -I xlsxread.py file [sheet number|list] [needle ...]"""
import sys, zipfile, re
import xml.etree.ElementTree as ET
N={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def load(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',N):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%N['m'])))
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    names=[s.get('name') for s in wb.find('m:sheets',N)]
    rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    rid={r.get('Id'):r.get('Target') for r in rels}
    out=[]
    for s in wb.find('m:sheets',N):
        t=rid[s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]
        p='xl/'+t.lstrip('/').replace('xl/','')
        rows=[]
        for r in ET.fromstring(z.read(p)).iter('{%s}row'%N['m']):
            row={}
            for c in r.findall('m:c',N):
                col=re.match(r'[A-Z]+',c.get('r')).group()
                v=c.find('m:v',N); isv=c.find('m:is',N)
                if v is not None:
                    row[col]=ss[int(v.text)] if c.get('t')=='s' else v.text
                elif isv is not None:
                    row[col]=''.join(t.text or '' for t in isv.iter('{%s}t'%N['m']))
            rows.append((int(r.get('r')),row))
        out.append((s.get('name'),rows))
    return out
if __name__=='__main__':
    d=load(sys.argv[1])
    if len(sys.argv)<3 or sys.argv[2]=='list':
        for i,(n,r) in enumerate(d): print(i,n,len(r))
    else:
        sh=sys.argv[2]; needles=sys.argv[3:]
        for i,(n,rows) in enumerate(d):
            if sh!='all' and str(i)!=sh: continue
            for k,r in rows:
                t=' | '.join(f'{c}={v}' for c,v in r.items())
                if not needles or any(x.lower() in t.lower() for x in needles):
                    print(i,n,k,t[:900])

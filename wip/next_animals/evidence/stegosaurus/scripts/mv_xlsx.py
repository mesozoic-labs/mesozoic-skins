"""minimal xlsx reader (stdlib): prints sheets, and rows matching a pattern. usage: mv_xlsx.py file [regex] [maxrows]"""
import sys,zipfile,re,html
import xml.etree.ElementTree as ET
f=sys.argv[1]; pat=sys.argv[2] if len(sys.argv)>2 else None; mx=int(sys.argv[3]) if len(sys.argv)>3 else 40
z=zipfile.ZipFile(f); ns={'a':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[]
if 'xl/sharedStrings.xml' in z.namelist():
    r=ET.fromstring(z.read('xl/sharedStrings.xml'))
    for si in r.findall('a:si',ns): ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%ns['a'])))
wb=ET.fromstring(z.read('xl/workbook.xml')); rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
rm={r.get('Id'):r.get('Target') for r in rel}
for sh in wb.find('a:sheets',ns):
    t=rm[sh.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]; t=t.lstrip('/'); t=t if t.startswith('xl/') else 'xl/'+t
    d=ET.fromstring(z.read(t)); rows=[]
    for r in d.iter('{%s}row'%ns['a']):
        row=[]
        for c in r.findall('a:c',ns):
            v=c.find('a:v',ns); x='' if v is None else v.text
            if c.get('t')=='s' and x!='': x=ss[int(x)]
            if c.get('t')=='inlineStr': x=''.join(q.text or '' for q in c.iter('{%s}t'%ns['a']))
            row.append((c.get('r'),x))
        rows.append(row)
    print('### sheet',sh.get('name'),'rows',len(rows))
    n=0
    for k,row in enumerate(rows):
        line=' | '.join('%s=%s'%(a,(b[:14] if re.match(r'^-?\d',b or '') else b)) for a,b in row if b not in('',None))
        if pat is None or re.search(pat,line,re.I) or (k<3 and pat):
            print(line[:1500]); n+=1
            if n>=mx: break

# table of Allosaurus teeth from the supplement of Lei et al. 2023 (PeerJ 16327) by position
import sys,re,zipfile
import xml.etree.ElementTree as ET
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
f=B+'papers/peerj16327/peerj-11-16327-s004.xlsx'
z=zipfile.ZipFile(f); ns={'a':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[''.join(t.text or '' for t in si.iter('{%s}t'%ns['a'])) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
R=[]
for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter('{%s}row'%ns['a']):
    d={}
    for c in r:
        v=c.find('a:v',ns); col=re.match(r'[A-Z]+',c.get('r')).group()
        if v is not None: d[col]=ss[int(v.text)] if c.get('t')=='s' else v.text
    R.append(d)
hdr=R[0]; 
if __name__=='__main__':
    print({k:v for k,v in hdr.items()}); print({k:v[:40] for k,v in R[2].items()})
    inv={v:k for k,v in hdr.items()}
    cnt={}
    for d in R[3:]:
        t=' '.join(str(d.get(k,'')) for k in ('B','C'))
        if 'llosaur' in t or 'aurophag' in t:
            cnt.setdefault((d.get('D','')[:30],d.get('F','')),[]).append(d)
    for k,v in cnt.items(): print(k,len(v),[ (x.get('E') or '')[:12] for x in v][:24])

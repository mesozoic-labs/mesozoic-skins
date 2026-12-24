"""Print the text and tables of a .docx that sits inside a downloaded zip (read only, nothing executed)."""
import zipfile,sys,io,re
import xml.etree.ElementTree as ET
z=zipfile.ZipFile(sys.argv[1]); n=[i for i in z.namelist() if i.endswith('.docx')][0]
d=zipfile.ZipFile(io.BytesIO(z.read(n))); W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
r=ET.fromstring(d.read('word/document.xml')); b=r.find(W+'body')
def t(e): return ''.join((x.text or '') if x.tag==W+'t' else ('\t' if x.tag==W+'tab' else '') for x in e.iter())
for e in b:
    if e.tag==W+'p':
        s=t(e).strip()
        if s: print(s)
    elif e.tag==W+'tbl':
        print('--- table')
        for row in e.iter(W+'tr'): print(' | '.join(t(c).strip() for c in row.findall(W+'tc')))
        print('--- end')
print([i.filename for i in d.infolist() if 'media' in i.filename])

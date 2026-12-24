import sys,re
from xml.etree import ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; A='{http://schemas.openxmlformats.org/drawingml/2006/main}'; R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
d=sys.argv[1]; rel={r.get('Id'):r.get('Target') for r in ET.parse(d+'/word/_rels/document.xml.rels').getroot()}
for p in ET.parse(d+'/word/document.xml').getroot().iter(W+'p'):
    t=''.join(x.text or '' for x in p.iter(W+'t')); im=[rel.get(b.get(R+'embed')) for b in p.iter(A+'blip')]
    if t.strip() or im: print(('[%s] '%','.join(map(str,im)) if im else '')+t)

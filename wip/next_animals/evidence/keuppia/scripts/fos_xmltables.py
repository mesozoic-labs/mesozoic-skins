"""Print the tables of a JATS xml as tab separated text (handles rowspan/colspan). usage: fos_xmltables.py file.xml [table number]"""
import sys,re
import xml.etree.ElementTree as ET
t=ET.parse(sys.argv[1]).getroot(); want=int(sys.argv[2]) if len(sys.argv)>2 else None
def txt(e): return re.sub(r'\s+',' ',''.join(e.itertext())).strip()
for i,w in enumerate(t.iter('table-wrap'),1):
    if want and i!=want: continue
    cap=w.find('caption'); lab=w.find('label'); print('#####',i,txt(lab) if lab is not None else '', txt(cap)[:300] if cap is not None else '')
    for tab in w.iter('table'):
        grid={}; r=0
        for tr in tab.iter('tr'):
            c=0
            for td in tr:
                if td.tag not in('td','th'): continue
                while (r,c) in grid: c+=1
                rs=int(td.get('rowspan') or 1); cs=int(td.get('colspan') or 1)
                for a in range(rs):
                    for b in range(cs): grid[(r+a,c+b)]=txt(td) if (a==0 and b==0) else ('' if a==0 else '"')
                c+=cs
            r+=1
        R=max(k[0] for k in grid)+1; C=max(k[1] for k in grid)+1
        for a in range(R): print('\t'.join(grid.get((a,b),'') for b in range(C)))
    for f in w.iter('table-wrap-foot'): print('foot:',txt(f)[:900])

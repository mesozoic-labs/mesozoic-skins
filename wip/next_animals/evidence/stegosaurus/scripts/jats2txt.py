import sys,re
import xml.etree.ElementTree as ET
src,dst=sys.argv[1:3]
r=ET.parse(src).getroot()
out=[]
def norm(s): return re.sub(r'\s+',' ',s).strip()
def cell(e): return norm(''.join(e.itertext()))
def walk(e,depth=0):
    tag=e.tag.split('}')[-1]
    if tag in ('title','article-title'):
        out.append('\n'+'#'*min(6,depth+1)+' '+cell(e)); return
    if tag in ('p',):
        # tables / figs nested inside p
        out.append(cell_no_float(e))
        for c in e.iter():
            t=c.tag.split('}')[-1]
            if t in('table-wrap','fig','supplementary-material') : pass
        return
    if tag=='table-wrap':
        out.append('\n[TABLE] '+' '.join(cell(x) for x in e if x.tag in('label','caption')))
        for tr in e.iter('tr'):
            out.append(' | '.join(cell(c) for c in tr))
        for f in e.iter('table-wrap-foot'): out.append('FOOT '+cell(f))
        return
    if tag=='fig':
        out.append('\n[FIG] '+' '.join(cell(x) for x in e if x.tag in('label','caption'))); return
    if tag=='ref':
        out.append('REF '+cell(e)); return
    for c in e: walk(c,depth+(1 if tag=='sec' else 0))
def cell_no_float(e): return cell(e)
walk(r)
open(dst,'w').write('\n'.join(out))
print(len(out),'blocks')

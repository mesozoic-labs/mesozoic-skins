import sys,re
from lxml import etree
def txt(e):
    out=[]
    def rec(n):
        if not isinstance(n.tag,str):
            if n.tail: out.append(n.tail)
            return
        t=etree.QName(n).localname
        if t in('sec','p','title','table-wrap','fig','caption','tr','abstract','ref','disp-formula','article-title','label','list-item'): out.append('\n')
        if t=='fig': out.append('[FIG '+(n.get('id') or '')+'] ')
        if t=='table-wrap': out.append('[TABLE '+(n.get('id') or '')+'] ')
        if t=='graphic':
            out.append('[GRAPHIC '+str(n.get('{http://www.w3.org/1999/xlink}href'))+']')
        if t=='supplementary-material': out.append('\n[SUPP] ')
        if t in('media',): out.append('[MEDIA '+str(n.get('{http://www.w3.org/1999/xlink}href'))+']')
        if t in('td','th'): out.append(' | ')
        if n.text: out.append(n.text)
        for c in n: rec(c)
        if t in('tr',): out.append('\n')
        if t in('p','title'): out.append('\n')
        if n.tail: out.append(n.tail)
    rec(e)
    s=''.join(out)
    s=re.sub(r'[ \t]+',' ',s); s=re.sub(r'\n\s*\n+','\n',s)
    return s
p=etree.XMLParser(resolve_entities=False,no_network=True,huge_tree=True,recover=True)
for f in sys.argv[1:]:
    t=etree.parse(f,p)
    o=f.rsplit('.',1)[0]+'.txt'
    open(o,'w').write(txt(t.getroot()))
    print(o,len(open(o).read()))

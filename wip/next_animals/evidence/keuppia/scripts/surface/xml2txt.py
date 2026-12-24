"""xml2txt.py in.xml out.txt : JATS full text (Europe PMC) to plain text with sections, tables and figure captions."""
import re, sys, html
import xml.etree.ElementTree as ET
src, dst = sys.argv[1:3]
raw = open(src, encoding='utf-8', errors='ignore').read()
raw = re.sub(r'<!DOCTYPE[^>]*>', '', raw)
root = ET.fromstring(raw)
out = []
def txt(e):
    return re.sub(r'\s+', ' ', ''.join(e.itertext())).strip()
def walk(e, depth=0):
    tag = e.tag.split('}')[-1]
    if tag in ('title',):
        out.append('\n' + '#' * min(depth, 6) + ' ' + txt(e)); return
    if tag == 'p':
        out.append(txt(e)); 
        return
    if tag == 'table-wrap':
        lab = e.find('label'); cap = e.find('caption')
        out.append('\n[TABLE] ' + (txt(lab) if lab is not None else '') + ' ' + (txt(cap) if cap is not None else ''))
        for tr in e.iter('tr'):
            out.append(' | '.join(txt(c) for c in tr if c.tag in ('td', 'th')))
        for f in e.iter('table-wrap-foot'):
            out.append('[foot] ' + txt(f))
        return
    if tag in ('fig',):
        lab = e.find('label'); cap = e.find('caption')
        g = [x.attrib.get('{http://www.w3.org/1999/xlink}href', '') for x in e.iter('graphic')]
        out.append('\n[FIG] ' + (txt(lab) if lab is not None else '') + ' ' + (txt(cap) if cap is not None else '') + ' {' + ','.join(g) + '}')
        return
    if tag in ('ref-list',):
        out.append('\n# References')
        for r in e.iter('ref'):
            out.append('- ' + txt(r))
        return
    for c in e:
        walk(c, depth + 1)
for part in ('front', 'body', 'back', 'floats-group'):
    for e in root.iter(part):
        walk(e, 0)
        break
open(dst, 'w').write('\n'.join(out))
print(dst, len('\n'.join(out)))

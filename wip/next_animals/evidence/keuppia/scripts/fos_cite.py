"""Print citation and licence of downloaded JATS files."""
import sys,re
import xml.etree.ElementTree as ET
def t(e): return re.sub(r'\s+',' ',''.join(e.itertext())).strip() if e is not None else ''
for f in sys.argv[1:]:
    try: r=ET.parse(f).getroot()
    except Exception as x: print(f,repr(x)); continue
    a=r if r.tag=='article' else r.find('.//article'); 
    if a is None: print(f,'no article',r.tag); continue
    m=a.find('.//article-meta'); g=lambda p: t(m.find(p))
    au=[t(n.find('surname'))+' '+t(n.find('given-names')) for n in m.findall(".//contrib[@contrib-type='author']/name")]
    print(f.split('papers/')[-1],'|',', '.join(au[:8]),'|',g('.//pub-date/year'),'|',g('.//article-title'),'|',t(a.find('.//journal-title')),g('volume'),g('issue'),g('fpage'),g('lpage'),g('elocation-id'),'| doi',[t(x) for x in m.findall('article-id') if x.get('pub-id-type')=='doi'],'| lic',t(m.find('.//license'))[:160])

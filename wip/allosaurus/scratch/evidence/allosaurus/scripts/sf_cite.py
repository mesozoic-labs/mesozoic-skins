# prints authors, year, title, journal, volume, pages, doi and licence of downloaded PMC XML files
import sys,re,glob,xml.etree.ElementTree as ET
for d in sys.argv[1:]:
    fs=sorted(glob.glob(d+'/*.xml'))
    if not fs: print(d,'no xml'); continue
    r=ET.parse(fs[0]).getroot(); a=r.find('.//article-meta') if r.find('.//article-meta') is not None else r
    t=''.join(a.find('.//article-title').itertext()) if a.find('.//article-title') is not None else '?'
    au=[]
    for c in a.findall('.//contrib'):
        n=c.find('name')
        if n is None: n=c.find('.//name')
        if n is not None and (c.get('contrib-type') in (None,'author')): au.append((n.findtext('surname') or '')+' '+''.join(x[0] for x in re.split(r'[ -]',n.findtext('given-names') or '') if x))
    y=[p.findtext('year') for p in a.findall('pub-date')]
    print(d.split('/')[-1],'|',', '.join(au),'|',y,'|',' '.join(t.split()),'|',r.findtext('.//journal-title'),a.findtext('volume'),a.findtext('issue'),a.findtext('fpage'),a.findtext('lpage'),a.findtext('elocation-id'),'|',[i.text for i in a.findall('article-id') if i.get('pub-id-type')=='doi'],'|',' '.join(''.join(a.find('.//license').itertext()).split())[:140] if a.find('.//license') is not None else '')

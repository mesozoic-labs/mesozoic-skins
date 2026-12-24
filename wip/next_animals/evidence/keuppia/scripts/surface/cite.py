import sys,re,glob
for f in sys.argv[1:]:
    t=open(f,errors='ignore').read(); e=t.find('</article-meta>'); s=t.find('<front>'); fm=t[max(0,s):e if e>0 else 60000]
    g=lambda p:[re.sub(r'\s+',' ',re.sub('<[^>]+>','',x)).strip() for x in re.findall(p,fm,re.S)]
    print(f.split('/')[-2],'|',g(r'<journal-title>(.*?)</journal-title>')[:1],g(r'<article-title[^>]*>(.*?)</article-title>')[:1],'vol',g(r'<volume>(.*?)</volume>')[:1],'iss',g(r'<issue>(.*?)</issue>')[:1],'e',g(r'<elocation-id>(.*?)</elocation-id>')[:1],'p',g(r'<fpage>(.*?)</fpage>')[:1],g(r'<lpage>(.*?)</lpage>')[:1],'doi',re.findall(r'pub-id-type="doi"[^>]*>(.*?)<',fm)[:1],g(r'<surname>(.*?)</surname>')[:12],re.findall(r'<year>(\d+)</year>',fm)[:3],re.findall(r'creativecommons.org/licenses/([a-z\-]+/\d\.\d)',fm)[:1])

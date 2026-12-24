import sys,re,html
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'(?s)<script.*?</script>|<style.*?</style>|<nav.*?</nav>','',t)
t=re.sub(r'(?i)<(p|div|h\d|li|tr|section|figcaption|table|br)[^>]*>','\n',t); t=re.sub(r'(?i)</t[dh]>',' | ',t)
t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t\xa0]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
i=t.find('Abstract'); j=t.rfind('REFERENCES') if t.rfind('REFERENCES')>0 else len(t)
open(sys.argv[2],'w').write(t[max(0,i-1500):]); print(len(t),i,j)

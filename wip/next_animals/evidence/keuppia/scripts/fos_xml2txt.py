import sys,re,html
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'<(title|p|sec|fig|table-wrap|tr|label|caption|abstract|ref)[ >]',lambda m:'\n'+m.group(0),t)
t=re.sub(r'</(td|th)>',' | ',t)
t=re.sub(r'<[^>]+>','',t)
t=html.unescape(t)
t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
open(sys.argv[2],'w').write(t); print(len(t))

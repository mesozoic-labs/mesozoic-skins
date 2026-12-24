import sys,subprocess,re,html,os
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
base="/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/"
pm,name=sys.argv[1],sys.argv[2]
d=base+name; os.makedirs(d,exist_ok=True)
u=f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pm}/fullTextXML"
subprocess.run(["curl","-sS","-L","--max-time","55","-A",UA,"-o",d+"/full.xml",u])
t=open(d+"/full.xml",encoding="utf8",errors="replace").read()
print(name,len(t),t[:120].replace("\n"," "))
def clean(t):
    t=re.sub(r'(?s)<ref-list.*?</ref-list>','',t)
    t=re.sub(r'(?s)<tr[^>]*>',"\n",t); t=re.sub(r'</t[dh]>'," | ",t)
    t=re.sub(r'<(p|title|sec|caption|fig|table-wrap|abstract)\b[^>]*>',"\n",t)
    t=re.sub(r'<[^>]+>','',t); t=html.unescape(t)
    t=re.sub(r'[ \t]+',' ',t); return re.sub(r'\n\s*\n+',"\n",t)
open(d+"/paper.txt","w").write(clean(t))
print("text chars",os.path.getsize(d+"/paper.txt"))

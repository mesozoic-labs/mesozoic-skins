"""usage: mv_pmc.py PMCID folder : article page of PubMed Central -> page.html + article.txt + list of figure urls (movement part)."""
import subprocess,sys,re,html,os
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/'
pmc,out=sys.argv[1],P+sys.argv[2]; os.makedirs(out,exist_ok=True); p=out+'/page.html'
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
r=subprocess.run(['curl','-sS','-L','-m','50','-A',UA,'-o',p,'-w','%{http_code} %{size_download}',f'https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/'],capture_output=True,text=True)
s=open(p,encoding='utf8',errors='replace').read()
i=s.find('<main'); j=s.rfind('</main>'); b=s[i:j] if i>0 else s
b=re.sub(r'(?s)<(script|style|svg|button|nav).*?</\1>','',b)
figs=sorted(set(re.findall(r'https://cdn\.ncbi\.nlm\.nih\.gov/pmc/blobs/[^"\s]+?\.(?:jpg|png|gif)',b)))
sup=sorted(set(re.findall(r'href="(/articles/instance/[^"]+)"',b)))
b=re.sub(r'</(p|h\d|tr|caption|section|li|figcaption|div)>','\n',b); b=re.sub(r'</t[dh]>',' | ',b); b=re.sub(r'<h(\d)[^>]*>',r'\n## ',b)
b=html.unescape(re.sub(r'<[^>]+>','',b)); b=re.sub(r'[ \t\xa0]+',' ',b); b=re.sub(r'\n\s*\n+','\n',b)
open(out+'/article.txt','w').write(b); open(out+'/figs.txt','w').write('\n'.join(figs+sup))
print(pmc,r.stdout,r.stderr[:200],'text',len(b),'figs',len(figs),'suppl',sup[:8])

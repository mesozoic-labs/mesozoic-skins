# usage: mv_pmcget.py PMCID folder [maxMB]   fetches an open-access article from the PMC open data bucket
import sys,re,os,subprocess
pid,folder=sys.argv[1],sys.argv[2]; mx=float(sys.argv[3]) if len(sys.argv)>3 else 12
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
B="https://pmc-oa-opendata.s3.amazonaws.com/"
def curl(u,o=None):
    c=["curl","-sS","-m","50","-A",UA,u]+(["-o",o] if o else [])
    return subprocess.run(c,capture_output=not o,text=not o)
os.makedirs(folder,exist_ok=True)
r=curl(B+"?list-type=2&prefix="+pid+".").stdout
it=re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>",r)
if not it: print("none for",pid,r[:200]); sys.exit()
vers=sorted({k.split('/')[0] for k,_ in it},key=lambda s:int(s.split('.')[1]))
v=vers[-1]
for k,s in it:
    if not k.startswith(v+'/'): continue
    n=k.split('/',1)[1]; mb=int(s)/1e6
    if mb>mx or re.search(r'\.(mp4|mov|avi|mpg|wmv|m4v|gif)$',n,re.I): print("skip",n,round(mb,1),"MB"); continue
    p=os.path.join(folder,os.path.basename(n))
    if os.path.exists(p) and os.path.getsize(p)==int(s): continue
    curl(B+k,p)
print(v,sorted(os.listdir(folder)))

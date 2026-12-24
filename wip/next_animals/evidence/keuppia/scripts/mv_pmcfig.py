# list figure image links of a PMC article page; optional download of the k-th
import sys,subprocess,re,html,os
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
base="/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/"
pm,name=sys.argv[1],sys.argv[2]; want=sys.argv[3:]
d=base+name; os.makedirs(d,exist_ok=True)
p=d+"/pmc.html"
if not os.path.exists(p) or os.path.getsize(p)<20000:
    subprocess.run(["curl","-sS","-L","--max-time","50","-A",UA,"-o",p,f"https://pmc.ncbi.nlm.nih.gov/articles/{pm}/"])
t=open(p,encoding="utf8",errors="replace").read()
print(len(t),re.findall(r'<title>(.*?)</title>',t)[:1])
im=[]
for m in re.finditer(r'(https://cdn\.ncbi\.nlm\.nih\.gov/pmc/blobs/[^"\s]+)',t):
    if m.group(1) not in im: im.append(m.group(1))
for i,u in enumerate(im): print(i,u)
for w in want:
    u=im[int(w)]; o=d+"/fig_"+u.split("/")[-1]
    r=subprocess.run(["curl","-sS","-L","--max-time","50","-A",UA,"-o",o,"-w","%{http_code} %{size_download}",u],capture_output=True); print(o,r.stdout.decode())

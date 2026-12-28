import json,subprocess,sys,re,os,time
d=json.load(open('gbif_allo.json'))
want=sys.argv[1:]
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
log=open('nmnh_photos/index.tsv','a')
for r in d['results']:
    c=r['catalogNumber'].split()[1]
    if c not in want: continue
    for m in r.get('media') or []:
        i=re.search(r'i=(\d+)',m['identifier']).group(1)
        fn=f'nmnh_photos/{c}_{i}.jpg'
        if not os.path.exists(fn):
            p=subprocess.run(['curl','-sS','-L','-m','50','-A',UA,'-o',fn,'-w','%{http_code} %{content_type} %{size_download}',m['identifier']],capture_output=True,text=True)
            print(fn,m.get('title'),p.stdout,p.stderr[:200])
            time.sleep(1.0)
        log.write('\t'.join([fn,str(m.get('title')),str(m.get('license')),m['identifier']])+'\n')

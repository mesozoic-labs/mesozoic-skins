import sys,subprocess,re
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
for p in sys.argv[1:]:
    t=subprocess.run(["curl","-sS","-L","--max-time","40","-A",UA,f"https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix={p}."],capture_output=True,text=True).stdout
    for k,s in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',t): print(int(s)//1000,"kB",k)
    print("--",p)

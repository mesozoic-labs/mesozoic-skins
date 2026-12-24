import sys,re
for f in sys.argv[1:]:
    t=open(f,errors='ignore').read(); a=t.find('<contrib-group'); b=t.find('</contrib-group>'); g=t[a:b]
    print(f.split('/')[-2], re.findall(r'<surname>(.*?)</surname>\s*<given-names[^>]*>(.*?)</given-names>',g,re.S)[:12])

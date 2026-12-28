import sys,re,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'<(script|style|nav|header|footer).*?</\1>',' ',t,flags=re.S|re.I); t=re.sub(r'<(br|p|li|h\d|div|tr)[^>]*>','\n',t,flags=re.I); t=re.sub(r'<[^>]+>','',t); t=html.unescape(t)
L=[re.sub(r'\s+',' ',x).strip() for x in t.split('\n')]; L=[x for x in L if len(x)>int(sys.argv[2]) ] if len(sys.argv)>2 else [x for x in L if x]
print('\n'.join(L))

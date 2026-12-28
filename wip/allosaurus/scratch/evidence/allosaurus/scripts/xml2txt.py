import re,html,sys
t=open(sys.argv[1],encoding='utf8').read()
t=re.sub(r'<table-wrap ','\n\n[TABLE] <table-wrap ',t)
t=re.sub(r'<(fig|supplementary-material) ','\n\n[FIG] <fig ',t)
t=re.sub(r'</(p|title|tr|caption|label)>','\n',t)
t=re.sub(r'</t[dh]>',' | ',t)
t=html.unescape(re.sub(r'<[^>]+>','',t))
open(sys.argv[2],'w').write(t); print(len(t))

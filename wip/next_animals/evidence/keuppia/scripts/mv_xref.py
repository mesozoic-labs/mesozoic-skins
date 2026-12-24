import json,sys,re
m=json.load(open(sys.argv[1]))['message']; print(m.get('DOI'),'|',(m.get('title') or [''])[0],'|',(m.get('container-title') or [''])[0],m.get('volume'),m.get('page')); print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',m.get('abstract') or 'no abstract'))[:2600])

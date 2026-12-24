import json,sys,re
r=json.load(open(sys.argv[1])).get('resultList',{}).get('result',[])
for x in r[:3]: print('##',x.get('title'),'|',x.get('authorString','')[:80],'|',(x.get('journalInfo') or {}).get('journal',{}).get('title'),x.get('pubYear'),'|',x.get('doi'),x.get('pmcid'),x.get('isOpenAccess')); print(re.sub(r'<[^>]+>','',x.get('abstractText') or 'no abstract')[:1900]); print()
if not r: print(sys.argv[1],'nothing')

"""Collector for movement.json (own code)."""
D=dict(meta={},measurements=[],outlines={},statements=[],sources=[],figures=[],not_found=[],conflicts=[],recommendation={})
_ids=set()
ROOT='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
def m(id,what,value,unit,specimen,source,where,status,how='',note=''):
    assert status in('measured','estimated','chosen'),(id,status); assert id not in _ids,id; _ids.add(id)
    D['measurements'].append(dict(id=id,what=what,value=value,unit=unit,specimen=specimen,source=source,where=where,status=status,how=how,note=note))
def st(topic,statement,evidence,source,status):
    assert status in('measured','estimated','chosen'),(topic,status); D['statements'].append(dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status))
def src(id,citation,doi,url,opened,local,lic): D['sources'].append(dict(id=id,citation=citation,doi=doi,url_opened=url,opened=opened,local_path=local,license=lic))
def fig(path,shows,use): D['figures'].append(dict(path=path,shows=shows,use=use))
def nf(t): D['not_found'].append(t)
def cf(topic,a,b,use,why): D['conflicts'].append(dict(topic=topic,one=a,other=b,use=use,why=why))

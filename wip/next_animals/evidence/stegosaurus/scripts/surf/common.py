M=[];S=[];SRC=[];FIG=[];NF=[];CON=[];OUT={}
def m(id,what,value,unit,specimen,source,where,status,how='',note=''):
    assert status in('measured','estimated','chosen'),id
    assert id not in {x['id'] for x in M},'double id '+id
    M.append(dict(id=id,what=what,value=value,unit=unit,specimen=specimen,source=source,where=where,status=status,how=how,note=note))
def s(topic,statement,evidence,source,status):
    assert status in('measured','estimated','chosen'),statement[:50]
    S.append(dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status))
def src(id,citation,doi,url_opened,opened,local_path,license):
    assert opened in('full text','figures only','abstract only','not opened'),id
    assert id not in {x['id'] for x in SRC},'double src '+id
    SRC.append(dict(id=id,citation=citation,doi=doi,url_opened=url_opened,opened=opened,local_path=local_path,license=license))
def fig(path,shows,use): FIG.append(dict(path=path,shows=shows,use=use))
def nf(what,citation,why): NF.append(dict(what=what,citation=citation,why=why))
def con(topic,a,b,use): CON.append(dict(topic=topic,a=a,b=b,use=use))

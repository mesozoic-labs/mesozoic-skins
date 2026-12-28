# shared lists of the surface part; every part_*.py adds to them, build.py writes surface.json
import json
M=[];OUT={};S=[];SRC=[];FIG=[];NF=[];CON=[];REC={}
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
def m(id,what,value,unit,specimen,source,where,status,how='',note=''):
    M.append(dict(id=id,what=what,value=value,unit=unit,specimen=specimen,source=source,where=where,status=status,how=how,note=note))
def s(topic,statement,evidence,source,status): S.append(dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status))
def src(id,citation,doi,url,opened,local,license=''): SRC.append(dict(id=id,citation=citation,doi=doi,url_opened=url,opened=opened,local_path=local,license=license))
def fig(path,shows,use): FIG.append(dict(path=B+'figures/'+path,shows=shows,use=use))
def con(topic,a,b,use,why): CON.append(dict(topic=topic,one=a,other=b,use=use,why=why))

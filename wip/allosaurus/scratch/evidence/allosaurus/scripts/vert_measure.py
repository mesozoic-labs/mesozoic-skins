# measure Madsen 1976 vertebra drawings: anterior view -> centrum width/height, total height, width over processes; lateral view -> centrum length at 25,50,75% of centrum height
import sys,numpy as np
from PIL import Image
from scipy import ndimage as ni
def blob(page,box,close=3):
    im=np.asarray(Image.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_skel/madsen/m-%d.jpg'%page).convert('L'))
    x0,x1,y0,y1=box; a=im[y0:y1,x0:x1]<215
    a=ni.binary_fill_holes(ni.binary_closing(np.pad(a,6),iterations=close))
    lab,n=ni.label(a); ar=ni.sum(a,lab,range(1,n+1)); m=lab==(1+int(np.argmax(ar))); return m
def rows(m):
    ys=np.where(m.any(1))[0]; L=np.array([np.where(m[y])[0][0] for y in ys]); R=np.array([np.where(m[y])[0][-1] for y in ys]); return ys,L,R
def anterior(page,box,ppc):
    m=blob(page,box); ys,L,R=rows(m); w=(R-L+1).astype(float); w=ni.gaussian_filter1d(w,3); wb=w[::-1] # from bottom
    # first local maximum from the bottom
    k=5
    while k<len(wb)-12 and not (wb[k]>=wb[max(0,k-10):k].max() and wb[k]>=wb[k+1:k+12].max()): k+=1
    s=100/ppc # mm per px
    return dict(total_h=len(ys)*s,total_w=(m.any(0).sum())*s,cent_w=wb[k]*s,cent_h=2*k*s)
def lateral(page,box,ppc,ch):
    m=blob(page,box); ys,L,R=rows(m); s=100/ppc; yb=ys[-1]; o={}
    for f in(0.15,0.3,0.5,0.7,0.85):
        i=len(ys)-1-int(f*ch/s); o[f]=(R[i]-L[i]+1)*s
    return dict(total_h=len(ys)*s,total_l=m.any(0).sum()*s,**{'len@%g'%k:v for k,v in o.items()})
if __name__=='__main__':
    T=[ # name,page,px per 10cm, anterior box, lateral box (x0,x1,y0,y1)
    ('Ca1',121,250,(99,717,386,1179),(764,1174,377,1173)),
    ('Ca4',123,254,(121,784,390,1165),(793,1177,410,1170)),
    ('Ca7',125,258,(73,675,152,808),(774,1155,150,811)),
    ('Ca10',125,258,(88,679,869,1474),(792,1139,864,1471)),
    ('Ca13',127,258,(92,670,196,777),(813,1181,231,796)),
    ('Ca16',127,258,(95,667,968,1445),(799,1192,961,1441)),
    ('Ca19',129,335,(133,829,186,719),(725,1246,306,820)),
    ('Ca22',129,335,(145,678,992,1426),(752,1190,979,1425)),
    ('Ca25',131,429,(84,524,236,653),(738,1216,247,647)),
    ('Ca28',131,429,None,(1199,1775,1037,1424)),
    ('Ca31',133,346,None,(308,838,480,767)),
    ('Ca34',133,346,None,(311,832,1209,1469)),
    ('Ca37',133,346,None,(1237,1725,511,765)),
    ('Ca40',133,346,None,(1218,1721,1271,1487)),
    ('Ca43',135,364,None,(233,788,528,716)),
    ('Ca46',135,364,None,(234,747,1323,1476)),
    ('Ca49',135,364,None,(1355,1798,505,665)),
    ('Ca51',135,364,None,(1340,1751,1280,1411)),
    ]
    for n,p,ppc,a,l in T:
        A=anterior(p,a,ppc) if a else None
        ch=A['cent_h'] if A else {28:78,31:70,34:66,37:60,40:55,43:48,46:42,49:36,51:30}[int(n[2:])]
        Lx=lateral(p,l,ppc,ch)
        print(n,'ANT',{k:round(v) for k,v in A.items()} if A else '', 'LAT',{k:round(v) for k,v in Lx.items()})

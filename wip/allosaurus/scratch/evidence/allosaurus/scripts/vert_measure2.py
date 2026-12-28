# neck and back vertebrae of Madsen 1976 (Cleveland-Lloyd mix, left side views): widths, heights, centrum size, from the drawn outlines and the 10 cm bars
import numpy as np, json
from PIL import Image
from scipy import ndimage as ni
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_skel/madsen/'
def get(page,box):
    im=np.asarray(Image.open(D+'m-%03d.jpg'%page).convert('L')); x0,x1,y0,y1=box; return im[y0:y1,x0:x1]
def big(a,close=3):
    a=ni.binary_fill_holes(ni.binary_closing(np.pad(a<215,6),iterations=close)); lab,n=ni.label(a); ar=ni.sum(a,lab,range(1,n+1)); return lab==(1+int(np.argmax(ar)))
def post(page,box,s):
    g=get(page,box); m=big(g); ys=np.where(m.any(1))[0]; bot=ys[-1]
    h=np.pad(g,6,constant_values=255); ink=ni.binary_closing(h<200,iterations=1); holes=ni.binary_fill_holes(ink)&~ink
    lab,n=ni.label(holes); best=None
    H=m.sum(1)
    for i in range(1,n+1):
        yy,xx=np.where(lab==i)
        if len(yy)<300: continue
        cy,cx=yy.mean(),xx.mean()
        if abs(cx-m.shape[1]/2)<0.12*m.shape[1] and 0.35<(cy-ys[0])/(bot-ys[0])<0.8:
            if best is None or len(yy)>best[0]: best=(len(yy),yy.min(),yy.max(),xx.max()-xx.min()+1)
    if best is None: return dict(w=m.any(0).sum()*s,h=len(ys)*s)
    floor=best[2]; ch=(bot-floor)*s; mid=(bot+floor)//2; L=[]
    for y in range(floor+int(.35*(bot-floor)),floor+int(.8*(bot-floor))): r=np.where(m[y])[0]; L.append(r[-1]-r[0]+1)
    return dict(w=m.any(0).sum()*s,h=len(ys)*s,cent_h=ch,cent_w=float(np.median(L))*s,canal_w=best[3]*s,canal_h=(best[2]-best[1])*s,spine_above_canal_floor=(floor-ys[0])*s)
def lat(page,box,s,ch):
    m=big(get(page,box)); ys=np.where(m.any(1))[0]; bot=ys[-1]; o={}
    for f in(.1,.3,.5,.7,.9):
        y=bot-int(f*ch/s); r=np.where(m[y])[0]; o['L%g'%f]=(r[-1]-r[0]+1)*s
    top=ys[0]+int(12/s); r=np.where(m[top:top+int(20/s)].any(0))[0]; o['spine_top_len']=(r[-1]-r[0]+1)*s
    o['h']=len(ys)*s; o['l']=m.any(0).sum()*s
    return o
T=[('C3',87,251,(1455,1819,228,698),(812,1196,227,697)),('C4',87,251,(1441,1800,958,1438),(785,1182,945,1447)),
('C5',89,252,(1488,1861,204,708),(803,1255,192,728)),('C6',89,252,(1497,1859,979,1492),(836,1247,973,1490)),
('C7',91,290,(1413,1856,200,787),(821,1265,189,760)),('C8',91,290,(1273,1902,855,1466),(833,1249,844,1459)),
('C9',93,255,(1240,1878,237,824),(868,1238,233,827)),('B1',93,255,(1174,1888,949,1491),(837,1212,936,1463)),
('B2',95,250,(1159,1887,180,746),(850,1140,165,736)),('B3',95,250,(1198,1883,899,1466),(865,1123,895,1473)),
('B4',97,232,(1233,1911,145,727),(841,1126,129,741)),('B5',97,232,(1282,1879,835,1454),(816,1181,841,1475)),
('B6',99,236,(1308,1879,117,792),(804,1161,127,796)),('B7',99,249,(1197,1802,804,1510),(691,1131,799,1514)),
('B8',101,233,(1275,1834,126,783),(813,1198,135,795)),('B9',101,233,(1257,1881,790,1483),(824,1215,798,1498)),
('B10',103,227,(1094,1674,132,850),(714,1034,136,861)),('B11',103,227,(1298,1875,750,1468),(867,1249,744,1470)),
('B12',105,253,(1247,1867,369,1195),(735,1144,365,1200)),('B13',107,251,(1219,1885,351,1250),(827,1175,343,1242)),('B14',109,259,(1253,1870,356,1263),(832,1167,347,1269))]
if __name__=='__main__':
    out={}
    for n,p,b,c,l in T:
        s=100/b; P=post(p,c,s); ch=P.get('cent_h') or 100; Q=lat(p,l,s,ch); out[n]=dict(post=P,lat=Q)
        print(n,'REAR',{k:round(float(v)) for k,v in P.items()},'SIDE',{k:round(float(v)) for k,v in Q.items()})
    json.dump(out,open(D+'presacral.json','w'),default=float)

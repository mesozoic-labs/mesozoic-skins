# rigid registration of each neck vertebra of MOR 693 between the poses of Snively et al. 2013 figs 10 and 12
import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
from scipy.ndimage import rotate, zoom, gaussian_filter
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/snively2013/'
f12=np.asarray(Image.open(D+'fig-002.png').convert('L'),float)
f10=np.asarray(Image.open(D+'fig-000.png').convert('L'),float)
poly={ # source pixels in fig-002 (panel 12.2, protracted)
'C2':[(752,662),(775,600),(800,597),(848,612),(851,640),(836,652),(848,690),(870,730),(825,742),(800,757),(797,700),(780,680)],
'C3':[(888,552),(921,558),(906,600),(903,628),(915,650),(932,682),(950,720),(920,727),(870,702),(857,682),(862,652),(851,632),(858,600)],
'C4':[(975,560),(1000,553),(1016,560),(1036,595),(1010,612),(990,632),(1010,650),(1023,700),(1016,734),(970,714),(940,692),(938,668),(953,655),(915,640),(950,600)],
'C5':[(1102,558),(1146,558),(1166,600),(1157,620),(1120,640),(1125,660),(1140,700),(1144,772),(1095,747),(1050,727),(1033,700),(1045,675),(1080,665),(1000,642),(1012,624),(1095,628)],
'C6':[(1233,580),(1277,583),(1302,628),(1290,650),(1250,665),(1245,685),(1254,720),(1246,799),(1205,767),(1165,747),(1149,717),(1165,690),(1195,690),(1130,650),(1165,640),(1225,643)],
'C7':[(1353,620),(1375,610),(1390,630),(1375,675),(1410,680),(1375,700),(1360,730),(1370,760),(1366,828),(1320,807),(1280,787),(1267,757),(1285,725),(1310,725),(1255,690),(1260,665),(1290,665),(1330,680)],
'C8':[(1398,745),(1428,752),(1440,700),(1455,745),(1470,770),(1472,800),(1484,838),(1440,828),(1405,840),(1370,820),(1375,790)],
'C9':[(1506,668),(1522,664),(1537,672),(1530,710),(1590,695),(1602,710),(1560,745),(1567,800),(1562,870),(1510,848),(1480,842),(1470,772),(1495,755),(1450,702),(1470,690),(1510,712)]}
def patch(img,P,pad=6):
    P=np.array(P,float); x0,y0=np.floor(P.min(0)-pad).astype(int); x1,y1=np.ceil(P.max(0)+pad).astype(int)
    m=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(m).polygon([tuple(p-[x0,y0]) for p in P],fill=255)
    return img[y0:y1,x0:x1],np.asarray(m,float)/255,(x0,y0)
def search(T,M,I,angs,scale=1.0,box=None):
    # box = allowed place of the template centre
    H=int(np.hypot(*T.shape)*scale/2+8); I0=np.pad(I,H); 
    if box is None: box=(0,0,I.shape[1],I.shape[0])
    bx0,by0,bx1,by1=box; J=I0[by0:by1+2*H,bx0:bx1+2*H]; J=J-J.mean(); best=(-2,)
    for a in angs:
        t=rotate(T,a,reshape=True,order=1,cval=0); m=rotate(M,a,reshape=True,order=1,cval=0)
        if scale!=1: t=zoom(t,scale,order=1); m=zoom(m,scale,order=1)
        m=(m>0.5).astype(float); n=m.sum()
        t0=(t-(t*m).sum()/n)*m; st=np.sqrt((t0**2).sum())
        k=t0[::-1,::-1]; mk=m[::-1,::-1]
        num=fftconvolve(J,k,mode='same'); s1=fftconvolve(J,mk,mode='same'); s2=fftconvolve(J*J,mk,mode='same')
        v=np.maximum(s2-s1*s1/n,1e-6); c=num/(st*np.sqrt(v)); c[v<n*30]=-1
        c=c[H:-H,H:-H]; j=np.unravel_index(np.argmax(c),c.shape)
        if c[j]>best[0]: best=(c[j],a,bx0+j[1],by0+j[0],t.shape)
    return best
if __name__=='__main__':
    out={}
    for name,P in poly.items():
        T,M,(x0,y0)=patch(f12,P); cx,cy=x0+T.shape[1]/2,y0+T.shape[0]/2
        r=[cx,cy]
        # 12.1 retracted (upper half of the figure)
        b=search(T,M,f12,range(-45,46,3),box=(820,0,1622,560)); b=search(T,M,f12,np.arange(b[1]-3,b[1]+3.1,0.5),box=(820,0,1622,560))
        # 10.1 dorsiflexed (bright), 10.2 ventroflexed, scale 0.835
        res={'12.1':b}
        for lab,box in (('10.1',(720,180,1403,760)),('10.2',(600,830,1403,1140))):
            best=None
            for sc in (0.82,0.84,0.86):
                q=search(T,M,f10,range(-75,46,3),sc,box)
                if best is None or q[0]>best[0][0]: best=(q,sc)
            q,sc=best; q=search(T,M,f10,np.arange(q[1]-3,q[1]+3.1,0.5),sc,box); res[lab]=q+(sc,)
        out[name]=dict(centre=[cx,cy],**{k:[float(x) if not isinstance(x,tuple) else list(x) for x in v] for k,v in res.items()})
        print(name,'centre %.0f %.0f'%(cx,cy),{k:(round(v[0],2),float(v[1]),round(v[2]),round(v[3])) for k,v in res.items()},flush=True)
    json.dump(out,open(D+'reg1.json','w'))

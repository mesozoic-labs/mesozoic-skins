# cross-sections of the scanned right maxilla USNM V8335, square to the tooth row: how much does the outer face lean inward?
import numpy as np
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
d=np.load(B+'work_head/max.npz'); v=d['v']*1000; f=d['f']
X=-v[:,0]; Y=-v[:,1]; Z=v[:,2]
ex=np.array([-150,-112,-60,0,60,110,163]); ez=np.array([-62,-69,-75,-79,-79,-73,-64.]); e=lambda x:np.interp(x,ex,ez)
def cut(x0):
    s=X-x0; a=s[f]; hit=(a.min(1)<0)&(a.max(1)>=0); out=[]
    for t,q in zip(f[hit],a[hit]):
        p=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if (q[i]<0)!=(q[j]<0):
                k=q[i]/(q[i]-q[j]); p.append((Y[t[i]]+k*(Y[t[j]]-Y[t[i]]),Z[t[i]]+k*(Z[t[j]]-Z[t[i]])))
        if len(p)==2: out.append(p)
    return np.array(out)
if __name__=='__main__':
    xs=[165,155,145,130,110,85,60,35,10,-20,-50,-80,-110,-140]; k=2.2; W=170; H=310
    im=Image.new('RGB',(int(7*W),int(2*H*1.0)*1+0),'white'); im=Image.new('RGB',(7*W,2*560),'white'); D=ImageDraw.Draw(im)
    for n,x in enumerate(xs):
        ox=(n%7)*W+85; oy=(n//7)*560+300
        for p in cut(x): D.line([(ox+p[0][0]*k,oy-p[0][1]*k),(ox+p[1][0]*k,oy-p[1][1]*k)],fill=(0,0,0),width=1)
        D.line([(ox-80,oy-e(x)*k),(ox+80,oy-e(x)*k)],fill=(255,120,120)); D.line([(ox,oy-270),(ox,oy+250)],fill=(200,220,255)); D.text((ox-80,oy-290),'x %d'%x,fill=(255,0,0))
        for y in range(-30,31,10): D.line([(ox+y*k,oy+240),(ox+y*k,oy+246)],fill=(0,0,200))
    im.save(B+'work_head/max_sections.png'); print(im.size)

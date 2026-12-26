# picture of the lower end of the shin and the foot (left), slices across, with the ankle of the pack
import numpy as np, json
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b,n=d['v'],d['f'],d['bone'],[str(x) for x in d['names']]
def tri(name): return v[f[b==n.index(name)]]
def cut(T,ax,val):
    """segments of the triangles T cut by the plane coordinate ax = val"""
    s=T[:,:,ax]-val; out=[]
    for t,q in zip(T,s):
        p=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (q[i]>0)!=(q[j]>0): w=q[i]/(q[i]-q[j]); p.append(t[i]+w*(t[j]-t[i]))
        if len(p)==2: out.append(p)
    return np.array(out)
S,F,T=tri('shin_L'),tri('foot_L'),tri('femur_L'); ys=(.23,.26,.29,.32,.35); W=420; k=1600
im=Image.new('RGB',(W*len(ys),1000),'white'); g=ImageDraw.Draw(im)
for i,y in enumerate(ys):
    P=lambda q: (W*i+W/2+(q[0]+.03)*k, 990-(q[2])*k*1.0 if q[2]<.33 else 990-(q[2]-.30)*k*.0-528)
    for t,c in((S,(150,80,20)),(F,(40,110,40))):
        for a,e in cut(t,1,y):
            if min(a[2],e[2])<.33: g.line([(W*i+W/2+(a[0]+.03)*k,990-a[2]*k),(W*i+W/2+(e[0]+.03)*k,990-e[2]*k)],fill=c,width=2)
    for (x,z),c in(((-.045,.205),'red'),((-.043,.189),'blue')): X=W*i+W/2+(x+.03)*k; Z=990-z*k; g.line([X-9,Z,X+9,Z],fill=c,width=3); g.line([X,Z-9,X,Z+9],fill=c,width=3)
    g.text((W*i+8,8),'y %.2f'%y,fill='black')
im.save(B+'work_check/look/spot_ankle.png'); print(im.size)

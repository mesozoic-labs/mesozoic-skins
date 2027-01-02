import sys; from PIL import Image; import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float); H,W=a.shape[:2]; k=W/800
def m(n,x0,x1,y0,y1): r=a[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].reshape(-1,3); print(f"{n:10s}",r.mean(0).round().astype(int), "std", r.std(0).round().astype(int))
m("sky top",150,260,2,20); m("sky mid",150,260,60,80); m("sky low",230,262,90,112); m("bank",200,240,180,215); m("sand",420,780,262,280); m("sand near",100,300,290,310); m("crust",20,120,340,370); m("wet mud",150,230,390,402); m("water",400,420,380,395); m("shadow",440,520,300,303); m("flank",320,420,160,200)
print("burnt", round(float((a.min(2)>245).mean()),5), "brightest", a.reshape(-1,3).max(0))

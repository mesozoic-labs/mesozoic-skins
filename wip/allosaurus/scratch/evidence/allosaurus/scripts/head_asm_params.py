import json,sys
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
o=json.load(open(B+'work_head/dig/out2560.json'))
k=.82
a=dict(rot=6,mx=(585,75),mrot=0,ms=.2665,prot=0,px=(0,0),lrot=6,lx=0,lz=0,nrot=-14)
for t in sys.argv[2:]:
    n,v=t.split('='); a[n]=tuple(float(q) for q in v.split(',')) if ',' in v else float(v)
L=[]
for n in ('skull_with_teeth','naris','maxillary_fenestra','antorbital_fenestra','orbit','lateral_temporal_fenestra'):
    L.append(dict(points=[[x*k,z*k] for x,z in o[n]],color=(170,170,170),width=2,closed=True))
P=[]
P.append(dict(file='work_head/g20/pl_176.png',crop=[420,1560,1680,2830],anchor_px=[530,2766],anchor_mm=[0,0],mm_per_px=.2901,rot=a['rot'],color=(60,60,60),poly=[(440,2250),(600,1900),(690,1640),(740,1590),(880,1590),(900,1680),(1000,1690),(1040,1700),(1120,1740),(1130,1800),(1040,1960),(1040,2150),(1100,2400),(1170,2500),(1240,2530),(1290,2440),(1350,2420),(1580,2400),(1630,2540),(1570,2600),(1560,2620),(1400,2660),(1300,2720),(1100,2780),(600,2790),(440,2790),(440,2700),(590,2300)]))
# lacrimal: Fig. 8B (left bone, inner view, front to the right) scaled to 194 mm length
f=.6423123; ox,oy=332.2,1425.9
P.append(dict(file='work_head/g20/h_35.png',crop=[1550,1600,2450,2560],anchor_px=[890/f+ox,138/f+oy],anchor_mm=list(a.get('lt',(205,340))),mm_per_px=.380*f,rot=a['lrot'],color=(20,110,30),poly=[(x/f+ox,y/f+oy) for x,y in [(815,230),(880,135),(930,140),(1060,200),(1130,215),(1335,320),(1310,352),(1200,310),(1090,295),(1010,340),(1045,480),(1130,630),(1090,700),(950,700),(970,480),(850,330)]]))
# maxilla Fig. 12 (400 dpi page h_39; crop origin 332,1693; crop scale .6423)
f=.6423123; ox,oy=332.2,1693.3
P.append(dict(file='work_head/g20/h_39.png',crop=[480,1690,2700,2960],anchor_px=[1325/f+ox,700/f+oy],anchor_mm=list(a['mx']),mm_per_px=a['ms']*f,rot=a['mrot'],color=(150,60,0),poly=[(x/f+ox,y/f+oy) for x,y in [(110,600),(500,460),(780,340),(780,270),(480,130),(280,40),(290,20),(600,30),(850,80),(1040,240),(1200,310),(1500,400),(1500,460),(1300,450),(1340,560),(1340,700),(1250,760),(720,800),(640,790),(110,710)]]))
# premaxilla Fig. 10A (h_37; crop origin 332.2,1425.9)
ox,oy=332.2,1425.9; pz=a['px'] if a['px']!=(0,0) else (a['mx'][0]-2,a['mx'][1]+2)
P.append(dict(file='work_head/g20/h_37.png',crop=[700,1480,1500,2880],anchor_px=[305/f+ox,712/f+oy],anchor_mm=list(pz),mm_per_px=.2414*f,sx=.84,rot=a['prot'],color=(180,0,120),poly=[(x/f+ox,y/f+oy) for x,y in [(290,45),(340,45),(600,280),(760,640),(740,800),(560,810),(400,910),(380,880),(480,770),(290,720),(300,370),(500,430),(560,440),(590,400),(500,280),(380,170)]]))
# nasal Fig. 9A mirrored (h_36; crop scale .56677, origin 332.2,1470.5)
g=.5667729; ox,oy=332.2,1470.5
nt=a.get('nt',(560,235))
P.append(dict(file='work_head/g20/h_36.png',crop=[640,1540,2830,2090],mirror=1,anchor_px=[240/g+ox,245/g+oy],anchor_mm=list(nt),mm_per_px=.3075*g,rot=a['nrot'],color=(0,60,200),poly=[(x/g+ox,y/g+oy) for x,y in [(230,215),(500,90),(690,70),(1050,120),(1400,170),(1400,215),(1000,265),(800,270),(560,240),(470,330),(340,330),(330,310),(480,280),(490,240),(300,255),(235,255)]]))
json.dump(dict(window=[-90,760,-60,440],px_per_mm=3,pieces=P,lines=L),open(sys.argv[1],'w'))

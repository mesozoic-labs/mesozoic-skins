# digitise outlines of single drawings on the Madsen 1976 and Gilmore 1920 plates; writes work_skel/outlines_madsen.json and overlay pictures
import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ni
from skimage import measure
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
D=EV+'work_skel/madsen/'
C=[ # name, page, box x0,x1,y0,y1, px per 100 mm, flip x (front of the animal is left on the page), factor to USNM 4734, what fixes the factor
('scapula_left_outer',145,(616,1807,153,475),184,True,652/647.,'length 652'),
('coracoid_left_outer',145,(151,454,149,566),184,True,170/226.6,'depth 170'),
('scapulocoracoid_left_edge',145,(227,1597,600,836),184,True,1.0,'as drawn'),
('humerus_left_front',147,(36,480,223,1358),323,False,310/351.,'length 310'),
('humerus_left_rear',147,(555,1008,180,1358),323,False,310/351.,'length 310'),
('radius',147,(1046,1759,234,453),323,False,222/220.7,'length 222'),
('ulna',147,(935,1795,1039,1338),323,False,263/264.7,'length 263'),
('ilium_left_outer',155,(272,1757,136,990),217,True,672/684.,'length 672'),
('ilium_left_below',155,(233,1718,1091,1475),217,True,672/684.,'length 672'),
('ilium_right_above',157,(231,1702,142,505),245,True,672/600.,'length 672'),
('pubis_left_outer',159,(148,961,352,1889),219,True,680/702.,'length 680'),
('ischium_left_outer',159,(798,1476,478,1942),219,True,575/668.,'length 575'),
('femur_left_front',163,(114,551,121,1480),170,False,770/799.,'length 770'),
('femur_left_outer',163,(611,917,132,1473),170,True,770/799.,'length 770'),
('femur_left_rear',163,(1081,1491,132,1475),170,False,770/799.,'length 770'),
('femur_left_inner',163,(1531,1819,136,1468),170,False,770/799.,'length 770'),
('tibia_left_outer',165,(142,605,328,1822),224,True,690/681.,'length 690'),
('tibia_left_front',165,(649,1059,301,1828),224,False,690/681.,'length 690'),
('tibia_left_inner',165,(1018,1486,282,1795),224,False,690/681.,'length 690'),
('tibia_fibula_ankle_front',167,(179,583,264,1872),223,False,1.0,'as drawn'),
('fibula_outer',167,(643,959,300,1695),223,True,623/625.,'length 623'),
('rib_1',141,(323,655,978,1775),170,False,1.0,'as drawn'),('rib_3',141,(342,849,754,1747),170,False,1.0,'as drawn'),
('rib_5',141,(509,1020,573,1668),170,False,1.0,'as drawn'),('rib_7',141,(797,1314,447,1609),170,False,1.0,'as drawn'),
('rib_9',143,(324,900,855,1907),159,False,1.0,'as drawn'),('rib_11',143,(479,1059,725,1590),159,False,1.0,'as drawn'),
('rib_13',143,(660,1192,635,1391),159,False,1.0,'as drawn'),
]
H=lambda n,b,f,w:(n,151,b,345,True,f,w)
F=lambda n,b,f,w:(n,171,b,218,True,f,w)
C+=[H('hand_claw_I',(150,580,140,640),1.0,'as drawn'),H('hand_I_1',(635,1085,190,375),1.0,'as drawn'),H('hand_mc_I',(1130,1355,185,370),1.0,'as drawn'),H('hand_claw_II',(30,335,770,1175),1.0,'as drawn'),H('hand_II_2',(355,722,790,970),1.0,'as drawn'),H('hand_II_1',(775,1120,795,970),1.0,'as drawn'),H('hand_mc_II',(1158,1612,800,985),1.0,'as drawn'),H('hand_claw_III',(135,350,1255,1435),1.0,'as drawn'),H('hand_III_3',(460,670,1245,1340),1.0,'as drawn'),H('hand_III_2',(765,935,1245,1345),1.0,'as drawn'),H('hand_III_1',(1038,1215,1250,1355),1.0,'as drawn'),H('hand_mc_III',(1293,1660,1240,1375),1.0,'as drawn'),
F('metatarsal_I_lower_side',(1045,1282,138,250),1.0,'as drawn'),F('toe_claw_I',(660,790,125,280),1.0,'as drawn'),F('toe_I_1',(835,1002,140,222),1.0,'as drawn'),F('toe_claw_II',(183,405,365,570),1.0,'as drawn'),F('toe_II_2',(458,670,365,490),1.0,'as drawn'),F('toe_II_1',(748,1012,350,500),1.0,'as drawn'),F('metatarsal_II_side',(1083,1752,355,590),1.0,'as drawn'),F('toe_claw_III',(40,240,762,982),1.0,'as drawn'),F('toe_III_3',(270,418,790,880),1.0,'as drawn'),F('toe_III_2',(480,680,785,895),1.0,'as drawn'),F('toe_III_1',(738,1018,768,918),1.0,'as drawn'),F('metatarsal_III_side',(1092,1830,755,985),1.0,'as drawn'),F('toe_claw_IV',(150,300,1200,1360),1.0,'as drawn'),F('toe_IV_4',(355,445,1205,1275),1.0,'as drawn'),F('toe_IV_3',(502,605,1195,1275),1.0,'as drawn'),F('toe_IV_2',(655,790,1180,1270),1.0,'as drawn'),F('toe_IV_1',(850,1035,1163,1290),1.0,'as drawn'),F('metatarsal_IV_side',(1112,1805,1160,1335),1.0,'as drawn')]
ERASE={171:[(210,245,868,1010),(140,210,908,1010)],155:[(480,570,1000,1040),(490,555,985,1040),(590,660,1480,1520),(1530,1610,1322,1352)],163:[(1490,1545,820,870)]}
PAR={'toe_claw_III':(248,5),'toe_III_1':(248,5),'toe_II_1':(248,5),'metatarsal_I_lower_side':(246,3),'hand':(235,2),'toe':(235,2),'metatarsal':(235,3),'scapula_left_outer':(243,9),'scapulocoracoid_left_edge':(243,8),'ilium_left_outer':(243,9),'ilium_left_below':(243,9),'femur_left_inner':(243,9),'fibula_outer':(243,9),'rib':(243,7),'ulna':(243,7),'radius':(240,5)}
def despur(m,r=9):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]; o=ni.binary_opening(m,structure=(xx**2+yy**2<=r*r)); dist=ni.distance_transform_edt(~o); res=m&~o; lab,n=ni.label(res)
    for i,sl in enumerate(ni.find_objects(lab),1):
        q=lab[sl]==i; A=q.sum(); far=dist[sl][q].max()
        if A<2600 and far>13: m=m&~((lab==i)&(dist>2))
    return m
def mask(page,box,thr=235,close=4,pad=14,opn=5):
    im=np.asarray(Image.open(D+'m-%03d.jpg'%page).convert('L')); x0,x1,y0,y1=box; M=40
    im=im.copy()
    for q in ERASE.get(page,[]): im[q[2]:q[3],q[0]:q[1]]=255
    X0,Y0=max(0,x0-M),max(0,y0-M); a=im[Y0:y1+M,X0:x1+M]
    m=ni.binary_closing(np.pad(a<thr,pad),iterations=close); m=ni.binary_fill_holes(m); m=ni.binary_opening(m,iterations=opn)
    lab,n=ni.label(m); best=(0,None)
    for i,sl in enumerate(ni.find_objects(lab),1):
        by0,by1,bx0,bx1=sl[0].start+Y0-pad,sl[0].stop+Y0-pad,sl[1].start+X0-pad,sl[1].stop+X0-pad
        iw=min(bx1,x1)-max(bx0,x0); ih=min(by1,y1)-max(by0,y0)
        if iw<=0 or ih<=0: continue
        iou=iw*ih/((bx1-bx0)*(by1-by0)+(x1-x0)*(y1-y0)-iw*ih)
        if iou>best[0]: best=(iou,i)
    m=ni.binary_fill_holes(lab==best[1])
    if opn>3: m=despur(m)
    return m,(X0-pad,Y0-pad)
def outline(m,tol=1.5):
    c=max(measure.find_contours(m.astype(float),0.5),key=len); c=np.c_[c[:,1],c[:,0]]; p=measure.approximate_polygon(c,tol); return p[:-1]
if __name__=='__main__':
    out={}
    for n,pg,box,bar,flip,k,why in C:
        t,c=PAR.get(n) or PAR.get(n.split('_')[0]) or PAR.get(n[:3]) or (235,4); m,(ox,oy)=mask(pg,box,t,c,opn=3 if n[:3] in('rib','han','toe','met') else 5); m=(ni.gaussian_filter(m.astype(float),3)>.5) if t==248 or n=='metatarsal_I_lower_side' else m; p=outline(m); s=100./bar*k
        P=np.c_[p[:,0],p[:,1]]*s; P[:,1]*=-1
        if flip: P[:,0]*=-1
        P-=P.min(0); out[n]=dict(page=pg,scale_mm_per_px=100./bar,factor=k,why=why,points=np.round(P,1).tolist(),size=[round(float(v),1) for v in P.max(0)],px=(p+[ox,oy]).round(1).tolist())
        print('%-28s %3d points, box %4.0f x %4.0f mm'%(n,len(P),*P.max(0)))
    json.dump(out,open(EV+'work_skel/outlines_madsen.json','w'))
    # overlays
    for pg in sorted({c[1] for c in C if len(sys.argv)<2 or str(c[1]) in sys.argv[1:]}):
        im=Image.open(D+'m-%03d.jpg'%pg).convert('RGB'); d=ImageDraw.Draw(im)
        for n,o in out.items():
            if o['page']==pg:
                q=[tuple(v) for v in o['px']]; d.line(q+[q[0]],fill=(255,0,0),width=3)
        im.save(EV+'work_skel/madsen/ov-%03d.png'%pg)

# joint centres of the neck in the five published poses, from the matched vertebrae; overlay check
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_neckreg import *
FIG='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/figures/'
# joint centre = middle of the front ball of each centrum in panel 12.2 (fig-002 pixels); C2 front = skull joint
J={'skull/C1':(745,690),'C2/C3':(868,690),'C3/C4':(958,687),'C4/C5':(1066,700),'C5/C6':(1182,718),'C6/C7':(1298,757),'C7/C8':(1398,786),'C8/C9':(1492,800),'C9 rear':(1562,825)}
cen={n:((min(p[0] for p in P)-6+max(p[0] for p in P)+6)/2,(min(p[1] for p in P)-6+max(p[1] for p in P)+6)/2) for n,P in poly.items()}
# (angle, x, y) of the template centre in every pose; positive angle = nose down
pose={'neutral (=12.2)':({n:(0,)+cen[n] for n in poly},f12,1.0),
'12.1 retracted':({'C9':(0,1517,434),'C8':(-12,1422,430),'C7':(-26.5,1358,361),'C6':(-38.5,1282,287),'C5':(-25.5,1175,198),'C4':(-16,1072,145),'C3':(-5.5,994,128),'C2':(5,897,164)},f12,1.0),
'10.1 up':({'C9':(0,1300,592),'C8':(-5,1218,593),'C7':(-12.5,1150,540),'C6':(-18,1064,495),'C5':(-23.5,970,442),'C4':(-32,902,390),'C3':(-35.5,852,359),'C2':(-40.5,774,344)},f10,.84),
'10.2 down':({'C9':(0,1301,956),'C8':(4.5,1216,960),'C7':(12,1125,928),'C6':(17.5,1019,927),'C5':(23.5,902,944),'C4':(31.5,806,968),'C3':(36.5,748,996),'C2':(39,704,1065)},f10,.84)}
order=['C2','C3','C4','C5','C6','C7','C8','C9']; front={'C2':'skull/C1','C3':'C2/C3','C4':'C3/C4','C5':'C4/C5','C6':'C5/C6','C7':'C6/C7','C8':'C7/C8','C9':'C8/C9'}
out={}
for k,(v,img,sc) in pose.items():
    pts={}
    for n in order:
        a,cx,cy=v[n]; th=np.radians(a); c0=np.array(cen[n]); 
        # counter-clockwise on screen (y down)
        R=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
        for lab in ([front[n]]+(['C9 rear'] if n=='C9' else [])):
            pts[lab]=(np.array([cx,cy])+sc*(R@(np.array(J[lab],float)-c0)))
    names=['C9 rear']+[front[n] for n in order[::-1]]
    P=np.array([pts[n] for n in names]); d=np.diff(P,axis=0); slope=np.degrees(np.arctan2(-(d[:,1]),-d[:,0]))
    out[k]=dict(points={n:[round(float(x),1) for x in pts[n]] for n in names},slopes={o:round(float(s),1) for o,s in zip(order[::-1],slope)},length_px=round(float(np.hypot(*d.T).sum()/sc),1),angle={n:v[n][0] for n in order})
    print(k,out[k]['slopes'],out[k]['length_px'])
    im=Image.fromarray(img.astype('uint8')).convert('RGB'); dr=ImageDraw.Draw(im)
    dr.line([tuple(p) for p in P],fill=(255,60,60),width=4)
    for p in P: dr.ellipse([p[0]-7,p[1]-7,p[0]+7,p[1]+7],outline=(60,255,60),width=3)
    x0,x1=int(P[:,0].min()-120),int(P[:,0].max()+80); y0,y1=int(P[:,1].min()-160),int(P[:,1].max()+110)
    im.crop((max(x0,0),max(y0,0),x1,y1)).save(D+'chk_'+k[:4].strip().replace('.','_')+'.png')
json.dump(out,open(D+'neck_poses.json','w'),indent=1)

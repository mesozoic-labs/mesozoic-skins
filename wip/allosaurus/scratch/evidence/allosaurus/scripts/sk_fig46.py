# pubis and ischium of USNM 4734 after Marsh's drawing (Gilmore 1920 Fig. 46, 1/12 natural size); hand trace on the grid picture gr_0083b.png (1.2 px per scan px, crop starts at 1100,1300)
import json, numpy as np
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_skel/'; F=12*.07257
PU0=[(398,580),(440,577),(487,585),(520,598),(560,612),(605,620),(625,645),(645,668),(660,686),(657,715),(652,742),(637,768),(607,777),(588,765),(583,740),(574,726)]
PU1=[(480,625),(462,650),(444,674),(424,700),(406,730),(395,768),(384,800),(371,830),(359,860),(347,890),(334,920),(320,950),(306,980),(292,1008),(281,1035),(276,1060),(283,1082),(300,1100)]
PU2=[(345,1325),(400,1339),(450,1350),(500,1368),(540,1390),(561,1408),(550,1422),(505,1437),(440,1445),(370,1450),(300,1458),(240,1468),(190,1478),(140,1484),(90,1483),(60,1476),(45,1455),(52,1438),(90,1418)]
PU3=[(130,1155),(156,1130),(180,1102),(200,1072),(213,1050),(243,1000),(273,950),(297,900),(317,850),(332,800),(342,750),(347,700),(349,660),(345,620),(343,580),(342,540),(343,510)]
g=lambda P:[((x-20)*1.2,y*1.2) for x,y in P]
PU=PU0+g(PU1)+PU2+g(PU3)
IS=[(806,682),(820,660),(845,642),(880,633),(915,626),(940,612),(948,630),(943,670),(931,710),(916,750),(905,790),(901,840),(915,888),(945,943),(980,1000),(1020,1063),(1060,1125),(1095,1178),(1130,1218),(1165,1238),(1200,1248),(1235,1262),(1255,1290),(1266,1308),(1252,1330),(1225,1350),(1190,1368),(1150,1373),(1110,1366),(1080,1347),(1067,1322),(1070,1290),(1058,1250),(1040,1210),(1010,1160),(975,1100),(940,1040),(905,990),(870,952),(835,932),(790,921),(745,915),(710,901),(697,885),(710,870),(745,851),(768,836),(760,806),(735,790),(690,782),(655,779),(643,768),(650,740),(663,706),(680,693),(730,705),(785,696)]
IL=[(418,540),(430,517),(465,488),(520,455),(580,430),(620,415),(643,395),(648,370),(640,350),(610,335),(560,325),(510,330),(465,345),(437,363),(425,355),(428,300),(440,240),(465,180),(500,130),(540,95),(590,68),(640,54),(700,51),(760,58),(820,72),(880,100),(940,132),(1000,168),(1060,208),(1120,250),(1180,295),(1240,345),(1300,400),(1350,448),(1385,483),(1397,510),(1390,545),(1370,568),(1340,580),(1300,577),(1250,565),(1200,550),(1130,528),(1060,512),(1000,505),(950,510),(920,525),(905,545),(903,580),(915,612),(900,630),(870,600),(845,560),(820,525),(805,515),(750,520),(690,525),(650,540),(625,562),(608,612),(560,610),(515,597),(470,575),(435,560)]
o=lambda P:[(1100+x/1.2,1300+y/1.2) for x,y in P]
im=Image.open(W+'g1920/f_0083.png').convert('RGB'); d=ImageDraw.Draw(im)
for P,c in((PU,(220,0,0)),(IS,(0,60,220)),(IL,(0,140,0))): q=o(P); d.line(q+q[:1],fill=c,width=3)
C=(1100+735/1.2,1300+605/1.2); d.ellipse([C[0]-8,C[1]-8,C[0]+8,C[1]+8],outline=(255,0,255),width=3)
im.crop((1080,1300,2320,2580)).save(W+'ov_fig46.png')
mm=lambda P:np.array([[-(x-C[0])*F,-(y-C[1])*F] for x,y in o(P)])
pu,is_,il=mm(PU),mm(IS),mm(IL)
def far(P): D=np.linalg.norm(P[:,None]-P[None],axis=2); i=np.unravel_index(D.argmax(),D.shape); return round(D.max()),P[i[0]].round(),P[i[1]].round()
print('pubis longest',far(pu),'ischium longest',far(is_),'ilium longest',far(il))
top=pu[0]; low=pu[pu[:,1].argmin()]; print('pubis top front corner to lowest of boot',round(np.linalg.norm(top-low)),'boot length',round(np.linalg.norm(pu[PU.index((45,1455))]-pu[PU.index((561,1408))])))
t=is_[5]; l=is_[is_[:,1].argmin()]; print('ischium upper rear corner to lowest',round(np.linalg.norm(t-l)),'to rear tip',round(np.linalg.norm(t-is_[23])))
def turn(P,a): a=np.radians(a); return np.c_[P[:,0]*np.cos(a)-P[:,1]*np.sin(a),P[:,0]*np.sin(a)+P[:,1]*np.cos(a)]   # + = front end up
# compare the ilium with plate 10 (sacrum level): the two peduncles
own=json.load(open(W+'outlines_hand.json'))['ilium_left_USNM4734']['px']; q=np.array(own,float); q=np.c_[(q[:,0]-597)*.675,(544-q[:,1])*.675]
A10=np.array([[-94.5,4],[250,2]]); A46=np.array([il[np.argmin(np.hypot(il[:,0]+123,il[:,1]+15))],il[0]])
ang=lambda v:np.degrees(np.arctan2(v[1],v[0])); tl=ang(A46[1]-A46[0])-ang(A10[1]-A10[0]); print('peduncles',A46.round(),'turn of fig 46 against plate 10',round(tl,1))
res={}
for a in(0,-6,-9):
    p,i=turn(pu,a),turn(is_,a); print('turned',a,'boot front',p[PU.index((45,1455))].round(),'boot lowest',p[p[:,1].argmin()].round(),'boot rear',p[PU.index((561,1408))].round(),'ischium lowest',i[i[:,1].argmin()].round(),'ischium rear tip',i[23].round())
json.dump(dict(pubis=turn(pu,-6).round(1).tolist(),ischium=turn(is_,-6).round(1).tolist(),pubis_as_drawn=pu.round(1).tolist(),ischium_as_drawn=is_.round(1).tolist(),ilium_as_drawn=il.round(1).tolist()),open(W+'fig46.json','w'))

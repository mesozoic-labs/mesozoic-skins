"""Palaeoctopus newboldi holotype NHMUK C32324: outline of body and fins from Woodward 1896 pl. VI (natural size), overlay and measurements."""
import json, numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
W=K+'papers/woodward1896_qjgs/plate6.jpg'
S=64.0/np.hypot(1922-745,3140-2893)      # mm per px from the 64 mm across the fins given in the text
body_left=[(1230,2330),(1200,2400),(1155,2480),(1110,2535),(1060,2580),(1012,2632),(975,2665),(945,2700),(915,2750),(902,2800),(898,2868)]
fin_left=[(898,2868),(870,2874),(830,2879),(790,2880),(752,2884),(745,2893),(760,2912),(800,2950),(840,3000),(880,3035),(930,3075),(1000,3115)]
rear=[(1000,3115),(1040,3150),(1080,3185),(1130,3220),(1185,3258),(1240,3285),(1300,3300),(1360,3298),(1420,3285),(1480,3270),(1540,3248),(1585,3232)]
fin_right=[(1585,3232),(1650,3230),(1720,3205),(1800,3185),(1870,3178),(1905,3168),(1920,3152),(1922,3138),(1905,3120),(1860,3108),(1800,3085),(1760,3060),(1720,3040),(1690,3020)]
body_right=[(1690,3020),(1697,2960),(1697,2900),(1692,2830),(1680,2770),(1655,2700),(1620,2620),(1570,2560),(1510,2480),(1450,2410),(1425,2350),(1410,2290)]
mouth=(1395,2135); tip=(1310,3300)
u=np.array(mouth,float)-np.array(tip,float); L=np.hypot(*u); u/=L; v=np.array([u[1],-u[0]])   # v = animal's left?  computed below
# picture: arms up, seen from the back or the belly? sign convention only: +y = picture left
v=np.array([-1.0,0.0]) - np.dot([-1.0,0.0],u)*u; v/=np.hypot(*v)
def mm(p): q=np.array(p,float)-np.array(mouth,float); return np.c_[q@u,q@v]*S
def area(p): x,y=np.array(p).T; return .5*abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))
if __name__=='__main__':
    print('scale mm/px',S,'tip-mouth mm',L*S)
    allp=body_left+fin_left[1:]+rear[1:]+fin_right[1:]+body_right[1:]
    m=mm(allp)
    b=np.r_[mm(body_left),mm(rear),mm(body_right)]
    print('body breadth without fins',b[:,1].max()-b[:,1].min())
    for n,f in (('left',fin_left),('right',fin_right)):
        q=mm(f); a,c=q[0],q[-1]; root=np.hypot(*(a-c)); mid=(a+c)/2; tipi=np.argmax(np.hypot(*(q-mid).T)); t=q[tipi]
        print(n,'root ends x',a.round(1),c.round(1),'root length',round(root,1),'length mid-root to tip',round(np.hypot(*(t-mid)),1),'area',round(area(q),0),'tip',t.round(1))
        print('   dist from mantle tip of root ends', round(a[0]+L*S,1), round(c[0]+L*S,1))
    json.dump(dict(scale=S,outline=m.round(2).tolist(),fin_left=mm(fin_left).round(2).tolist(),fin_right=mm(fin_right).round(2).tolist(),body=np.r_[mm(body_left),mm(rear),mm(body_right)].round(2).tolist()),open(K+'work_fossils/pal/pal_woodward.json','w'))
    im=Image.open(W).convert('RGB'); d=ImageDraw.Draw(im)
    d.line(body_left+rear+body_right,fill=(255,0,0),width=5); d.line(fin_left,fill=(0,120,255),width=5); d.line(fin_right,fill=(0,120,255),width=5)
    for p in (mouth,tip): d.ellipse([p[0]-14,p[1]-14,p[0]+14,p[1]+14],outline=(0,160,0),width=5)
    im.crop((600,1950,2150,3450)).save(K+'figures/overlay_palaeoctopus_body_fins_woodward1896.png')

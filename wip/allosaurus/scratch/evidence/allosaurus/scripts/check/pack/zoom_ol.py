import json,numpy as np
from PIL import Image,ImageDraw
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=json.load(open(F+'skeleton.json'))['outlines']; H=json.load(open(F+'head.json'))['outlines']; S.update(H)
C=json.load(open(F+'work_check/outlines_clean.json'))
def win(k,box,cell=480):
    P=np.array(S[k]['points'],float); Q=np.array(C.get(k,S[k]['points'])); x0,x1,z0,z1=box; sc=min((cell-20)/(x1-x0),(cell-40)/(z1-z0))
    im=Image.new('RGB',(cell,cell),'white'); d=ImageDraw.Draw(im); f=lambda A:[(10+(a-x0)*sc,cell-10-(b-z0)*sc) for a,b in A]
    q=f(P); d.line(q+[q[0]],fill=(220,60,60),width=1); q=f(Q); d.line(q+[q[0]],fill=(0,80,0),width=2)
    step=20 if x1-x0>90 else 10
    for g in range(int(x0//step)*step,int(x1)+1,step): X=10+(g-x0)*sc; d.line([(X,cell-14),(X,cell-6)],fill=(0,0,200)); d.text((X,cell-26),str(g),fill=(0,0,200))
    for g in range(int(z0//step)*step,int(z1)+1,step): Z=cell-10-(g-z0)*sc; d.line([(2,Z),(10,Z)],fill=(0,0,200)); d.text((12,Z-5),str(g),fill=(0,0,200))
    d.text((40,2),k[:50],fill=(0,0,0)); return im
def ends(k,which,size):
    P=np.array(S[k]['points'],float); lo=P.min(0); hi=P.max(0)
    if which=='top': return (lo[0]-5,lo[0]-5+max(hi[0]-lo[0]+10,size),hi[1]-size,hi[1]+8)
    if which=='bottom': return (lo[0]-5,lo[0]-5+max(hi[0]-lo[0]+10,size),lo[1]-8,lo[1]+size)
L=[win('rib_1_CLQ',ends('rib_1_CLQ','top',120)),win('rib_9_CLQ',ends('rib_9_CLQ','top',120)),win('tibia_left_front_CLQ_scaled_to_USNM4734',ends('tibia_left_front_CLQ_scaled_to_USNM4734','bottom',120)),win('tibia_left_outer_CLQ_scaled_to_USNM4734',ends('tibia_left_outer_CLQ_scaled_to_USNM4734','bottom',120)),
 win('back_USNM4734_occiput',ends('back_USNM4734_occiput','top',220)),win('top_Madsen_composite',(-120,130,-160,160)),win('top_Madsen_composite',(100,640,-160,160)),win('fibula_outer_CLQ_scaled_to_USNM4734',ends('fibula_outer_CLQ_scaled_to_USNM4734','top',140))]
W=Image.new('RGB',(4*480,2*480))
for i,m in enumerate(L): W.paste(m,((i%4)*480,(i//4)*480))
W.save(F+'work_check/pages/ol_zoom.png')

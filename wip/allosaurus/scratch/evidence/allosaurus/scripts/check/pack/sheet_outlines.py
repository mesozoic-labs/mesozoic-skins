import json,numpy as np,sys
from PIL import Image,ImageDraw
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=json.load(open(F+'skeleton.json'))['outlines']; H=json.load(open(F+'head.json'))['outlines']; S.update(H)
def sheet(ids,out,W=1600,cols=4,cell=520):
    rows=(len(ids)+cols-1)//cols; im=Image.new('RGB',(W,rows*cell),'white'); d=ImageDraw.Draw(im); cw=W//cols
    for i,k in enumerate(ids):
        P=np.array(S[k]['points'],float); lo=P.min(0); e=np.ptp(P,axis=0); sc=min((cw-30)/e[0],(cell-50)/e[1]); x0=(i%cols)*cw+15; y0=(i//cols)*cell+cell-12
        q=[(x0+(a-lo[0])*sc,y0-(b-lo[1])*sc) for a,b in P]; d.line(q+[q[0]],fill=(20,20,20),width=2)
        for a,b in q: d.ellipse([a-1.5,b-1.5,a+1.5,b+1.5],fill=(200,30,30))
        d.text((x0,(i//cols)*cell+4),k[:44]+' %.0f'%e.max(),fill=(0,0,160))
    im.save(out)
if __name__=='__main__':
    a=['femur_left_front_CLQ_scaled_to_USNM4734','femur_left_outer_CLQ_scaled_to_USNM4734','femur_left_rear_CLQ_scaled_to_USNM4734','femur_left_inner_CLQ_scaled_to_USNM4734','tibia_left_outer_CLQ_scaled_to_USNM4734','tibia_left_front_CLQ_scaled_to_USNM4734','tibia_left_inner_CLQ_scaled_to_USNM4734','tibia_fibula_ankle_front_CLQ','fibula_outer_CLQ_scaled_to_USNM4734','humerus_left_front_CLQ_scaled_to_USNM4734','humerus_left_rear_CLQ_scaled_to_USNM4734','radius_CLQ_scaled_to_USNM4734']
    b=['ulna_CLQ_scaled_to_USNM4734','ilium_left_outer_CLQ_scaled_to_USNM4734','ilium_left_below_CLQ_scaled_to_USNM4734','ilium_right_above_CLQ_scaled_to_USNM4734','pubis_left_outer_CLQ_scaled_to_USNM4734','ischium_left_outer_CLQ_scaled_to_USNM4734','rib_1_CLQ','rib_3_CLQ','rib_5_CLQ','rib_7_CLQ','rib_9_CLQ','rib_11_CLQ']
    c=['rib_13_CLQ','scapula_left_outer_CLQ_scaled_to_USNM4734','scapulocoracoid_left_edge_CLQ','top_Madsen_composite','back_USNM4734_occiput','hand_claw_I_CLQ','hand_I_1_CLQ','hand_mc_II_CLQ','metatarsal_II_side_CLQ','metatarsal_III_side_CLQ','toe_claw_III_CLQ','toe_III_1_CLQ']
    for n,l in (('a',a),('b',b),('c',c)): sheet(l,F+'work_check/pages/ol_%s.png'%n)

# outlines: merge, check labels, replaced and new ones
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack')
from lib import *; import numpy as np
def chains():
    """vertebra middles in the final poses (tail limit, strike, head high)"""
    src=open(B+'scripts/check/poses.py').read().split('ap=lambda T,n,p')[0]; g={}; keep=sys.argv; sys.argv=['poses.py']; exec(src,g); sys.argv=keep; K=g['K']; pose=g['pose']; TL=g['TL']; UP=g['UP']; w=lambda k: TL(k,False)
    ap=lambda T,n,p: T[n][0]@np.array(p,float)+T[n][1]
    tail=lambda T: np.array([ap(T,'CD%d'%k,K.C['CD%d'%k]) for k in range(1,47) if 'CD%d'%k in K.C]+[ap(T,'CD%d'%max(k for k in range(1,47) if 'CD%d'%k in K.C),(-2.885,0,1.527))])
    neck=lambda T: np.array([ap(T,'D1',K.C['D1'])]+[ap(T,'C%d'%k,K.C['C%d'%k]) for k in range(13,0,-1)]+[ap(T,'skull',(2.483,0,1.239)),ap(T,'skull',(2.803,0,1.089))])
    t=pose(tside=w); s=pose(tside=lambda k:.7*w(k),tup=lambda k:1.5 if k<=14 else .7,nside=lambda k:5,nup=lambda k:.8 if k<=7 else 0,skull=(15,0),trunk=1.5); h=pose(nup=lambda k:1 if k>=8 else (2 if k>=5 else 3),skull=(0,10))
    d=pose(tup=lambda k:-1.8); u=pose(tup=lambda k:2)
    return dict(limit=tail(t),strike=tail(s),high=neck(h),down=tail(d),up=tail(u))
def build():
    S=load('skeleton.json')['outlines']; M=load('movement.json')['outlines']; F=load('surface.json')['outlines']; X=load('work_check/fixed.json'); R=X['rec']; FT=load('work_check/feet_final.json')
    O={}; log=[]
    def put(k,v,c,n): v=copy.deepcopy(v); v['check']=c; v['check_note']=n; O[k]=v
    def mk(points,axes,note,status='estimated',source='M15-S1',figure='computed by the checker from the corrected tables',scale='life size, mm'): return dict(source=source,figure=figure,scale=scale,axes=axes,points=[[round(float(a),1) for a in p] for p in points],status=status,note=note)
    st=R['body_stations']; hs=R['head_stations']; HL=R['limb_slices']['hind_left']; FL=R['limb_slices']['fore_left']
    for k,v in S.items():
        if k.startswith('section_skin'): put(k,v,'confirmed','bones of the checked file lie inside it')
        elif k in('skin_side_outline','skin_top_outline') or k.startswith(('skin_hind_limb','skin_fore_limb')): continue
        elif k.startswith('plate_') : put(k,v,'confirmed','overlay on the photograph looked at'+('; the replica of the museum, not a fossil' if k.startswith('plate_14') and 'type' not in k and 'TYPE' not in k else ''))
        elif k.startswith('spike'): put(k,v,'confirmed','overlay on the photograph looked at')
        elif k.startswith(('B15','D25','spine_line_dem')): put(k,v,'confirmed','overlay looked at; published drawing, comparison only')
        else: put(k,v,'confirmed','overlay or projection of the scan looked at')
    for k,v in X['outlines'].items():
        v=copy.deepcopy(v) if isinstance(v,dict) else mk(v,'y to the animal\'s left, z height above the ground','skin section at this x; left half and right half'); v['source']='M15-S1'; v['figure']='computed by the checker'; put(k,v,'corrected','new or widened section: before, bones of the shoulder girdle, ribs or hip blade stood out here')
    x=[q['x'] for q in st]+[q['x'] for q in hs]; top=[q['top'] for q in st]+[q['top'] for q in hs]; bot=[q['bottom'] for q in st]+[q['bottom'] for q in hs]; hw=[q['half_width'] for q in st]+[q['half_width'] for q in hs]
    o=np.argsort(x); P=[(1000*x[i],1000*top[i]) for i in o]+[(1000*x[i],1000*bot[i]) for i in o[::-1]]
    put('skin_side_outline',mk(P,'x forward from the hip joint, z height above the ground','body, neck, head and tail without limbs, plates and spikes; along the back from the tail tip to the beak, then back along the underside'),'corrected','drawn again from the corrected stations')
    P=[(1000*x[i],1000*hw[i]) for i in o]+[(1000*x[i],-1000*hw[i]) for i in o[::-1]]
    put('skin_top_outline',mk(P,'x forward from the hip joint, y to the left','greatest width of the body without limbs; left side first'),'corrected','drawn again from the corrected stations')
    FT_NOTE={'hind':'drawn before the foot is turned outward: below z 330 mm turn it by the column turned_outward_deg of recommendation.limb_slices','fore':'the lowest rows already show the hand turned 20 degrees outward'}
    for nm,L in (('hind',HL),('fore',FL)):
        put('skin_%s_limb_side_L'%nm,mk([(1000*q['x_rear'],1000*q['z']) for q in L]+[(1000*q['x_front'],1000*q['z']) for q in L[::-1]],'x forward, z height','left limb, rear edge from the top down, then front edge from the ground up; '+FT_NOTE[nm]),'corrected','drawn again from the corrected slices')
        put('skin_%s_limb_front_L'%nm,mk([(1000*q['y_inner'],1000*q['z']) for q in L]+[(1000*q['y_outer'],1000*q['z']) for q in L[::-1]],'y to the left, z height','left limb, inner edge from the top down, then outer edge from the ground up; '+FT_NOTE[nm]),'corrected','drawn again from the corrected slices')
    C=chains(); names={'tail_top_limit_left':('limit',(0,1),'vertebra middles Cd1 to Cd46 and the tail tip, tail bent to the left limit of 139.5 deg'),'tail_top_strike':('strike',(0,1),'the same points, tail raised to strike, 98 deg to the left'),'tail_side_strike':('strike',(0,2),'the same pose from the side'),'tail_side_limit_up':('up',(0,2),'tail 2 deg per joint up'),'tail_side_limit_down':('down',(0,2),'tail 1.8 deg per joint down; the tip stays above the ground'),'neck_side_head_high':('high',(0,2),'middles of D1, C13 ... C1, head joint, beak tip: neck 1 / 2 / 3 deg per joint up, skull 10 up')}
    for k,v in M.items():
        if k in names or k=='tail_height_strike': continue
        put(k,v,'confirmed','recomputed or overlay looked at')
    for k,(c,ax,n) in names.items(): put(k,mk(1000*C[c][:,ax],'x forward, '+('y to the left' if ax[1]==1 else 'z height'),n),'corrected','computed again with the final joint limits')
    for k,v in F.items():
        if k.startswith(('plan_sole_','plan_hoof_hind_right','plan_hoof_fore_right')): continue
        if k.startswith('spike_') and k.endswith('living_horn'):
            v=copy.deepcopy(v); p=np.array(v['points'],float); L=p[:,1].max(); n=L-50; y0=.5*L; y=p[:,1]; p[:,1]=np.where(y>y0,y0+(y-y0)*(n-y0)/(L-y0),y); v['points']=[[round(float(a),1),round(float(b),1)] for a,b in p]; v['source']='M15 G14 GA20'; v['figure']='bone: Fig. 84 of M15; horn chosen'
            v['note']='Same axes as the bone outline: x toward the front edge, y along the spike from the lowest bone point. Horn 40 mm beyond the completed bone tip (about 30 mm of bone are lost)'; put(k,v,'corrected','whole length %d instead of %d mm: horn 40 instead of 90 mm beyond the bone, see conflicts'%(round(n),round(L))); log.append((k,round(L),round(n)))
        elif k.startswith(('plan_eye','plan_nostril','plan_ear','plan_brow','plan_beak','plan_mouth')): put(k,v,'confirmed','picture looked at; chosen shape on the measured skull')
        elif k.startswith(('region_','fold_','set_')): put(k,v,'confirmed','picture looked at; chosen plan, lies on the corrected body')
        elif k.endswith('living_horn'): put(k,v,'confirmed','picture looked at; horn chosen, bone measured')
        else: put(k,v,'confirmed','overlay on the figure looked at')
    for k,v in FT['outlines'].items():
        pts=v['points'] if isinstance(v,dict) else v
        put(k,mk(pts,'x forward from the hip joint, y to the left; seen from above, standing pose, LEFT foot (mirror y for the right)','final sole and hooves in world axes, foot turned 20 deg outward'+('' if 'sole' in k else '; the hoof covers the tip of the toe bone'),source='M15 G14 Guillaume2022 Castanera2024',figure='figures/chk_feet_final.png'),'corrected','replaces plan_sole_* and plan_hoof_* of the surface part')
    return walk(O),log
if __name__=='__main__':
    import collections; O,l=build(); print(len(O),collections.Counter(v['check'] for v in O.values()),l); print([k for k,v in O.items() if v['check']=='corrected'])
    for k in ('tail_top_limit_left','tail_top_strike','tail_side_limit_down','neck_side_head_high','left_hind_sole'): print(k,O[k]['points'][0],O[k]['points'][-1],len(O[k]['points']))

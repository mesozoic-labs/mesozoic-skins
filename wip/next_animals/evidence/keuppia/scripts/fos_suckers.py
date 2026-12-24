"""Suckers drawn on the holotype (fig. 2B): spacing and size along the arm in mm; crotches between the arms; arm table at 0.1388 mm/px, origin = mouth."""
import sys,json,io,contextlib; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import mm,dens
from fos_drawing import D,A
from scipy.spatial import cKDTree
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
S={}
yl=[377.5,364.5,354,344,334.5,326.5,319,312,304,297,290,282.5,275.5,269.5,264,258,253,247.7,242.2,237.3,232.5,227.5,223.5,218.7]; yr=[378.5,365,354,344,335,326,317.5,310,303,296,290,283,275.5,269,263.3,258.2,253,247.5,242,237,231.5,226.5,222.5]
S['IV_left']=dict(L=[(np.interp(y,[218,378],[596,603]),y) for y in yl],R=[(np.interp(y,[222,379],[600,610]),y) for y in yr])
S['III_left']=dict(L=[(551.5,354.5),(550,348.2),(548,341.5),(546,334.5),(544.3,328.5),(542.7,322.3),(541.5,316.5),(540,310.3),(538.3,305.3),(537,300.3),(535.7,294.5),(533.5,289.7),(532.2,285.5),(531,281.3),(529,276.6),(527.6,271.8),(526,267.5),(525,264),(523.8,260.3),(522.8,256.4),(522,252.5),(521,249.3),(520.3,245.5)],
 R=[(556.3,347.7),(554.3,341),(552,333),(549.5,327),(548.3,320.8),(546,314.2),(544.6,308.8),(542.5,303.3),(541.5,298),(540,292.3),(537,287.3),(536.3,282.7),(534.5,278.6),(532.6,274),(531.3,269.5),(529,266.3),(528,262.5),(526.8,258.5),(525.5,255),(524.7,251.3),(524,247.5)])
S['III_right']=dict(L=[(745.5,319),(746.3,313),(748.3,306.5),(751,295.5),(753.5,288),(756,279.5),(758.5,271.8),(759.5,264.3),(760,257),(763,250),(766,242),(768.7,234),(770.7,227.3)],
 R=[(744,348.3),(746,339.2),(748.5,331),(750.2,324),(752.5,315.3),(753.7,308.3),(757.5,297),(760.7,289),(763.8,281),(765.7,271.8),(766.8,264.6),(767.3,257),(769.7,250),(771.7,243),(774,235.3),(776,228.3)])
def arm(n):
    a=A[n]; o=mm(dens(a['outer'],300)); i=mm(dens(a['inner'],300)); t=cKDTree(i); d,j=t.query(o); k=(j>0)&(j<299); m=(o[k]+i[j[k]])/2; w=d[k]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(m,axis=0).T))]; gap=np.hypot(*m[0]); return m,w,s,gap
if __name__=='__main__':
    out={}
    for n in A:
        m,w,s,g=arm(n); L=s[-1]
        st=np.arange(0,L,10); print(f"{n:9s} start x {m[0,0]:.1f} y {m[0,1]:.1f} gap {g:.1f} drawn {L:.1f} mouth-tip {L+g:.1f}  widths/10mm:",' '.join(f"{np.interp(q,s,w):.1f}" for q in st))
        solid=A[n].get('solid_to_y'); 
        # length to the last solid (preserved) point
        ys=dens(A[n]['outer'],300)[:,1]; o=mm(dens(A[n]['outer'],300)); so=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))]
        kk=np.argmax(ys<solid) if (ys<solid).any() else len(ys)-1
        print('     preserved (solid line) to', round(so[kk]+g,1),'mm from the mouth of',round(so[-1]+g,1))
        q=np.linspace(0,L,19); out[n]=dict(start_gap=round(g,1),centre=[[round(float(np.interp(v,s,m[:,0])),1),round(float(np.interp(v,s,m[:,1])),1)] for v in q],stations=[round(float(v+g),1) for v in st],width=[round(float(np.interp(v,s,w)),1) for v in st],mouth_to_tip=round(L+g,1),preserved=round(so[kk]+g,1))
    for n,dct in S.items():
        m,w,s,g=arm(n); t=cKDTree(m)
        for c in 'LR':
            p=mm(dct[c]); d,j=t.query(p); a=s[j]+g; o=np.argsort(a); p=p[o]; a=a[o]; pit=np.hypot(*np.diff(p,axis=0).T)
            print(n,c,'n',len(a),'from',round(a[0],1),'to',round(a[-1],1),'pitch',' '.join(f"{v:.2f}" for v in pit))
            out.setdefault('suckers',{})[n+'_'+c]=dict(from_mouth=[round(float(v),1) for v in a],xy=[[round(float(u),1),round(float(v),1)] for u,v in p])
        L=mm(dct['L']);R=mm(dct['R']); tr=cKDTree(R); dd,_=tr.query(L); print('   distance between the columns',np.round(dd,2)[:24])
    # crotches: neighbours across the picture
    order=['III_left','II_left','IV_left','IV_right','I_left','I_right','II_right','III_right']
    for a,b in zip(order,order[1:]):
        ia=mm(dens(A[a]['inner'],300)); ob=mm(dens(A[b]['outer'],300)); 
        ia0,ob0=ia[0],ob[0]; print(a,b,'inner edge starts',np.round(ia0,1),round(float(np.hypot(*ia0)),1),'outer edge starts',np.round(ob0,1),round(float(np.hypot(*ob0)),1))
    json.dump(out,open(K+'work_fossils/holo/arm_table.json','w'))

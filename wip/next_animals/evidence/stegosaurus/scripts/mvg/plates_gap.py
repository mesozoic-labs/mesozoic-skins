"""Rest distance of neighbouring plates in the final recommended skeleton, where the closest points lie, and how much a base set a little farther out,
or a little more outward tilt, helps in the critical poses (own code; reads the other researcher's files only)."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg']
from plates_rec import *
X={num(n):pts(n,16000) for n in pl}; se={k:COL.index(rec[k]['over_vertebra']) for k in X}; sgn={k:1 if rec[k]['side']=='left' else -1 for k in X}
def dist(a,b,u,s_,out=0.,tilt=0.):
    A,B=X[a],X[b][:7000]
    if out or tilt:
        def mv(q,k):
            c=np.array(rec[k]['base_middle_bone']); fw=np.array(rec[k]['forward_unit']); an=np.radians(tilt)*(-sgn[k]); K=np.array([[0,-fw[2],fw[1]],[fw[2],0,-fw[0]],[-fw[1],fw[0],0]]); Rm=np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
            return (q-c)@Rm.T+c+np.array([0,sgn[k]*out,0])
        A,B=mv(A,a),mv(B,b)
    R,t=relt(se[a],se[b],u,s_); q=B@R.T+t; d,i=cKDTree(A).query(q,distance_upper_bound=3.); j=int(np.argmin(d)); return 1000*float(d[j]),A[i[j]]
if __name__=='__main__':
    if sys.argv[1]=='rest':
        for a in range(int(sys.argv[2]),int(sys.argv[3])+1):
            for b in(a+1,a+2):
                if b not in X: continue
                d,p=dist(a,b,{},{}); fw=np.array(rec[a]['forward_unit']); up=np.array(rec[a]['up_unit']); h=(p-np.array(rec[a]['base_middle_bone']))@up
                if d<120: print('%d-%d rest %.0f mm, closest point %.0f mm above the base line of plate %d (skin line at %.0f), height %.0f, x %.2f'%(a,b,d,1000*h,a,1000*rec[a]['in_the_skin_m'],1000*rec[a]['height_m'],p[0]))
    if sys.argv[1]=='help':
        C=[((5,6),'neck 6 right'),((5,6),'neck up 2/4'),((5,6),'neck up 2/4 + 6 right'),((7,9),'neck up 2/4'),((6,8),'neck up 2/4'),((6,8),'neck up 2/4 + 6 left'),((13,14),'tail limit left'),((13,14),'strike left'),((13,14),'strike full left'),((13,14),'tail up 2 + left'),((17,18),'tail limit right'),((17,18),'strike right'),((17,18),'strike full right'),((18,19),'tail limit left'),((15,16),'tail up 2 + right')]
        for (a,b),nm in C:
            u,s_=POSES[nm]; print('%d-%d %-22s'%(a,b,nm),'as placed %.0f'%dist(a,b,u,s_)[0],'| base 5 / 10 / 15 mm farther out:',' '.join('%.0f'%dist(a,b,u,s_,o)[0] for o in(.005,.010,.015)),'| 5 deg more tilt: %.0f'%dist(a,b,u,s_,0,5)[0],'| both 10 mm and 5 deg: %.0f'%dist(a,b,u,s_,.01,5)[0],flush=True)
    if sys.argv[1]=='where':
        C=[((5,6),'neck 6 right'),((5,6),'neck up 2/4'),((6,8),'neck up 2/4 + 6 left'),((7,9),'neck up 2/4'),((13,14),'tail limit left'),((13,14),'strike left'),((13,14),'tail up 2 + left'),((17,18),'tail limit right'),((18,19),'tail limit left')]
        for (a,b),nm in C:
            u,s_=POSES[nm]; d,p=dist(a,b,u,s_); up=np.array(rec[a]['up_unit']); h=(p-np.array(rec[a]['base_middle_bone']))@up; R,t=relt(se[a],se[b],u,s_)
            B=X[b]@R.T+t; q=B[np.argmin(np.linalg.norm(B-p,axis=1))]; q0=(q-t)@R; hb=(q0-np.array(rec[b]['base_middle_bone']))@np.array(rec[b]['up_unit'])
            print('%d-%d %-22s %.0f mm; on plate %d %.0f mm above its base line (skin at %.0f), on plate %d %.0f mm (skin at %.0f)'%(a,b,nm,d,a,1000*h,1000*rec[a]['in_the_skin_m'],b,1000*hb,1000*rec[b]['in_the_skin_m']),flush=True)

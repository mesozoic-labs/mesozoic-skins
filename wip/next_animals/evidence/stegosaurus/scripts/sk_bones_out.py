"""The sculptor's bone file: Sophie's scanned bones in the recommended standing pose, plates and spikes turned and moved to their recommended places. Metres, world axes (x forward, 0 under the hips; y left; z up)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_plates_fig import seg; from sk_plate_fit_lib import *; from sk_rec import rec,sp
from sk_render import render,grid; from PIL import Image
Z=np.load(OUT+'posed.npz'); V,F,fr,part=Z['V'],Z['F'],Z['fr'],Z['part'].astype(str)
NAME={0:'hip_block',11:'skull',28:'jaw',37:'pubis_R',34:'pubis_L',51:'ischium_R',55:'ischium_L',49:'coracoid_R_replica',40:'C1_C2_CV3',92:'CV4',85:'CV5',83:'CV6',35:'CV7_CV8',82:'CV9',68:'CV10',67:'CV11',57:'CV12',44:'CV13',47:'D1',31:'D2',36:'D3',29:'D4',32:'D5',15:'D6_and_rib_R',24:'D7',3:'D8_D9_D10',22:'D11',26:'D12',30:'D13',8:'CD2_CD4',41:'CD5',45:'CD6',52:'CD7',17:'CD8_CD9',53:'CD10',70:'CD11',33:'CD12_CD13',84:'CD14',87:'CD15',95:'CD16',96:'CD17',94:'CD18',54:'CD19_CD20',25:'CD21_CD23',106:'CD24',105:'CD25',74:'CD26_CD28',111:'CD29',120:'CD30',125:'CD31',128:'CD32',139:'CD33',144:'CD34',148:'CD35',170:'CD36',129:'CD37_CD38',146:'CD39',203:'CD40',206:'CD41',215:'CD42',204:'CD43',216:'CD44',223:'CD45',225:'CD46'}
for s,L in (('L',[1,64,73,65,56,62,58,75,61,71,72,89,103]),('R',[126,86,81,50,48,None,46,42,60,63,78,69,88])):
    for i,r in enumerate(L,1):
        if r is not None: NAME[r]='rib_D%d_%s'%(i,s)
arm={v:'plate_%02d'%k for k,v in PL.items()}; arm.update({v:'spike_'+k for k,v in SP.items()}); arm[PL[14]]='plate_14_AFTER_THE_TYPE'
names=[]; idx={}; bone=np.zeros(len(F),np.int16)
def nid(n):
    if n not in idx: idx[n]=len(names); names.append(n)
    return idx[n]
ax=[r for r in np.unique(fr[part=='axial']) if r>=0 and r not in arm and r not in NAME]; cx={r:V[np.unique(F[(fr==r)&(part=='axial')])].mean(0) for r in ax}
for i,r in enumerate(sorted([r for r in ax if cx[r][0]>1.4],key=lambda r:-cx[r][0]),1): NAME[r]='neck_rib_%02d_%s'%(i,'L' if cx[r][1]>0 else 'R')
for i,r in enumerate(sorted([r for r in ax if cx[r][0]<0],key=lambda r:-cx[r][0]),1): NAME[r]='chevron_%02d'%i
ok0=fr>=0; F,fr,part=F[ok0],fr[ok0],part[ok0]
key=np.char.add(np.char.add(part,'|'),fr.astype(str)); uk,inv=np.unique(key,return_inverse=True); kn=[]
for k in uk:
    pt,r=k.split('|'); r=int(r); kn.append(nid((pt if pt!='axial' else arm.get(r) or NAME.get(r) or 'small_piece_%d'%r)))
bone=np.array(kn,np.int16)[inv]
V=V.copy()
# plates: scan -> frame of the photograph -> recommended place
L0=load(True); V0,F0,fr0,C0,cr0=L0['V'],L0['F'],L0['fr'],L0['C'],L0['cr']; fit=json.load(open(OUT+'plate_fit.json')); T=json.load(open(OUT+'plate_true.json')); AR=json.load(open(OUT+'armour.json')); cache={}
def w8(P,f):
    y0,H=P[:,1].min(),np.ptp(P[:,1]); y=y0+f*H; q=np.r_[P,P[:1]]; xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(q[:-1],q[1:]) if (a[1]-y)*(b[1]-y)<0]; return min(xs),max(xs)
newV=[]; newF=[]; newB=[]; off=len(V); drop=np.isin(fr,list(PL.values())+list(SP.values()))
for n in range(1,20):
    if n==14:      # lost plate: lens shaped sheet from the outline of the type
        from sk_rec import P14; R=rec[n]; lf=np.cross(R['up'],R['f']); r=PL[n]; q=resample(P14,160); c=np.array([0,.45*q[:,1].max()]); m=len(q); rings=[(1.,0.),(.93,4.),(.6,7.),(.25,8.)]
        X=np.concatenate([np.c_[c+(q-c)*a,np.full(m,sg*t)] for sg in (1,-1) for a,t in rings]+[np.array([[c[0],c[1],8.],[c[0],c[1],-8.]])]); T14=[]
        for h in (0,1):
            o0=h*4*m; ce=8*m+h
            for a in range(3):
                for i in range(m):
                    j=(i+1)%m; A0,B0,C0_,D0=o0+a*m+i,o0+a*m+j,o0+(a+1)*m+i,o0+(a+1)*m+j; tt=[(A0,B0,D0),(A0,D0,C0_)]; T14+=tt if h==0 else [t[::-1] for t in tt]
            for i in range(m): t=(o0+3*m+i,o0+3*m+(i+1)%m,ce); T14.append(t if h==0 else t[::-1])
        W=np.array(R['base_bottom'])+X[:,:1]/1000*R['f']+X[:,1:2]/1000*R['up']+X[:,2:]/1000*lf; newV.append(W); newF.append(np.array(T14)+off); newB+=[nid(arm[r])]*len(T14); off+=len(W); print('plate 14 after the type, box',np.round(W.min(0),3),np.round(W.max(0),3)); continue
    r=PL[n]; o,f,u,nn=plane(C0[cr0==r]); ft=F0[fr0==r]; k,iv=np.unique(ft,return_inverse=True); P0=V0[k]-o; U=np.c_[P0@f,P0@u]; w=P0@nn*10000.
    if str(n) in fit:
        q=fit[str(n)]
        if q['fig'] not in cache: cache[q['fig']]=seg(q['fig'])
        im,lab,comps=cache[q['fig']]; c=contour(lab==q['comp']); s=-1 if q['side']=='left' else 1; mm=T[str(n)]['mmpp']; m=q.get('mirror',1); q0=resample(c*np.array([m*s,-1]),900).mean(0); a=np.radians(q['rot']); cs,sn=np.cos(a),np.sin(a); M=np.array([[cs,sn],[-sn,cs]])
        px=((U-np.array(q['shift']))/q['units_per_px'])@M.T+q0; px=px/np.array([m*s,-1]); X=np.c_[px[:,0]*s*mm,-px[:,1]*mm]; P=resample(np.c_[c[:,0]*s*mm,-c[:,1]*mm],400); b=w8(P,.08); X=X-[(b[0]+b[1])/2,P[:,1].min()]; w=w*(mm/(q['units_per_px']*10000))*m
    else:
        O=np.array(AR[str(n)]['outline'])*1000; X=U*10000.; X=X-X.min(0)+O.min(0)
    A=np.c_[U,np.ones(len(U))]; B=np.linalg.lstsq(A,X,rcond=None)[0][:2]; det=np.linalg.det(B); R=rec[n]; lf=np.cross(R['up'],R['f']); 
    assert (det>0)==(not(str(n) in fit and fit[str(n)].get('mirror',1)<0)),(n,det)
    W=np.array(R['base_bottom'])+X[:,:1]/1000*R['f']+X[:,1:]/1000*R['up']+w[:,None]/1000*lf
    newV.append(W); newF.append(iv.reshape(ft.shape)+off); newB+= [nid(arm[r])]*len(ft); off+=len(W)
    H=X[:,1].max(); print('plate %2d box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'%(n,*np.c_[W.min(0),W.max(0)].ravel()))
SPK=json.load(open(OUT+'spikes.json'))
for k,r in SP.items():
    ft=F[fr==r]; kk,iv=np.unique(ft,return_inverse=True); P=V[kk]; i=int(k[1]); m=np.array([1,1 if k[0]=='L' else -1,1]); d1=np.array(SPK[k]['dir']); d2=sp[i]['dir']*m; v=np.cross(d1,d2); c=d1@d2; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); R=np.eye(3)+K+K@K/(1+c); W=(P-np.array(SPK[k]['base']))@R.T+sp[i]['base']*m
    newV.append(W); newF.append(iv.reshape(ft.shape)+off); newB+=[nid(arm[r])]*len(ft); off+=len(W)
V2=np.concatenate([V]+newV); F2=np.concatenate([F[~drop]]+newF); B2=np.concatenate([bone[~drop],np.array(newB,np.int16)])
k,iv=np.unique(F2,return_inverse=True); V2=V2[k]; F2=iv.reshape(F2.shape); print(V2.shape,F2.shape,len(names))
np.savez_compressed(E+'standing_bones_sophie.npz',v=V2.astype(np.float32),f=F2.astype(np.int32),bone=B2,names=np.array(names))
# light copy: vertices of each bone merged on a 6 mm grid
g=.006; ky=np.zeros(len(V2),np.int64); vb=np.zeros(len(V2),np.int64); vb[F2.ravel()]=np.repeat(B2,3); q=np.floor(V2/g).astype(np.int64)-np.floor(V2.min(0)/g).astype(np.int64); ky=((vb*2000+q[:,0])*2000+q[:,1])*2000+q[:,2]; uq,iv2=np.unique(ky,return_inverse=True); cnt=np.bincount(iv2); VL=np.stack([np.bincount(iv2,V2[:,j])/cnt for j in range(3)],1); FL=iv2[F2]; ok=(FL[:,0]!=FL[:,1])&(FL[:,1]!=FL[:,2])&(FL[:,0]!=FL[:,2]); FL,BL=FL[ok],B2[ok]; _,first=np.unique(np.sort(FL,1),axis=0,return_index=True); FL,BL=FL[first],BL[first]; print('light',VL.shape,FL.shape)
np.savez_compressed(E+'standing_bones_sophie_lite.npz',v=VL.astype(np.float32),f=FL.astype(np.int32),bone=BL,names=np.array(names))
nm=np.array(names)[B2]; pl=np.char.startswith(nm,'plate'); col=np.where(pl[:,None],np.array([222,190,150]),np.array([205,200,185])); col[np.char.startswith(nm,'spike')]=[190,150,120]; left=np.char.endswith(nm,'_L')
for right,up,res,box,fn,ok in (((1,0,0),(0,0,1),380,(-2.95,3.,-.05,2.6),'bones_side',~left),((1,0,0),(0,1,0),380,(-2.95,3.,-.75,.75),'bones_top',np.ones(len(F2),bool)),((0,1,0),(0,0,1),520,(-.8,.8,-.05,2.6),'bones_front',np.ones(len(F2),bool))):
    im,info=render(V2,F2[ok],right,up,res,box,col[ok]); grid(im,info,.25,100,fs=13).save(OUT+fn+'.png')

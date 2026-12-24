import numpy as np
K=np.array([[1186.3,652.9],[1345.5,695.8],[1564.4,754.8],[1220.3,782.1],[1053.9,633.3],[1811.1,932.1]])
R=np.array([[326.9,197.0],[308.0,272.4],[279.7,373.1],[266.4,214.0],[335.2,135.2],[197.6,489.2]])
# similarity R = s*Rot*K + t  (Umeyama)
def umeyama(A,B):
    ma,mb=A.mean(0),B.mean(0); a,b=A-ma,B-mb
    U,D,Vt=np.linalg.svd(b.T@a/len(A)); S=np.eye(2)
    if np.linalg.det(U)*np.linalg.det(Vt)<0: S[1,1]=-1
    Rm=U@S@Vt; s=np.trace(np.diag(D)@S)/a.var(0).sum(); t=mb-s*Rm@ma
    return s,Rm,t
s,Rm,t=umeyama(K,R); res=R-(s*(Rm@K.T).T+t)
print('scale 8c px per 1k px',s,'rot deg',np.degrees(np.arctan2(Rm[1,0],Rm[0,0])),'det',np.linalg.det(Rm)); print('residual px in 8c',np.round(res,1),'rms',np.sqrt((res**2).sum(1).mean()))
ppmm=43.6
print('fig 8c scale from the bar of 1k: %.2f px/mm = %.4f mm/px; from printed x1.5 at 300 ppi: %.2f px/mm = %.4f mm/px'%(s*ppmm,1/(s*ppmm),300*1.5/25.4,25.4/450))
print('printed magnification that would fit: x%.2f'%(s*ppmm*25.4/300))
# full affine to see the anisotropy
A=np.c_[K,np.ones(len(K))]; X,_,_,_=np.linalg.lstsq(A,R,rcond=None); M=X[:2].T; print('singular values of the affine',np.linalg.svd(M)[1])

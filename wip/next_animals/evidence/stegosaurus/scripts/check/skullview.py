# orthographic shaded views of the scanned head at several turns, to compare with the photograph of the mount
import numpy as np
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(B+'papers/maidment2015/u3d/mesh_welded.npz'); V=z['v'].astype(float)*10000; F=z['f']; L=z['lab']; rows=np.load(B+'papers/maidment2015/u3d/comp_rows.npy',allow_pickle=True)
V=np.c_[-V[:,1],V[:,0],V[:,2]]
lab=int(rows[11][1]); f=F[L[F[:,0]]==lab]; idx=np.unique(f); P=V[idx]; m=-np.ones(len(V),int); m[idx]=np.arange(len(idx)); f=m[f]
c=P.mean(0); u,s,vt=np.linalg.svd(P-c,full_matrices=False); a=vt[0]*np.sign(vt[0][0]); print('axis',a.round(3),'length',np.ptp((P-c)@a).round(1), 'n',len(P),'yaw',np.degrees(np.arctan2(a[1],a[0])).round(1),'pitch',np.degrees(np.arcsin(a[2])).round(1))
def view(yaw_view,scale=2.2):
    # camera looks along +y turned by yaw_view about z (0 = from the right side straight across the mount)
    t=np.radians(yaw_view); d=np.array([np.sin(t),np.cos(t),0]); r=np.array([np.cos(t),-np.sin(t),0]); up=np.array([0,0,1.])
    Q=P-c; x=Q@r; y=Q@up; dep=Q@d
    X=(x-x.min())*scale+10; Y=(y.max()-y)*scale+10; W,H=int(X.max()+12),int(Y.max()+12); zb=np.full((H,W),1e9); im=np.full((H,W),255,np.uint8)
    n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    li=np.array([.3,-.5,.8]); li/=np.linalg.norm(li); sh=(60+150*np.abs(n@li)).astype(np.uint8)
    for k,(i,j,l) in enumerate(f):
        xs,ys,ds=X[[i,j,l]],Y[[i,j,l]],dep[[i,j,l]]; x0,x1=int(xs.min()),int(np.ceil(xs.max())); y0,y1=int(ys.min()),int(np.ceil(ys.max()))
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); D=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
        if abs(D)<1e-9: continue
        w0=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/D; w1=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/D; w2=1-w0-w1
        q=(w0>=-.01)&(w1>=-.01)&(w2>=-.01); dd=w0*ds[0]+w1*ds[1]+w2*ds[2]; b=q&(dd<zb[y0:y1+1,x0:x1+1]); zb[y0:y1+1,x0:x1+1][b]=dd[b]; im[y0:y1+1,x0:x1+1][b]=sh[k]
    return Image.fromarray(im)
ims=[(q,view(q)) for q in (0,-10,-20,-30,-40,10)]
W=max(i.width for _,i in ims)*2+10; H=sum(max(ims[k][1].height,ims[k+1][1].height)+16 for k in (0,2,4)); S=Image.new('L',(W,H),255); d=ImageDraw.Draw(S); y=0
for k in (0,2,4):
    for j in (0,1): S.paste(ims[k+j][1],(j*(W//2),y+14)); d.text((j*(W//2)+4,y+1),'camera turned %d deg'%ims[k+j][0],fill=0)
    y+=max(ims[k][1].height,ims[k+1][1].height)+16
S.save(B+'work_check/look/skull_turns.png'); print(S.size)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from splat import *; from PIL import Image,ImageDraw,ImageFont
W=sys.argv[1]
c=np.load(W+'/cloud_raw.npy').astype(np.float64); l=np.load(W+'/cloud_lab.npy'); rows=np.load(W+'/comp_rows.npy')
rank=np.full(int(rows[:,1].max())+500,-1); rank[rows[:,1].astype(int)]=rows[:,0].astype(int)
R=rank[l]
X,Y,Z=np.eye(3)
rng=np.random.default_rng(3); cols=rng.integers(90,235,(300,3))
def view(u,v,d,box,res,out,sel=None,minsz=0):
    m=np.ones(len(c),bool) if sel is None else sel
    P=c[m]; r=R[m]
    zz,ii=zbuf(P,u,v,d,*box,res); zz,ii=fill(zz,ii,1); s=shade(zz,res,(255,255,255))[...,0]/255.
    im=np.full(zz.shape+(3,),255,np.uint8); mm=ii>=0; im[mm]=(cols[r[ii[mm]]]*s[mm][:,None]).astype(np.uint8)
    I=Image.fromarray(im); dr=ImageDraw.Draw(I); f=ImageFont.load_default(size=13)
    lab=np.where(mm,r[np.maximum(ii,0)],-1)
    for k in np.unique(lab[lab>=0]):
        jj,kk=np.nonzero(lab==k)
        if len(jj)<minsz: continue
        # visible pixel nearest to centroid
        cy,cx=jj.mean(),kk.mean(); q=np.argmin((jj-cy)**2+(kk-cx)**2)
        dr.text((kk[q]-6,jj[q]-7),str(k),fill=(0,0,0),font=f)
    I.save(out); print(out,I.size)
if __name__=='__main__':
    view(Y,Z,X,(-.235,-.09,-.145,.075),9000,W+'/lab_front_left.png')
    view(-Y,Z,-X,(.09-.01,.235,-.145,.075),9000,W+'/lab_front_right.png')
    view(Y,Z,X,(-.09,.09,-.145,.13),6500,W+'/lab_mid_left.png')
    view(Y,Z,X,(.02,.235,-.03,.145),8000,W+'/lab_tail_left.png')
    view(Y,-X,Z,(-.235,.235,-.09,.09),4000,W+'/lab_top.png')

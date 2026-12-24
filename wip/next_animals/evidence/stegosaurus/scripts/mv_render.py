import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from splat import zbuf,fill,shade; from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/maidment2015/u3d/'
OUT='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'
c=np.load(D+'cloud_raw.npy').astype(np.float64); l=np.load(D+'cloud_lab.npy'); rows=np.load(D+'comp_rows.npy')
rank=np.full(int(rows[:,1].max())+500,-1); rank[rows[:,1].astype(int)]=rows[:,0].astype(int); R=rank[l]
A=np.stack([-c[:,1],c[:,0],c[:,2]],1)*10.0   # metres, animal axes of the mount: x fwd, y left, z up
A[:,2]-=A[:,2].min()
X,Y,Z=np.eye(3)
def view(u,v,d,box,res,out,sel=None,grid=0.5):
    m=np.ones(len(A),bool) if sel is None else sel
    zz,ii=zbuf(A[m],u,v,d,*box,res); zz,ii=fill(zz,ii,1); im=shade(zz,res)
    I=Image.fromarray(im); dr=ImageDraw.Draw(I); f=ImageFont.load_default(size=14)
    for g in np.arange(np.ceil(box[0]/grid)*grid,box[1],grid):
        x=(g-box[0])*res; dr.line([(x,0),(x,I.size[1])],fill=(150,190,230)); dr.text((x+2,2),'%.2f'%g,fill=(0,0,160),font=f)
    for g in np.arange(np.ceil(box[2]/grid)*grid,box[3],grid):
        y=(box[3]-g)*res; dr.line([(0,y),(I.size[0],y)],fill=(150,190,230)); dr.text((2,y+2),'%.2f'%g,fill=(0,0,160),font=f)
    I.save(OUT+out); print(out,I.size)
if __name__=='__main__':
    print(A.min(0),A.max(0))
    view(-X,Z,Y,(-2.4,2.4,-0.05,2.95),330,'mount_left.png')      # from the animal's left: forward points left
    view(X,Z,-Y,(-2.4,2.4,-0.05,2.95),330,'mount_right.png')
    view(-Y,Z,X,(-1.0,1.0,-0.05,2.95),400,'mount_front.png')      # from the front: animal's left on the right of the picture
    view(X,Y,Z,(-2.4,2.4,-1.0,1.0),330,'mount_top.png')

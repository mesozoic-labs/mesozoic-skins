import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from splat import zbuf,fill,shade; from PIL import Image,ImageDraw,ImageFont
import mv_render as M
A,R=M.A,M.R
F=ImageFont.load_default(size=13)
def own_axes(p):
    q=p-p.mean(0); w,e=np.linalg.eigh(np.cov(q.T)); e=e[:,::-1]
    if e[2,0]<0: e[:,0]*=-1            # long axis up
    # second axis: widest; keep right-handed, third toward +x (front) where possible
    if e[1,1]<0: e[:,1]*=-1
    e[:,2]=np.cross(e[:,0],e[:,1]);
    return p.mean(0),e
def panel(p,u,v,d,res,title,grid=0.1):
    a=p@u; b=p@v; box=(a.min()-.03,a.max()+.03,b.min()-.03,b.max()+.03)
    zz,ii=zbuf(p,u,v,d,*box,res); zz,ii=fill(zz,ii,2); I=Image.fromarray(shade(zz,res)); dr=ImageDraw.Draw(I)
    for g in np.arange(np.ceil(box[0]/grid)*grid,box[1],grid): x=(g-box[0])*res; dr.line([(x,0),(x,I.size[1])],fill=(150,190,230)); dr.text((x+1,1),'%.1f'%g,fill=(0,0,160),font=F)
    for g in np.arange(np.ceil(box[2]/grid)*grid,box[3],grid): y=(box[3]-g)*res; dr.line([(0,y),(I.size[0],y)],fill=(150,190,230)); dr.text((1,y+1),'%.1f'%g,fill=(0,0,160),font=F)
    dr.text((30,I.size[1]-16),title,fill=(200,0,0),font=F); return I
def sheet(items,out,res=700):
    P=[]
    for r,name in items:
        p=A[R==r]; o,e=own_axes(p); q=(p-o)@e
        q[:,0]-=q[:,0].min(); X,Y,Z=np.eye(3)
        P+= [panel(q,Y,X,Z,res,name+' wide view'),panel(q,-Z,X,Y,res,name+' edge view')]
    W=sum(i.size[0] for i in P)+10*len(P); H=max(i.size[1] for i in P); S=Image.new('RGB',(W,H),'white'); x=0
    for i in P: S.paste(i,(x,H-i.size[1])); x+=i.size[0]+10
    S.save(M.OUT+out); print(out,S.size)
if __name__=='__main__':
    sheet([(5,'R femur'),(27,'L femur'),(6,'R tibia'),(20,'L tibia')],'bones_hind.png',900)
    sheet([(19,'R humerus'),(43,'R ulna'),(59,'R radius')],'bones_fore.png',1400)

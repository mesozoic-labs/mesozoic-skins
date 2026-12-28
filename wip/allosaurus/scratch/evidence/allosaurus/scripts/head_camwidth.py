# widths of the real skull DINO 2560 read off the photograph through the fitted camera
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_camfit2 import *
# silhouette points of the photograph (image px): animal's right side = image left
R=[(340,1130),(300,1090),(262,1035),(240,970),(228,930),(213,870),(203,800),(192,730),(182,670),(172,600),(150,550),(110,510),(75,440),(50,390),(42,340),(50,285),(62,262)]
Lft=[(400,1140),(440,1105),(458,1040),(470,980),(475,920),(470,870),(458,800),(442,730),(430,670),(412,600),(395,540),(390,490),(400,450),(418,390),(423,335),(412,295),(390,255)]
def z_wide(x):   # height of the widest level of the upper jaw (DINO frame) : above the tooth edge
    return float(np.interp(x,[0,60,150,240,340,420,560,700,806],[60,70,60,80,120,125,130,125,130]))
def back(v,im,zf):
    f=v[0]*1000; r=Ro.from_rotvec(v[1:4]).as_matrix(); c=v[4:7]*1000; d=np.array([(im[0]-pp[0])/f,(im[1]-pp[1])/f,1.])@r; x=400.
    for _ in range(30):
        z=zf(x); t=(z-c[2])/d[2]; X=c+d*t; x=X[0]
    return X
for dist in (1000,1200,1600):
    b=fit(LM,dist); q=b.x; rv,c=look(q[1]*10,q[0]*10,dist,(400,q[5]*100,q[4]*100),q[2]*10); v=np.r_[q[3],rv,c/1000]
    A=np.array([back(v,p,z_wide) for p in R]); Bq=np.array([back(v,p,z_wide) for p in Lft])
    a=A[np.argsort(A[:,0])]; e=Bq[np.argsort(Bq[:,0])]
    out=[]
    for x in (780,740,700,660,600,540,480,420,360,300,260,220,180,140,100,60):
        yr=np.interp(x,a[:,0],a[:,1]); yl=np.interp(x,e[:,0],e[:,1]); out.append((x,round((yl-yr)/2),round((yl+yr)/2)))
    print('dist',dist,'rows (x: half width, middle):',' '.join('%d:%d(%d)'%o for o in out)); print('    seen range x right',a[0,0].round(),'left',e[0,0].round())

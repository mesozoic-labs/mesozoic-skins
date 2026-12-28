# line where the two premaxillae meet (y = 0) in the right photo of the 2019 mount -> x, z in my frame, for several cameras
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_mount2019c import *
import head_model as M
sym=[(1179,843),(1193,838),(1196,821),(1197.5,782),(1190.6,740.6),(1182,707),(1168,671),(1148.9,640.6),(1115.6,615.6),(1082,596)]
def back(c,uv,y=0.):
    R=Ro.from_rotvec(c[:3]).as_matrix(); f=1500*np.exp(c[6]); d=R.T@np.array([(uv[0]-750)/f,(uv[1]-1000)/f,1.]); pos=-R.T@c[3:6]; t=(y/1000-pos[1])/d[1]; return (pos+t*d)*1000
def topz(x):
    xs=sorted(a for a in M.XS if a>0); return float(np.interp(x,xs,[M.S[a][0][1] for a in xs]))
if __name__=='__main__':
    cams={}
    v=np.load(B+'work_head/mount2019c.npy'); cams['two views']=v[7:14]
    cams['right alone']=np.load(B+'work_head/mount_right.npy')
    for k,c in cams.items():
        print(k); print('  ',[tuple(np.round(back(c,p)[[0,2]]).astype(int)) for p in sym])
    print('tables: top at x', [(x,round(topz(x))) for x in (650,640,625,610,600,585,565,540,515,490)])

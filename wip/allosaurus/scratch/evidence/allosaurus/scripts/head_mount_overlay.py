# draws the bone lines of my tables over the two photographs of the 2019 mount through the fitted cameras
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_mount2019b import *
import head_model as M
from PIL import Image, ImageDraw
U=json.load(open(B+'work_head/usnm_outline.json'))
def yside(x,z):   # half width of the bone at x,z from the bone sections
    xs=sorted(M.XB if hasattr(M,'XB') else [a for a in M.XS if a>-46]); 
    def at(a):
        p=[(q[1],q[0]) for q in M.S[a][1:]]; b=0
        for (z0,y0),(z1,y1) in zip(p[:-1],p[1:]):
            if min(z0,z1)<=z<=max(z0,z1): b=max(b,y0+(y1-y0)*((z-z0)/(z1-z0) if z1!=z0 else 1))
        return b if b else (p[-1][1] if z<p[-1][0] else p[0][1])
    x=min(max(x,xs[0]),xs[-1]); i=np.searchsorted(xs,x); i=min(max(i,1),len(xs)-1); a,b=xs[i-1],xs[i]; t=(x-a)/(b-a); return at(a)*(1-t)+at(b)*t
curves={k:[(x,yside(x,z),z) for x,z in v+[v[0]]] for k,v in U.items() if k!='skull'}
curves['tooth_edge']=[(x,max(M.YW(x)-3,0),M.ZE(x)) for x in list(range(0,560,10))+[560,565,575,585,597,605,613,622,630,637,643,648,651]]
curves['ridge']=[(x,)+tuple(max([q for q in M.S[x] if q[1]>200] or [M.S[x][1]],key=lambda p:p[1])[:2]) for x in sorted(a for a in M.XS if a>=310)]
curves['midline']=[(x,0,M.S[x][0][1]) for x in sorted(a for a in M.XS if a>-40)]+[(652,0,100),(650,0,72)]
curves['crest']=[(x,M.R['y'](x) if hasattr(M,'R') else np.interp(x,[172,190,205,230,255,280,310,335],[89,94,97,94,90,82,71,64]),z) for x,z in M.CREST]
curves['suture']=[(565,y,z) for y,z in ((58,84),(61,98),(61,114),(54,150))]
col={'naris':(0,255,0),'maxillary_fenestra':(255,0,255),'antorbital_fenestra':(0,255,255),'orbit':(255,140,0),'lower_temporal_opening':(255,255,0),'crest_outer':(80,120,255),'tooth_edge':(255,60,60),'ridge':(255,120,200),'midline':(255,255,255),'crest':(120,160,255),'suture':(255,60,60)}
def draw(photo,c,side,out,box,z):
    im=Image.open(B+'papers/si_scans/nmnh_photos/'+photo).convert('RGB').crop(box); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); im=Image.eval(im,lambda v:min(255,int(v*1.4))); D=ImageDraw.Draw(im)
    for k,p in curves.items():
        q=cam(c,np.array(p,float)*[1,side,1]); q=[((a-box[0])*z,(b-box[1])*z) for a,b in q]; D.line(q,fill=col[k],width=2)
        if k in ('tooth_edge','ridge','crest'):
            q=cam(c,np.array(p,float)*[1,-side,1]); q=[((a-box[0])*z,(b-box[1])*z) for a,b in q]; D.line(q,fill=tuple(v//2 for v in col[k]),width=1)
    im.save(out); print(im.size)
if __name__=='__main__':
    v=np.load(B+'work_head/mount2019c.npy')      # cameras of the fit to both photographs together (head_mount2019c.py)
    for side,ph,box,z,o,c in ((1,'V4734_16571088.jpg',(20,420,1440,1180),.84,'mount2_left',v[:7]),(-1,'V4734_16571087.jpg',(420,420,1260,900),1.42,'mount2_right',v[7:14])):
        draw(ph,c,side,B+'work_head/%s.png'%o,box,z)

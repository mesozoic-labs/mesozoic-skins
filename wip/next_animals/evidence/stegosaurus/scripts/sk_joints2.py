import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from sk_joints import *
from sk_render import *
V,F,frr=S['V'],S['F'],S['fr']
def side(rs,out,box,res=1.6,az=0,mark=()):
    """view of a bone from azimuth az (0=from the front; 90=from the animal's left) in its own frame, mm grid; marks=(right_mm,up_mm,r)"""
    P,o,f,l,a,L=fr(rs); m=np.isin(frr,rs); X=(V*mm-o); t=np.radians(az); d=f*np.cos(t)+l*np.sin(t); right=np.cross(a,d)
    im,info=render(X,F[m],right,a,res,box=box); I=grid(im,info,20,1,fs=11); dr=ImageDraw.Draw(I)
    for (x,y,r) in mark:
        cx,cy=(x-box[0])*res,(box[3]-y)*res; dr.ellipse([cx-r*res,cy-r*res,cx+r*res,cy+r*res],outline=(255,0,0),width=2); dr.line([cx-6,cy,cx+6,cy],fill=(255,0,0)); dr.line([cx,cy-6,cx,cy+6],fill=(255,0,0))
    return I
def paste(ims,out):
    W=sum(i.size[0]+8 for i in ims); H=max(i.size[1] for i in ims); s=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.size[0]+8
    s.save(OUT+out); print(out,s.size)
if __name__=='__main__':
    # femur ends seen from the side (az 90 = from the animal's left, picture right = backward? right = a x d)
    paste([side([5],'',(-90,90,250,450),3,az) for az in (0,-90)]+[side([5],'',(-90,90,-480,-300),3,az) for az in (-90,90)],'j_fem.png')
    paste([side([6],'',(-90,90,130,270),3,az) for az in (-90,90)]+[side([6],'',(-90,90,-300,-160),3,az) for az in (-90,90,0)],'j_shin.png')
    paste([side([19],'',(-100,120,60,260),2.6,az) for az in (-90,90)]+[side([19],'',(-100,100,-240,-80),2.6,az) for az in (-90,90)],'j_hum.png')
    paste([side([43,59],'',(-120,120,40,210),2.6,az) for az in (-90,90)]+[side([43,59],'',(-120,120,-230,-100),2.6,az) for az in (-90,90,0)],'j_fore.png')

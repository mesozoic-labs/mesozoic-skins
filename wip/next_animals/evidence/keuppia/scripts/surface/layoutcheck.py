"""Draw the sucker side of a 188 mm arm from the recommended table (rows shifted by a third, suckers leaning 12 deg outward) and test for overlaps."""
import json, numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
R=json.load(open(K+'surface.json'))['recommendation']['suckers']; T=np.array(R['size_table']['rows'],float)
f=lambda a: np.interp(a,T[:,0],T[:,2]); w=lambda a: np.interp(a,np.r_[T[:,0],188],np.r_[T[:,1],.5]); pi=lambda a: np.interp(a,T[:,0],T[:,3])
st=R['step']['value']; lean=np.radians(12); up=0.65
a=8.0; A=[]
while a<186.6: A.append(a); a+=max(.3,float(pi(a)))
A=np.array(A); B=A+st*pi(A); B=B[B<187]
half=lambda q: .87*f(q)/2+up*f(q)*np.sin(lean)
im=Image.new('RGB',(1480,560),'white'); D=ImageDraw.Draw(im)
def arm(y0,scale,x0,x1):
    X=lambda a:(a-x0)*scale+20
    p=np.linspace(max(x0,.5),x1,300); D.polygon([(X(q),y0-w(q)/2*scale) for q in p]+[(X(q),y0+w(q)/2*scale) for q in p[::-1]],fill=(214,180,150),outline=(120,90,70))
    for r,s in ((A,-1),(B,1)):
        for a in r:
            if x0<a<x1:
                d=f(a); y=y0+s*half(a)*scale; x=X(a); ry=d/2*np.cos(lean)
                D.ellipse([x-d/2*scale,y-ry*scale,x+d/2*scale,y+ry*scale],fill=(246,240,232),outline=(140,90,70)); D.ellipse([x-d*.105*scale,y-ry*.21*scale,x+d*.105*scale,y+ry*.21*scale],fill=(110,95,88))
arm(70,7.4,0,190); arm(230,14,0,100); arm(410,14,95,190)
D.text((20,5),'recommended suckers, seen from the sucker side: whole arm; below: 0-100 mm and 95-188 mm from the mouth at double size. Rows shifted by one third of the spacing.',fill='black')
for m in range(0,101,10): D.line([(20+m*14,300),(20+m*14,308)],fill='black'); D.text((14+m*14,310),str(m),fill='black')
im.save(K+'figures/surface/recommended_sucker_layout.png')
P=np.r_[np.c_[A,-half(A),f(A)],np.c_[B,half(B),f(B)]]; P=P[P[:,2]>.3]
# ellipse test: scale y by 1/cos(lean) so that rims are circles
q=P.copy(); q[:,1]/=np.cos(lean); dd=np.hypot(q[:,None,0]-q[None,:,0],q[:,None,1]-q[None,:,1])-(q[:,None,2]+q[None,:,2])/2; np.fill_diagonal(dd,9)
k=np.unravel_index(dd.argmin(),dd.shape); print('smallest gap between rims mm',dd.min().round(3),'at',P[k[0]].round(1),P[k[1]].round(1),'| count >=0.3 mm',len(P),'| all',len(A)+len(B),'per row',len(A))
print('outer edge of the rims beyond the arm side, mm, at 10,20,40,60,80,120,160:',[round(float(half(a)+f(a)/2*np.cos(lean)-w(a)/2),2) for a in (10,20,40,60,80,120,160)])
# ring round the mouth: 8 arms, first suckers at 8 mm; arm middle lines start 11.5 mm from the axis and open by 24 deg
r=11.5+8*np.sin(np.radians(24))-w(8)/2; print('radius of the sucker side at the first sucker',round(float(r),1),'girth',round(float(2*np.pi*r),1),'needed by 8 arms with a pair side by side',round(float(8*2*(half(8)+f(8)/2*np.cos(lean))),1),'one behind the other',round(8*3.75,1))

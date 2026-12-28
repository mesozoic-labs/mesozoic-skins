# my cross-sections (red skin, blue bone, black dots teeth) with the scanned maxilla V8335 (grey) set into them; one panel per place
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_maxroll import *
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; k=1.25; W=372; H=540; xs=[640,605,585,565,540,515,490,460,430,400,370,340,310,255,205,160,90,10]
im=Image.new('RGB',(6*W,3*H+30),'white'); D=ImageDraw.Draw(im)
for n,x in enumerate(xs):
    ox=(n%6)*W+W//2; oy=(n//6)*H+398; f=lambda y,z:(ox+y*k*0.9,oy-z*k*.9)
    if 300<x<560:
        ys,zs=prof(x,10.5); w=max(v for v in [outer(ys,zs,h) for h in (4,12,20,30,40)] if v is not None)-M.YW(x)
        for a,b in zip(ys,zs):
            for s in (1,-1): D.line([f(s*(a[0]-w),b[0]+M.ZE(x)),f(s*(a[1]-w),b[1]+M.ZE(x))],fill=(130,130,130),width=1)
    B_=[p[:2] for p in M.S[x]]; F=M.flesh(x)+([(M.flesh(x)[-1][0],round(M.lip(x)))] if x>=262 else []); J=M.jaw(x)
    for s in (1,-1):
        D.line([f(s*y,z) for y,z in B_],fill=(40,80,230),width=2); D.line([f(s*y,z) for y,z in F],fill=(220,30,30),width=2); D.line([f(s*y,z) for y,z in J],fill=(0,140,120),width=2)
        for T,c in ((M.UT,(0,0,0)),(M.LT,(0,110,90))):
            for t in T:
                if abs(t['x']-x)<9: D.polygon([f(s*(t['y']+t['w']/2),t['z']),f(s*t['tip'][1],t['tip'][2]),f(s*(t['y']-t['w']/2),t['z'])],outline=c)
        if abs(M.EYE['centre'][0]-x)<5: c=f(s*M.EYE['centre'][1],M.EYE['centre'][2]); r=27.5*k*.9; D.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=(240,140,0),width=2)
    D.text((ox-W//2+6,oy-385),'x = %d'%x,fill=(0,0,0),font_size=20); D.line([f(-150,0),f(150,0)],fill=(225,225,225)); D.line([(ox-W//2+8,oy-355),(ox-W//2+8+100*k*.9,oy-355)],fill=(0,0,0),width=3)
D.text((8,H*3+4),'black bar 100 mm; seen from in front; red skin, blue bone surface (plane between the rims at openings), green lower jaw, grey scan V8335 x 0.93',fill=(0,0,0),font_size=18)
im=im.resize((1600,im.height*1600//im.width),Image.LANCZOS); im.save(B+'figures/head_sections_check.png'); print(im.size)

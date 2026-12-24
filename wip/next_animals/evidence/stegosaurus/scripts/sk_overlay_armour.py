"""Draw the digitised plate and spike outlines on the photographs of Maidment et al. 2015, Figs 78 to 84, with base line, front arrow and size; write the spike outlines."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_plates_fig import seg; from sk_plate_fit_lib import *
from PIL import Image,ImageDraw,ImageFont
fit=json.load(open(OUT+'plate_fit.json')); T=json.load(open(OUT+'plate_true.json')); figs={}
for n in T: figs.setdefault(T[n]['fig'],[]).append(n)
F=ImageFont.load_default(40)
for f in sorted(figs):
    im,lab,comps=seg(f); I=Image.fromarray(im.astype(np.uint8)); d=ImageDraw.Draw(I)
    for n in figs[f]:
        c=contour(lab==fit[n]['comp']); d.line([tuple(p) for p in np.r_[c,c[:1]]],fill=(255,0,0),width=5); x0,x1=c[:,0].min(),c[:,0].max(); y1=c[:,1].max(); y0=c[:,1].min()
        d.line([(x0,y1),(x1,y1)],fill=(0,90,255),width=4); s=-1 if T[n]['side']=='left' else 1; cx=(x0+x1)/2; d.line([(cx,y1+14),(cx+s*140,y1+14)],fill=(0,140,0),width=7); d.polygon([(cx+s*170,y1+14),(cx+s*135,y1),(cx+s*135,y1+28)],fill=(0,140,0))
        d.text((x0+4,max(0,y0-46)),'%s: %.0f high x %.0f long mm'%(n,T[n]['H'],T[n]['L']),fill=(255,0,0),font=F)
    k=1500/max(I.size); I=I.resize((int(I.size[0]*k),int(I.size[1]*k)),Image.LANCZOS); I.save(E+'figures/overlay_plates_%s_%s_NHMUK_R36730.png'%('_'.join(figs[f]),'fig'+f[2:4])); print(f,figs[f],I.size)
im,lab,comps=seg('g084.png'); I=Image.fromarray(im.astype(np.uint8)); d=ImageDraw.Draw(I); mm=50/208.; o={}
for key,i,s in (('L1',2,-1),('R1',1,1),('L2',3,-1),('R2',4,1)):
    c=contour(lab==i); x0,x1,y0,y1=c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(); P=np.c_[c[:,0]*s*mm,-c[:,1]*mm]; P=resample(P,300); lo=P[P[:,1]<P[:,1].min()+.04*np.ptp(P[:,1])]; P=P-[np.median(P[(P[:,1]>P[:,1].min()+.35*np.ptp(P[:,1]))&(P[:,1]<P[:,1].min()+.45*np.ptp(P[:,1])),0]),P[:,1].min()]
    o[key]=P.round(1).tolist(); d.line([tuple(p) for p in np.r_[c,c[:1]]],fill=(255,0,0),width=5); d.text((x0,max(0,y0-4)),'%s %.0f x %.0f mm'%(key,(y1-y0)*mm,(x1-x0)*mm),fill=(255,0,0),font=F); print(key,'height %.0f width %.0f mm'%((y1-y0)*mm,(x1-x0)*mm))
k=1500/max(I.size); I.resize((int(I.size[0]*k),int(I.size[1]*k)),Image.LANCZOS).save(E+'figures/overlay_spikes_fig84_NHMUK_R36730.png'); json.dump(o,open(OUT+'spike_outlines.json','w'))

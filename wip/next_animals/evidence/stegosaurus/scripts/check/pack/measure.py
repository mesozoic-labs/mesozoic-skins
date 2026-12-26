"""Own integration of the volume and the cover of the bones, from the pack alone (plus the bones of the scan for the cover).
measure.py volume [file]   measure.py cover [file]   results in work_check/part4/volume.json and cover.json"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *; import time, re
W=B+'work_check/part4/'
def volume(A,h=.01):
    X,Y,Z,body,limb,h=A.voxels(h); c=2*h**3; o={}
    x=X[:,None,None]*np.ones_like(body); z=Z[None,None,:]*np.ones_like(body)
    zones=dict(tail=(-9,-.30),hips=(-.30,.55),ribs=(.55,1.25),shoulders=(1.25,1.60),neck=(1.60,2.48),head=(2.48,9))
    for k,(a,b) in zones.items(): o['body, '+k+' (x %.2f to %.2f)'%(max(a,-2.90),min(b,2.84))]=c*body[(X>=a)&(X<b)].sum()
    for k in limb: o['%s limbs outside the trunk, both'%k]=c*(limb[k]&~body).sum()
    U=body|limb['hind']|limb['fore']; T=c*U.sum(); o['total']=T; o={k:round(float(v),4) for k,v in o.items()}
    cen=[round(float((x[U]).mean()),3),0.,round(float((z[U]).mean()),3)]
    # the trunk by another way: areas of the stations, trapezoid
    r=A.R['body_stations']['rows']; r=sorted(r,key=lambda q:q['x']); xs=np.array([q['x'] for q in r]); ar=np.array([q['area_m2'] for q in r]); o2=float(np.trapezoid(ar,xs)); hv=c*body[(X>=xs[0])&(X<=xs[-1])].sum()
    # centre of mass with the published densities
    d=np.where(x>1.6,800.,np.where(x<-.30,1000.,850.)); d=np.where((limb['hind']|limb['fore'])&(z<.95),1000.,d); m=d*U; xm=float((m*x).sum()/m.sum()); zm=float((m*z).sum()/m.sum())
    M0=2*h**3*float(m.sum()); PL=[]
    for n in sorted(A.plates):
        q=A.plate(n,True); O=q['O']; g=10.; G=np.stack(np.meshgrid(np.arange(O[:,0].min(),O[:,0].max(),g),np.arange(O[:,1].min(),O[:,1].max(),g)),-1).reshape(-1,2); G=G[points_in_poly(G,O)]; P3=A.lay(q,G); out_=A.sd(P3)>0; vol=2*q['th'](G[:,1])/1000*(g/1000)**2; PL.append((vol[out_].sum(),(vol[out_][:,None]*P3[out_]).sum(0),vol.sum()))
    ps=sum(p[0] for p in PL); pc=sum(p[1] for p in PL)/ps; SV=0.; SC=np.zeros(3); side={q['name']:q for q in A.R['spikes']['rows']}
    for nm in A.spikes:
        q=A.spike(nm); ra=np.mean(np.array(side[nm]['width_side_to_side_mm'])/np.array(side[nm]['width_front_to_back_mm']['mm'])); ax,r=A.spike_axis(q); w=np.pi*r*r*ra*np.gradient(q['y'])/1000; k=q['y']>q['skin']; SV+=w[k].sum(); SC+=(w[k][:,None]*ax[k]).sum(0)
    ma=2000*(ps+SV); ca=2000*(ps*pc+SC)/ma; full=[(M0*a+ma*b)/(M0+ma) for a,b in zip((xm,0.,zm),ca)]
    extra=dict(plates_free_part_m3=round(ps,4),plates_whole_m3=round(sum(p[2] for p in PL),4),spikes_free_part_m3=round(float(SV),4),mass_plates_and_spikes_kg=round(ma,1),mass_with_plates_and_spikes_kg=round(M0+ma),centre_with_plates_and_spikes=[round(float(a),3) for a in full])
    return dict(with_plates=extra,parts=o,centre_even_density=cen,trunk_neck_tail_by_areas_of_stations=round(o2,4),trunk_neck_tail_by_grid=round(float(hv),4),grid_m=h,mass_kg={'950 kg/m3':round(T*950),'1000 kg/m3':round(T*1000)},centre_with_published_densities=[round(xm,3),0.,round(zm,3)],mass_with_published_densities_kg=round(float(2*h**3*m.sum())))
def cover(A):
    d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b=d['v'],d['f'],d['bone']; n=[str(q) for q in d['names']]; print(len(n),'names'); out={}
    t0=time.time(); sd=None
    use=[i for i,q in enumerate(n) if not re.search('plate|spike',q,re.I)]; m=np.isin(b,use); ids=np.unique(f[m]); s=np.full(len(v),np.nan); s[ids]=A.sd(v[ids]); print('%d points %.0f s'%(len(ids),time.time()-t0))
    for i in use:
        q=np.unique(f[b==i]); e=s[q]*1000; j=q[np.argmax(e)]; out[n[i]]=dict(nearest_to_the_skin_mm=round(float(-e.max()),1),outside_share=round(float((e>0).mean()),4),at=[round(float(a),3) for a in v[j]])
    return out
if __name__=='__main__':
    A=Animal(evidence(sys.argv[2] if len(sys.argv)>2 else W+'draft.json'))
    if sys.argv[1]=='volume': r=volume(A); json.dump(r,open(W+'volume.json','w'),indent=1); print(json.dumps(r,indent=1))
    else:
        r=cover(A); json.dump(r,open(W+'cover.json','w'),indent=1); L=sorted(r.items(),key=lambda q:q[1]['nearest_to_the_skin_mm'])
        print('\n'.join('%s %s'%q for q in L[:int(sys.argv[3]) if len(sys.argv)>3 else 12]))

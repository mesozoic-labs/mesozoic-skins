import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from draw_lib import *
W,H=2500,2360; b=Board(W,H,2); K=290.; blue=(0,85,200)
# --- side view over the skeleton of MOR 693 (Chure and Loewen 2020, Fig. 3E) x 1.038, hip joints together
v=b.view(5.08*K+20,20+2.52*K+20,K)
import os
if os.path.exists(F+'figures/skeleton_side_MOR693_outline_chure_loewen2020_fig3E.png'):  # A private copy of a paper's figure; without it the animal is drawn alone.
    im=Image.open(F+'figures/skeleton_side_MOR693_outline_chure_loewen2020_fig3E.png').convert('RGB'); f=1.038/480.5*K*b.ss; im=im.resize((round(im.width*f),round(im.height*f)),Image.LANCZOS)
    hx,hz=v.p([[0,J['hip_L'][2]]])[0]; b.im.paste(Image.blend(im,Image.new('RGB',im.size,(255,255,255)),.55),(round(hx-1857*f),round(hz-288*f)))
v.union(side_polys(),blue,.16,blue,1.6); bones_side(v)
c=np.array(R['masses']['centre_of_mass']['place_m']); v.dots([c[[0,2]]],(255,255,255),7); v.dots([c[[0,2]]],(0,130,0),5.5); v.line([[c[0],c[2]],[c[0],0]],(0,130,0),1); v.line([[-5.05,0],[3.3,0]],(60,60,60),1.2); v.scale(-4.6,.18,5,.2,lab='1 m')
for x_,n_ in((J['tail_tip'][0],f"tail tip {J['tail_tip'][0]:.2f}"),(0,'0'),(J['snout_tip_bone'][0],f"snout {J['snout_tip_bone'][0]:.2f} m"),(X[-1],f'base of the neck {X[-1]:.2f}'),(-.29,'first tail joint -0.29')): v.line([[x_,-.02],[x_,.05]],(60,60,60),1.4); v.label(x_,-.03 if x_!=-.29 else .13,n_,13,anchor='ma' if x_!=-.29 else 'ra')
b.text(16,8,'Allosaurus fragilis USNM 4734, side view. Blue: tables of evidence.json. Brown: skull, girdles, ribs, vertebrae and bony points (red) of USNM 4734 from the same file. Grey: skeleton of MOR 693 (A. jimmadseni) x 1.038, in its running pose',17)
# --- from above over the volume model of the mounted cast
y0=20+2.52*K+20+56+.62*K; t=b.view(5.08*K+20,y0,K); g=np.array(O['MOR693_volume_model_top']['points'])*1.038/1000; t.fill(g,(120,120,120),.30,(120,120,120),1)
xx,w=curve(X,BT['half_width']); P=[np.vstack([np.c_[xx,w],np.c_[xx,-w][::-1]]),np.vstack([np.c_[np.append(NC[:,0],X[-1]),np.append(NW,BT['half_width'][-1])],np.c_[np.append(NC[:,0],X[-1]),-np.append(NW,BT['half_width'][-1])][::-1]])]
hw=np.nanmax(np.fmax(HU,HL),axis=1); hx_=world(np.c_[gx,0*gx,0*gx+150])[:,0]; P.append(np.vstack([np.c_[hx_,hw/1000],np.c_[hx_,-hw/1000][::-1]]))
def seg_top(k):
    r=tab(R['limb_slices'][k],LC); f_=np.array(R['limb_slices'][k]['front_direction']); return [np.c_[q['x']+np.where(np.cos(a)>=0,q['front'],q['rear'])*np.cos(a)*f_[0],q['y']+np.where(np.sin(a)>=0,q['outer'],q['inner'])*np.sin(a)] for q in r for a in[np.linspace(0,2*math.pi,40,endpoint=False)]]
for s in(1,-1):
    for k in('thigh','shank','metatarsus','upper_arm','forearm'): P+=[q*[1,s] for q in seg_top(k)]
    for d in('II','III','IV','I'):
        q=TF['toes'][d]; c_=[np.array(m['centre'])[:2]*[1,s] for m in q]; P+=[capsule(c_[i],c_[i+1],q[i]['half_width'],q[i+1]['half_width']) for i in range(len(q)-2)]+[capsule(c_[-2],np.array(CT[d])[:2]*[1,s],.7*q[-2]['half_width'],.004)]
t.union(P,blue,.16,blue,1.6)
for l in R['ribs']['lines'].values():
    for s in(1,-1): t.line(np.array(l)[:,:2]*[1,s],(150,105,55),1.4)
p=np.array(O['top_Madsen_composite']['points'],float)*677/738; t.line(world(np.c_[p[:,0],p[:,1],0*p[:,0]+150])[:,:2],(110,110,110),1.2,True)      # head of the Cleveland-Lloyd composite at this size
p=np.array(O['top_recommended_upper_jaw_bone']['points'],float)
for s in(1,-1): t.line(world(np.c_[p[:,0],s*p[:,1],0*p[:,0]+150])[:,:2],(120,72,20),1.4)
t.dots([q['position'][:2] for q in R['bony_points']['points']],(200,0,0),1.5); t.dots([c[:2]],(0,130,0),5); t.line([[-5.05,0],[3.1,0]],(160,160,160),.6)
b.text(16,y0-.60*K-14,'From above. Grey: volume model on the scanned mount of MOR 693 x 1.038 (Bates et al. 2009; its chest is wider than the ribs support, its tail thicker)',17)
# --- from the front
KF=430.; y1=H-40; fr=b.view(420,y1,KF); g=np.array(O['MOR693_volume_model_front']['points'],float)/1000; g=np.c_[g[:,0]*1.038,J['hip_L'][2]+(g[:,1]-1.837)*1.038]
fr.fill(g,(120,120,120),.28,(120,120,120),1); fr.fill(g*[-1,1],(120,120,120),.0,(170,170,170),.7)
P=[sec_outline(*at(x)) for x in X if x>=-.6]+[sec_outline(NU[i][1],ND[i][1],NW[i],ND[i][1]+.45*(NU[i][1]-ND[i][1])) for i in range(len(NK))]
hf=np.array(O['front_recommended_whole_head_skin']['points'],float); hz_=world(np.c_[0*hf[:,0]+200,hf[:,0],hf[:,1]]); head=np.vstack([hz_[:,1:],(hz_[:,1:]*[-1,1])[::-1]])
for s in(1,-1):
    P+=[seg_front(k)*[s,1] for k in('thigh','shank','metatarsus','upper_arm','forearm')]
    for d in('II','III','IV','I'):
        q=TF['toes'][d]
        for m in q[:-1]: cy,cz=m['centre'][1:]; P.append(np.array([[cy-m['half_width'],0 if d!='I' else cz-.02],[cy-.8*m['half_width'],cz+.6*m['above']],[cy,cz+m['above']],[cy+.8*m['half_width'],cz+.6*m['above']],[cy+m['half_width'],0 if d!='I' else cz-.02]])*[s,1])
    for d in('I','II','III'):
        q=TF['fingers'][d]; c_=[np.array(m['centre'])[1:]*[s,1] for m in q]; P+=[capsule(J['wrist_L'][1:]*[s,1],c_[0],.035,q[0]['half_width'])]+[capsule(c_[i],c_[i+1],q[i]['half_width'],q[i+1]['half_width']) for i in range(len(q)-2)]+[capsule(c_[-2],np.array(R['hands']['claws'][d]['tip_with_horn_xyz_m'])[1:]*[s,1],.012,.003)]
fr.union(P,blue,.14,blue,1.6); fr.fill(head,(255,255,255),.45,blue,1.6)
for l in R['ribs']['lines'].values():
    for s in(1,-1): fr.line(np.array(l)[:,1:]*[s,1],(150,105,55),1.2)
for s in(1,-1):
    for a,d in(('hip','knee'),('knee','ankle'),('ankle','toe_III_base'),('shoulder','elbow'),('elbow','wrist')): fr.line([J[a+'_L'][1:]*[s,1],J[d+'_L'][1:]*[s,1]],(120,72,20),4)
fr.dots([q['position'][1:] for q in R['bony_points']['points']],(200,0,0),1.6); fr.dots([c[1:]],(0,130,0),5); fr.line([[-.75,0],[.75,0]],(60,60,60),1.2)
b.text(820,y1-2.47*KF,'From the front (left). Grey: the same volume model x 1.038, hip joints at the same height; it stands with straighter legs.   Right: cuts through the body with the ribs (brown) and the vertebra (dot)',17)
for z_,n_ in((J['hip_L'][2],'hip joints 1.703'),(at(0)[0],f'back over the hips {at(0)[0]:.2f}'),(world([200,97,341])[2],f'crest {world([200,97,341])[2]:.2f}'),(J['knee_L'][2],'knee 1.10'),(J['ankle_L'][2],'ankle 0.43')): fr.line([[.62,z_],[.76,z_]],(60,60,60),1); fr.label(.78,z_,n_,14,anchor='lm')
# --- cuts through the body
kx=470.; places=[(1.40,'x 1.40 shoulders'),(.90,'x 0.90 chest, widest'),(.45,'x 0.45 belly'),(.0,'x 0 hips with thighs'),(-.45,'x -0.45 tail root'),(-1.2,'x -1.2'),(-2.4,'x -2.4'),(-3.9,'x -3.9')]
for i,(x,n) in enumerate(places):
    col,row=i%4,i//4; ox=1010+col*400; oy=y1-1.02*KF*(1-row)-10; q=b.view(ox,oy+.0*kx+(1.18*kx if False else 0),kx*.62); z0=.93 if x>-.3 else 1.15
    w_=q; so=sec_outline(*at(x)); w_.fill(so-[0,z0],blue,.16,blue,1.6)
    if x==0:
        for s in(1,-1):
            r=tab(R['limb_slices']['thigh'],LC)[1:3]; w_.line(np.vstack([[r_['y']+r_['outer'],r_['z']-z0] for r_ in tab(R['limb_slices']['thigh'],LC)[:5]])*[s,1],blue,1.2)
    S_=min(tab(R['spine_centres']),key=lambda m:abs(m['x']-x)); w_.dots([[0,S_['z']-z0]],(170,60,0),4)
    pts=[np.array(l) for l in R['ribs']['lines'].values() if np.array(l)[:,0].min()<=x<=np.array(l)[:,0].max()]
    for l in pts[:1]:
        for s in(1,-1): w_.line(l[:,1:]*[s,1]-[0,z0],(150,105,55),1.6)
    b.text(ox,oy+22,f'{n}: {at(x)[0]-at(x)[1]:.2f} deep, {2*at(x)[2]:.2f} m wide',14,anchor='ma')
b.view(1010+3*400-40,y1-14,kx*.62).scale(0,0,5,.1,lab='0.5 m')
b.save(F+'figures/checked_animal_three_views.png'); print('drawn')

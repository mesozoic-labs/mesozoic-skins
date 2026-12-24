import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sk_pose2 import *
W=lambda p:((np.asarray(p)+GND)/1000)
# centre of every vertebra in the pose
C2={}
for n in names:
    r=rk[n]; p=ctr[n]
    if r==0: q=((p-H0)*HS)@R0.T
    elif r in T: R,a,A_=T[r]; q=(p-a)@R.T+A_
    else: q=tr(p,offF)
    C2[n]=W(q)
Z=np.load(OUT+'posed.npz'); PV,PF,Pr,PP=Z['V'],Z['F'],Z['fr'],Z['part']
top={}
for n in names:
    r=rk[n]; Q=PV[np.unique(PF[(Pr==r)&(PP=='axial')])]; dx=.045 if len([m for m in names if rk[m]==r])>1 else .2
    s=(np.abs(Q[:,0]-C2[n][0]+(.03 if n.startswith('CD') else 0))<dx)&(np.abs(Q[:,1])<.06); top[n]=Q[s][np.argmax(Q[s][:,2])] if s.any() else [np.nan]*3
json.dump(dict(centre={k:np.round(v,4).tolist() for k,v in C2.items()},top={k:np.round(v,4).tolist() for k,v in top.items()}),open(OUT+'posed_spine.json','w'))
if __name__=='__main__':
    print('spine: name x z | top x z'); print('; '.join('%s %.3f %.3f | %.3f %.3f'%(n,C2[n][0],C2[n][2],top[n][0],top[n][2]) for n in names))
    for nm in ('foot_R','hand_R'):
        for r in np.unique(Pr[PP==nm]):
            Q=PV[np.unique(PF[(PP==nm)&(Pr==r)])]; c=Q.mean(0); print(nm,r,'centre',c.round(3),'box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'%(Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(),Q[:,2].min(),Q[:,2].max()))

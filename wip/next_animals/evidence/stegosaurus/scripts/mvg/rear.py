"""Rearing pose with the feet under the centre of mass (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec
from poses import *
M=dict(head=6.46,neck=50.7,torso=1053.4,tail=249.1,ua=22.9,fa=10.8,ha=6.7,th=89.7,sh=23.6,ft=4.3); TOT=1675.7
CX,CZ=.42,-.115                                                   # whole-body centre of mass from the hip joints, standing
hl=2*(M['th']+M['sh']+M['ft']); lx,lz=.018,-(M['th']*.395+M['sh']*1.106+M['ft']*1.5)*2/hl
rx=(CX*TOT-lx*hl)/(TOT-hl); rz=(CZ*TOT-lz*hl)/(TOT-hl)          # the body without the hind legs
def com(pit,th,sh):
    a,t,s=np.radians([pit,th,sh]); bx,bz=rx*np.cos(a)-rz*np.sin(a),rx*np.sin(a)+rz*np.cos(a)
    k=np.array([.767*np.sin(t),-.767*np.cos(t)]); an=k+[.520*np.sin(s),-.520*np.cos(s)]
    leg=2*(M['th']*.45*k+M['sh']*(k+.45*(an-k))+M['ft']*(an+[.05,-.1])); c=(np.array([bx,bz])*(TOT-hl)+leg)/TOT
    return c,an
if __name__=='__main__':
    for pit in(35,45,60):
        for th,sh in((30,-20),(35,-15),(40,-20),(35,-40),(45,-25)):
            c,an=com(pit,th,sh); hip=-an[1]+.205; print(pit,'thigh',th,'shank',sh,'com ahead %.3f'%c[0],'com height %.2f'%(hip+c[1]),'ankle ahead %.3f'%an[0],'sole from %.2f to %.2f'%(an[0]-.06,an[0]+.19),'hip height %.2f'%hip,'inside:',an[0]-.03<c[0]<an[0]+.10,'thigh against the pelvis',th-pit)
    pit,th,sh=45,35,-15; c,an=com(pit,th,sh)
    L={k:dict(upper=th,lower=sh) for k in('LH','RH')}; L.update({k:dict(upper=-10,lower=60,end=30) for k in('LF','RF')})
    for tu in(2.,2.5,3.):
        X,p=pose(pitch=-pit,tup=tab([(2,46,tu)]),limb=L); dz=.205-p['ankleL'][2]; X[:,2]+=dz; pp={k:v+[0,0,dz] for k,v in p.items()}; print('tail up',tu,'per joint: lowest tail point %.2f'%X[(PT=='axial')&(X[:,0]<-1)][:,2].min(),'beak z %.2f x %.2f'%(pp['beak'][2],pp['beak'][0]),'hip %.2f'%(1.48+dz),'tail tip',np.round(pp['tail_tip'],2),'hand z %.2f'%pp['wristL'][2])
        if tu==2.5:
            q=dict(pp); q['com']=np.array([c[0],0,1.48+dz+c[1]]); draw(X,'right',(-3.,2.4,-.1,3.6),200,W+'pose_rear_45b.png',marks={k:q[k] for k in('com','beak','ankleL')},text='rearing, body 45 deg up; circle in the trunk = centre of mass')

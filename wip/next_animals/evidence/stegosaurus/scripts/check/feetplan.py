# left foot and hand from above: bones of the posed skeleton with sole and hoof outlines in world axes; straight foot first, then turned
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
from PIL import Image,ImageDraw
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
S=json.load(open(B+'surface.json'))['outlines']; R=json.load(open(B+'work_check/fixed.json'))['rec']; J={(j['name'],j.get('side')):j['position'] for j in R['joints']}
def hind(name,dx=0,dy=0):
    O=np.array(S[name]['points'],float); x=O[:,0]; X=np.where(x>=200,.125-(380-x)/1000,-.055-.75*(200-x)/1000); return np.c_[X+dx/1000,.2575-O[:,1]/1000+dy/1000]
def fore(name,dx=0,dy=0,ang=20,c=(1.245,.275)):
    O=np.array(S[name]['points'],float); L=np.array(S['plan_sole_forefoot_right']['points'],float); m=(L.max(0)+L.min(0))/2; P=np.c_[(O[:,0]-m[0])*195/177+dx,-(O[:,1]-m[1])*290/270+dy]/1000; a=np.radians(ang); return P@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+np.array(c)
def turn(P,ang,c): a=np.radians(ang); return (np.asarray(P)-c)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+c
if __name__=='__main__':
    im=Image.new('RGB',(1500,900),'white'); d=ImageDraw.Draw(im); k=1700
    def T(P,off): return [((q[0]-off[0])*k+off[2],860-(q[1]-off[1])*k) for q in np.asarray(P)[:,:2]]
    for bn,off in (('foot_L',(-.25,.05,20)),('hand_L',(1.08,.05,790))):
        P=v[np.unique(f[b==names.index(bn)])]; 
        for lo,hi,c in ((0,.045,'#c03030'),(.045,.09,'#e0a040'),(.09,.3,'#b0b0b0')):
            for q in T(P[(P[:,2]>=lo)&(P[:,2]<hi)],off): d.point(q,fill=c); d.ellipse((q[0]-1,q[1]-1,q[0]+1,q[1]+1),fill=c)
        for (n,s),p in J.items():
            if s=='left' and (('toe' in n and bn=='foot_L') or ('finger' in n and bn=='hand_L') or (n=='ankle' and bn=='foot_L') or (n=='wrist' and bn=='hand_L')): q=T([p],off)[0]; d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),fill='green'); d.text((q[0]+5,q[1]-5),n,fill='black')
    off=(-.25,.05,20); d.line(T(hind('plan_sole_hindfoot_right'),off),fill='blue',width=2)
    for n,dx,dy in (('II',-19,0),('III',0,0),('IV',14,0)): d.line(T(hind('plan_hoof_hind_right_digit_'+n,dx,dy),off),fill='#4060ff',width=2)
    for n,dx,dy in (('II',-19,-14),('III',0,0),('IV',14,14)): d.line(T(hind('plan_hoof_hind_right_digit_'+n,dx,dy),off),fill='#109010',width=2)
    off=(1.08,.05,790); d.line(T(fore('plan_sole_forefoot_right'),off),fill='blue',width=2)
    for n in ('I','II'): d.line(T(fore('plan_hoof_fore_right_digit_'+n),off),fill='#4060ff',width=2)
    for i in range(0,45,5): d.text((20+i/100*k*.0,0),'',fill='black')
    for (x0,w) in ((20,.45),(790,.40)):
        for i in range(int(w/.05)+1): X=x0+i*.05*k; d.line((X,862,X,870),fill='black')
    im.save(B+'work_check/look/feetplan.png')
    for bn in('foot_L','hand_L'):
        P=v[np.unique(f[b==names.index(bn)])]; print(bn,P.min(0).round(3),P.max(0).round(3))
    print({k2:J[k2] for k2 in J if k2[1]=='left' and ('toe' in k2[0] or 'finger' in k2[0] or k2[0] in('ankle','wrist'))})

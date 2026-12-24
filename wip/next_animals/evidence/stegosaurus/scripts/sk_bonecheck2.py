"""Scale of every limb bone: original scan (1 unit = 10 m) and standing file against Table 3 (length, girth, widths)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import load; from sk_bonecheck import measure,V0,F0,fr,part
L=load(False); V,F,r0=L['V'],L['F'],L['fr']
for nm,r,t in (('femur R',5,'868; upper w 258, lower w 231, girth 347 w 127'),('femur L',27,'857; 252, 240, 337, 123'),('humerus R',19,'450; upper w 305, lower 160, girth 280 w 101'),('ulna R',43,'412; upper 156, lower 51, girth 180, mid w 65'),('radius R',59,'312; upper 104, lower 112, girth 159, w 56'),('shin R',6,'tibia 498; upper 250, lower 125, girth 260 w 84'),('shin L',22,'')):
    T=V[F[r0==r]]*10.
    if len(T)<100: print(nm,'piece',r,'not the bone'); continue
    print('table',t); measure(T,'scan '+nm)
for nm,r in (('femur_R',5),('humerus_R',19),('forearm_R',43),('forearm_R',59),('shin_R',6)):
    P=V0[np.unique(F0[(part==nm)&(fr==r)])]; Q=V[np.unique(F[r0==r])]*10.
    a=np.sqrt(((P-P.mean(0))**2).sum(1).mean()); b=np.sqrt(((Q-Q.mean(0))**2).sum(1).mean()); print('standing file / scan',nm,r,len(P),len(Q),round(a/b,4))

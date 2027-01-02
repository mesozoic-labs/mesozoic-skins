"""same.py: does the cleaned stage give the same numbers as the draft?"""
import importlib.util, sys, numpy as np, bpy
def load(name, path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
B="/tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage/"
a,b=load("old",B+"dev/stage.py"),load("new",B+"clean/stage.py")
rng=np.random.default_rng(0); x,y=rng.uniform(-170,170,40000),rng.uniform(-170,170,40000)
def same(n,p,q):
    p,q=np.asarray(p,float),np.asarray(q,float); print(n,p.shape==q.shape and float(np.abs(p-q).max()))
same("height",a.height(x,y),b.height(x,y)); same("near",a.height(x/20,y/40),b.height(x/20,y/40)); same("muddy",a.muddy(x,y),b.muddy(x,y)); same("edge",a.edge(x,y),b.edge(x,y))
same("wanted",a._wanted(x,y),b._wanted(x,y))
for k,(p,q) in {k:(a._of_bed(x/15,y/30).get(k),b._of_bed(x/15,y/30).get(k)) for k in b._of_bed(x[:9],y[:9])}.items():
    if p is None or q is None: print(k,"only in one"); continue
    same(k,p,q)
class S:
    def __init__(s,foot,shift): s.foot,s.shift=foot,np.array(shift)
steps=[S("left_toe_3",(-1.41,-.08)),S("right_toe_3",(-.37,.1)),S("left_toe_3",(.61,-.08)),S("right_toe_3",(1.6,.09))]
pl=np.column_stack([x/15,y/40,0*x]); same("walked",a.walked(pl,steps),b.walked(pl,steps))
for n in ("cords","fans"): same(n,getattr(a,n)(np.random.default_rng(3))[0],getattr(b,n)(np.random.default_rng(3))[0])
for l in a.TREES:
    p,q=a.tree(np.random.default_rng(4),a.TREES[l]),b.tree(np.random.default_rng(4),b.TREES[l]); same("tree "+l,p[0][0],q[0][0]); 
    if p[1]: same(" sprigs",a._growing(np.random.default_rng(1),p[1],1.0)[0],b.sprigs(np.random.default_rng(1),q[1],1.0)[0])
for n,args in (("ripples",(512,5.12,1/14,206)),("plates",(512,5.12,0.135)),("pebbles",(512,2.3,3000))):
    p,q=getattr(a,n)(np.random.default_rng(3),*args),getattr(b,n)(np.random.default_rng(3),*args); same(n,np.array(p),np.array(q))

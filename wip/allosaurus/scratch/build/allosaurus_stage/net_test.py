import time, resource, numpy as np, stage
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
t=time.time(); a=stage.net(stage._wanted,(-179.2,-179.2),(179.2,179.2),0.0175,8); print(len(a[0]),len(a[1]),round(time.time()-t,2),rss())
src=open(stage.__file__).read().split("def net(")[1].split("\n\n\nclass")[0]
ns=dict(np=np); exec("def net("+src.replace("min(size, 8)","size"),ns)
t=time.time(); b=ns["net"](stage._wanted,(-179.2,-179.2),(179.2,179.2),0.0175,8); print(len(b[0]),len(b[1]),round(time.time()-t,2),rss())
print("same faces", all(x==y for x,y in zip(a[1],b[1])))
# every inner edge belongs to two faces
def gaps(faces,v):
    e=np.array([(min(p,q),max(p,q)) for f in faces for p,q in zip(f,f[1:]+f[:1])]); _,n=np.unique(e,axis=0,return_counts=True); one=np.unique(e,axis=0)[n==1]
    m=v[one].reshape(-1,4); inner=~((np.abs(np.abs(m[:,0])-179.2)<1e-6)&(np.abs(m[:,0]-m[:,2])<1e-6)|(np.abs(np.abs(m[:,1])-179.2)<1e-6)&(np.abs(m[:,1]-m[:,3])<1e-6)); return n.max(), inner.sum()
print("edges: most faces, open inside", gaps(b[1],b[0]))
# a hard case: fine beside coarse
w=lambda x,y: np.where(np.hypot(x-.3,y-.2)<0.5,0.01,10.0)
for name,f in (("8",stage.net),("all",ns["net"])):
    v,faces,_=f(w,(-2.56,-2.56),(2.56,2.56),0.01,6); m=v; e=np.array([(min(p,q),max(p,q)) for f in faces for p,q in zip(f,f[1:]+f[:1])]); u,n=np.unique(e,axis=0,return_counts=True); k=v[u[n==1]].reshape(-1,4)
    on=(np.abs(np.abs(k[:,0])-2.56)<1e-6)&(np.abs(k[:,0]-k[:,2])<1e-6)|(np.abs(np.abs(k[:,1])-2.56)<1e-6)&(np.abs(k[:,1]-k[:,3])<1e-6); print(name,"open inside",(~on).sum(),"of",len(u))

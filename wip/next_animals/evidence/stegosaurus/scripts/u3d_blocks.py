import struct,sys,collections
b=open(sys.argv[1],'rb').read()
names={0x00443355:'FileHeader',0xFFFFFF14:'ModifierChain',0xFFFFFF15:'PriorityUpdate',0xFFFFFF16:'NewObjectType',0xFFFFFF21:'GroupNode',0xFFFFFF22:'ModelNode',0xFFFFFF23:'LightNode',0xFFFFFF24:'ViewNode',0xFFFFFF31:'CLODMeshDecl',0xFFFFFF3B:'CLODBaseMeshCont',0xFFFFFF3C:'CLODProgMeshCont',0xFFFFFF36:'PointSetDecl',0xFFFFFF37:'LineSetDecl',0xFFFFFF41:'2DGlyph',0xFFFFFF42:'Subdivision',0xFFFFFF43:'Animation',0xFFFFFF44:'BoneWeight',0xFFFFFF45:'Shading',0xFFFFFF46:'CLODModifier',0xFFFFFF51:'LightRes',0xFFFFFF52:'ViewRes',0xFFFFFF53:'LitTextureShader',0xFFFFFF54:'MaterialRes',0xFFFFFF55:'TextureDecl',0xFFFFFF5C:'TextureCont',0xFFFFFF56:'MotionDecl',0xFFFFFF5E:'MotionCont'}
p=0;cnt=collections.Counter();sz=collections.Counter();n=0
rows=[]
while p+12<=len(b):
    t,ds,ms=struct.unpack_from('<III',b,p)
    nm=names.get(t,hex(t))
    cnt[nm]+=1; sz[nm]+=ds
    rows.append((p,nm,ds,ms)); n+=1
    p+=12+((ds+3)//4)*4+((ms+3)//4)*4
    if n>200000: break
print(cnt); print(sz); print('end',p,len(b))
for r in rows[:40]: 
    d=b[r[0]+12:r[0]+12+min(r[2],160)]
    print(r, d[:120])

import struct,sys,zlib
b=open(sys.argv[1],'rb').read()
print(b[:3], len(b))
print(b[:160].hex(' '))
p=3
def u32():
    global p
    v,=struct.unpack_from('<I',b,p); p+=4; return v
print('minver',u32(),'auth',u32())
print('fs uuid',[hex(u32()) for _ in range(4)]); print('app uuid',[hex(u32()) for _ in range(4)])
nfs=u32(); print('n file structures',nfs)
fs=[]
for i in range(nfs):
    uid=[hex(u32()) for _ in range(4)]; res=u32(); no=u32(); offs=[u32() for _ in range(no)]
    fs.append((uid,res,offs)); print(uid,res,no,offs)
mo=u32(); sz=u32(); print('model offset',mo,'size',sz)
nu=u32(); print('uncompressed files',nu,'at',p)
secs=['header','globals','tree','tess','geom','extra']
for uid,res,offs in fs:
    ends=offs[1:]+[mo]
    for nm,a,e in zip(secs,offs,ends):
        raw=b[a:e]
        print(nm,a,e,e-a,raw[:16].hex(' '))
        if nm!='header':
            try:
                d=zlib.decompressobj(); u=d.decompress(raw); print('  inflated',len(u),'unused',len(d.unused_data), u[:24].hex(' '))
                open(f'sec_{nm}.bin','wb').write(u)
            except Exception as ex: print('  zlib fail',ex)
        else: open(f'sec_{nm}.bin','wb').write(raw)
raw=b[mo:sz]; print('model',len(raw),raw[:16].hex(' '))
d=zlib.decompressobj(); u=d.decompress(raw); print('  inflated',len(u)); open('sec_model.bin','wb').write(u)

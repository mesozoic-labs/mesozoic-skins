import re,sys,struct
src=open(sys.argv[1],encoding='latin1').read()
rows=re.findall(r'\{\s*(VT_double|VT_exponent)\s*,\s*(\d+)\s*,\s*(0x[0-9a-fA-F]+)\s*,\s*\{DOUBLEWITHTWODWORDINTREE\((0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\)\}\}',src)
print(len(rows))
with open(sys.argv[2],'wb') as f:
    f.write(struct.pack('<I',len(rows)))
    for t,n,b,hi,lo in rows:
        f.write(struct.pack('<IIIII',1 if t=='VT_double' else 0,int(n),int(b,16),int(hi,16),int(lo,16)))

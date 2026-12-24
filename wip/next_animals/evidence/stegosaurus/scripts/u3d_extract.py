import pymupdf,sys
d=pymupdf.open(sys.argv[1])
open(sys.argv[2]+'/model.u3d','wb').write(d.xref_stream(16))
open(sys.argv[2]+'/preview.jpg','wb').write(d.xref_stream_raw(11))
print(d[0].get_text())

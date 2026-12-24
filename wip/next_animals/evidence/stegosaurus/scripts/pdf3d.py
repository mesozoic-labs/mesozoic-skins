import fitz,sys
d=fitz.open(sys.argv[1])
print(d.metadata, len(d), d.xref_length())
for x in range(1,d.xref_length()):
    try: o=d.xref_object(x,compressed=True)
    except Exception as e: print(x,'ERR',e); continue
    print(x, d.xref_is_stream(x), o[:400])
